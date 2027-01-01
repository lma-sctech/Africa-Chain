"""Fail closed. The diagnostic never grants a source permission to send a request."""
from datetime import timedelta
import uuid

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Health
from .services import Conflict, lock, online


def recent(key, seconds):
    now = timezone.now()
    return Health.objects.filter(
        name=key, seen__gt=now - timedelta(seconds=seconds), seen__lte=now
    ).first()


def linked():
    host = recent("host", 35)
    return bool(host and host.signal.get("vpn") == "online"
                and host.signal.get("link") == "connected"
                and not host.signal.get("error"))


def state():
    agent = recent("isolation", 35)
    result = recent("verification", 300)
    pending = recent("check", 35)
    alive = online() and linked()
    isolated = bool(alive and agent and agent.signal.get("isolated") is True)
    transport = bool(isolated and agent.signal.get("transport") and agent.signal.get("reader_id"))
    verified = bool(transport and not pending and result and result.signal.get("ok")
                    and result.signal.get("reader_id") == agent.signal["reader_id"]
                    and result.signal.get("nonce")
                    and result.signal["nonce"] == agent.signal.get("reader_verified"))
    if not alive:
        status, reason = "offline", "offline"
    elif not isolated:
        status, reason = "blocked", "isolation"
    elif pending:
        status, reason = "checking", "pending"
    elif not result:
        status, reason = "blocked", "unverified"
    elif not result.signal["ok"]:
        status, reason = "blocked", "gateway"
    elif verified:
        status, reason = "ready", "feeds"
    else:
        status, reason = "blocked", "policy"
    return {
        "state": status, "reason": reason,
        "agent_version": agent.signal.get("version", 1) if alive and agent else None,
        "catalogue_transport": transport,
        "transport_mode": "feeds" if transport else None,
        "collector_isolated": isolated if alive and agent else None,
        "direct_access_blocked": True if verified else None,
        "gateway_available": result.signal["ok"] if isolated and result and not pending else None,
        "last_verified": result.seen if isolated and result and not pending else None,
        "dns_verified": True if verified else None, "outbound_policy_active": verified,
        "collection_allowed": verified,
    }


@transaction.atomic
def request_check():
    lock()
    from .html_review import active
    if active():
        raise Conflict("Validation de source en cours")
    if not state()["collector_isolated"]:
        raise Conflict("Isolation ou liaison indisponible")
    if recent("check", 35):
        return
    if recent("verification", 30):
        raise Conflict("Attendez 30 secondes avant un nouveau contrôle.")
    # A timed-out recheck must never revive the previous verdict.
    Health.objects.filter(name="verification").delete()
    Health.objects.update_or_create(name="check", defaults={
        "seen": timezone.now(), "signal": {"nonce": str(uuid.uuid4())}
    })


def invalidate(*, reset_isolation=False):
    names = ["check", "verification"]
    if reset_isolation:
        names.append("isolation")
    Health.objects.filter(name__in=names).delete()


def control(action, data):
    if "isolated" not in data:
        if "verification" in data or "report_only" in data:
            raise ValidationError("Signal absent")
        if action in ("claim", "heartbeat"):
            invalidate(reset_isolation=True)
        return None
    if type(data["isolated"]) is not bool:
        raise ValidationError("Signal invalide")
    if not recent("isolation", 35) or not data["isolated"] or not linked():
        invalidate()
    version = data.get("version", 1)
    if type(version) is not int or version not in (1, 2):
        raise ValidationError("Version inconnue")
    reader = data.get("reader_id")
    proof = data.get("reader_verified")
    if not (version == 2 and data.get("catalogue_transport") is True
            and isinstance(reader, str) and reader == data.get("reader_instance")):
        reader = proof = None
    try:
        if reader and str(uuid.UUID(reader)) != reader:
            raise ValueError
        if proof is not None and str(uuid.UUID(str(proof))) != proof:
            raise ValueError
    except ValueError:
        raise ValidationError("Identifiant du lecteur incorrect")
    previous = recent("verification", 300)
    if previous and previous.signal.get("reader_id") and (
            reader != previous.signal["reader_id"] or (previous.signal.get("ok") and proof != previous.signal.get("nonce"))):
        previous.delete()
    Health.objects.update_or_create(name="isolation", defaults={
        "signal": {"isolated": data["isolated"], "version": version,
                   "feed_url": bool(reader and data.get("feed_url") is True and data.get("html_capable") is True),
                   "url_capable": bool(reader and data.get("url_capable") is True),
                   "html_capable": version == 2 and data.get("html_capable") is True,
                   "reader_id": reader, "reader_verified": proof, "transport": bool(reader)},
        "seen": timezone.now()
    })
    if action != "claim":
        return None
    if data.get("html_busy") or "html_result" in data:
        from .html_review import dispatch
        return dispatch(data) or {}
    pending = recent("check", 35)
    if "verification" in data or "report_only" in data:
        report = data.get("verification")
        if (not pending or not isinstance(report, dict)
                or report.get("nonce") != pending.signal.get("nonce")
                or type(report.get("ok")) is not bool):
            raise ValidationError("Contrôle expiré ou invalide")
        Health.objects.update_or_create(name="verification", defaults={
            "signal": {"ok": report["ok"], "reader_id": reader, "nonce": pending.signal["nonce"]}, "seen": timezone.now()
        })
        pending.delete()
        return {}
    if pending and not pending.signal.get("sent"):
        pending.signal["sent"] = True
        pending.save(update_fields=["signal"])
        return {"check": pending.signal["nonce"]}
    return None

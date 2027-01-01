"""Manual catalogue pilot. Network permission is never granted by a preview."""
from datetime import date
from django.utils import timezone
from secrets import SystemRandom
from urllib.parse import urlsplit

from rest_framework.exceptions import ValidationError

from . import privacy
from .models import Site
from .qualification import blockers
from .feeds import article_path, feed_section, MAX_ITEMS

LIMITS = {"sources": 10, "pages": 10, "pilot": 3}


def period(selection):
    if "period" not in selection:
        return None
    value = selection["period"]
    if not isinstance(value, dict) or set(value) != {"start", "end"}:
        raise ValidationError("Période incomplète.")
    try:
        start, end = (date.fromisoformat(value[key]) for key in ("start", "end"))
    except (TypeError, ValueError):
        raise ValidationError("Dates invalides.")
    if (start > end or end > timezone.localdate()
            or value != {"start": start.isoformat(), "end": end.isoformat()}):
        raise ValidationError("Vérifiez les dates et excluez les dates futures.")
    return value


def policy_ready(status):
    return status.get("agent_version") == 2 and all(status.get(k) is True for k in (
        "catalogue_transport",
        "collection_allowed", "collector_isolated", "direct_access_blocked",
        "outbound_policy_active", "dns_verified", "gateway_available",
    ))


def scope(site, window=None):
    q = site.qualification
    return dict(**({"period":window} if window else {}), site_id=site.pk, updated=site.updated.isoformat(), url=site.url,
                version=q.get("version"), sections=q.get("sections", []),
                pages=min(site.pages, LIMITS["pages"]), delay=site.delay, kind=site.kind,
                languages=site.languages, excerpt=site.excerpt)


def reasons(site, status):
    result = blockers(site, network_ready=policy_ready(status))
    if status.get("transport_mode") == "feeds" and not any(
            row.get("format") in ("rss", "atom") for row in site.qualification.get("sections", [])):
        result.append("feed_required")
    if not site.url.startswith("https://"):
        result.append("https")
    if not site.qualification.get("sections") and "section" not in result:
        result.append("section")
    return result


def preview(selection):
    if not isinstance(selection, dict):
        raise ValidationError("Sélection incorrecte")
    status = privacy.state()
    sites = Site.objects.filter(archived=False).order_by("id")
    window = period(selection)
    selection = {k:v for k,v in selection.items() if k != "period"}
    automatic = selection == {"pilot": True}
    if not automatic:
        ids = selection.get("ids")
        if (set(selection) != {"ids"} or not isinstance(ids, list) or not 1 <= len(ids) <= LIMITS["sources"]
                or not all(type(i) is int and 0 < i < 2**63 for i in ids)
                or len(set(ids)) != len(ids)):
            raise ValidationError(f"Choisissez de 1 à {LIMITS['sources']} fiches distinctes.")
        sites = sites.filter(pk__in=ids)
    rows = [dict(id=s.pk, name=s.name, pages=min(s.pages, LIMITS["pages"]), delay=s.delay,
                 updated=s.updated.isoformat(), blockers=reasons(s, status),
                 priority=s.priority, host=urlsplit(s.url).hostname) for s in sites]
    if not automatic and len(rows) != len(ids):
        raise ValidationError("Fiche archivée ou absente. Actualisez la sélection.")
    if window:
        for site, row in zip(sites, rows):
            if not any(s.get("format") in ("rss","atom") for s in site.qualification.get("sections", [])):
                if "feed_required" not in row["blockers"]:
                    row["blockers"].append("feed_required")
    eligible = [r for r in rows if not r["blockers"]]
    if automatic:
        SystemRandom().shuffle(eligible)
        eligible.sort(key=lambda row: {"high": 0, "normal": 1, "low": 2}[row["priority"]])
        eligible = eligible[:LIMITS["pilot"]]
    chosen = eligible if automatic else rows
    return dict(period=window, required=LIMITS["pilot"] if automatic else len(rows), rows=rows, ids=[r["id"] for r in chosen],
                revisions={str(r["id"]):r["updated"] for r in chosen},
                pages=sum(r["pages"] for r in chosen), eligible=len(eligible),
                ready=len(eligible) == (LIMITS["pilot"] if automatic else len(rows)) and policy_ready(status),
                reason=status["reason"], priority=[r["host"] for r in rows if r["priority"] == "high"])


def current(job):
    site = job.source.site
    return bool(site and scope(site, period(job.scope)) == job.scope and not reasons(site, privacy.state()))


def validate_items(job, items, pages):
    from .extraction import article_in_scope, local_path
    cfg = job.scope
    window = period(cfg)
    try:
        feed = feed_section(cfg["sections"])
    except ValueError:
        raise ValidationError("Flux incorrect")
    if (type(pages) is not int or not 1 <= pages <= cfg["pages"]
            or not isinstance(items, list)
            or (window and not feed)
            or (feed and (pages != 1 or not (0 if window else 1) <= len(items) <= MAX_ITEMS or cfg["excerpt"]
                          or cfg["kind"] not in ("press", "news")))
            or (not feed and len(items) > pages - 1)):
        raise ValidationError("Budget de collecte invalide")
    urls = set()
    kinds = {"press": {"communiqué"}, "news": {"actualité"},
             "both": {"actualité", "communiqué"}}
    for item in items:
        if not isinstance(item, dict) or not all(isinstance(v, str) for v in item.values()):
            raise ValidationError("Fiche incorrecte")
        if window:
            try:
                day = date.fromisoformat(item.get("published", "")).isoformat()
            except ValueError:
                raise ValidationError("Date invalide")
            if not window["start"] <= day <= window["end"]:
                raise ValidationError("Publication hors période")
        url = item.get("url", "")
        try:
            path = article_path(url, cfg["url"], feed) if feed else local_path(url, "/", cfg["url"])
        except ValueError:
            raise ValidationError("Article hors périmètre")
        if (not path or len(url) > 700 or not url.startswith("https://") or path in urls
                or (not feed and not any(article_in_scope(s, path) for s in cfg["sections"]))
                or item.get("language") not in cfg["languages"]
                or item.get("kind") not in kinds[cfg["kind"]]
                or (item.get("excerpt") and not cfg["excerpt"])):
            raise ValidationError("Fiche hors périmètre")
        urls.add(path)

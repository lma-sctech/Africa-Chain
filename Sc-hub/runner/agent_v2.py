"""Catalogue protocol v2. Never connects to publication hosts."""
import json
import os
import sys
import threading
import time

from catalogue import collect
from private_link import CHECK, RUNNER, isolated, local

TOKEN = ""
# Only the private Unix socket is mounted in the agent.
READER = "/catalogue/reader.sock"


def available():
    import stat
    try:
        return isolated() and stat.S_ISSOCK(os.stat(READER).st_mode)
    except OSError:
        return False


def read_page(token, path):
    if not available():
        raise ValueError("Reader unavailable")
    request = json.dumps({"token": token, "path": path}).encode()
    return local("/page", request, timeout=20, channel=READER)


def send(action, **payload):
    if action in ("claim", "heartbeat"):
        from metrics import sample
        payload["metrics"] = sample()
        payload["isolated"] = isolated()
        payload["html_capable"] = True
        payload["catalogue_transport"] = False
        if payload["isolated"] and available():
            try:
                result = local("/health", timeout=2, channel=READER)
                health = json.loads(result)
                payload["reader_instance"] = health["instance"]
                payload["feed_url"] = health.get("feed_url") is True
                payload["url_capable"] = health.get("url_review") is True
                payload["catalogue_transport"] = True
            except (OSError, ValueError, KeyError):
                pass
    data = json.dumps(dict(version=2, **payload)).encode()
    response = local(RUNNER + action, data, TOKEN)
    return json.loads(response)


def verify(nonce):
    ok = False
    if isolated():
        try:
            if available():
                raw = local("/verify", json.dumps({"nonce": nonce}).encode(), timeout=25, channel=READER)
                ok = json.loads(raw)["ok"] is True
        except (OSError, ValueError, KeyError):
            pass
    send("claim", verification={"nonce": nonce, "ok": ok}, report_only=True)


def process(job):
    if job.get("version") != 2 or not isinstance(job.get("scope"), dict):
        raise ValueError("Job rejected")
    token = job["token"]
    stop = threading.Event()

    def beat():
        last = time.monotonic()
        while not stop.wait(6):
            try:
                if send("heartbeat", token=token).get("stop"):
                    stop.set()
                    return
                last = time.monotonic()
            except OSError:
                if time.monotonic() - last > 30:
                    stop.set()
                    return

    thread = threading.Thread(target=beat)
    thread.start()
    try:
        if not job["delivered"]:
            try:
                batch = collect(job, lambda path: read_page(token, path), stop)
            except Exception as exc:
                print("Error", type(exc).__name__, flush=True)
                send(
                    "finish",
                    token=token,
                    error="Analyse impossible"
                    if job["discover"]
                    else "Extraction invalide",
                )
                return
            if not stop.is_set():
                if send("batch", token=token, **batch).get("stop"):
                    return
        if not stop.is_set():
            send("finish", token=token)
            print("Completed", flush=True)
    finally:
        stop.set()
        thread.join()


def read_review(task):
    keys = (None,"xml") if task.get("feed") else (None,"listing","detail")
    for step, key in enumerate(keys):
        if step:
            time.sleep(task["delay"])
        request = dict(ticket=task["ticket"], step=step)
        if not available() or not send("claim", html_busy=True, html_step=request).get("permitted"):
            raise ValueError("policy")
        reply = json.loads(local("/review", json.dumps(request).encode(), timeout=20, channel=READER))
        if "error" in reply:
            raise ValueError(reply["error"])
        if key:
            task[key] = reply["body"]


def review_html(task):
    from html_review import analyze
    result = {"ticket": task["ticket"]}
    def run():
        try:
            if not isolated():
                raise ValueError("isolation")
            if task.get("remote"):
                read_review(task)
            if task.get("feed"):
                from feeds import parse_feed
                try:
                    result["feed_count"] = len(parse_feed(task.pop("xml").encode("utf-8"),task))
                except Exception as exc:
                    result["error"] = {"Wrong format":"format", "Invalid origin":"links",
                        "Outside feed scope":"links", "Invalid title or language":"metadata",
                        "Invalid publication date":"metadata"}.get(str(exc),"xml")
            else:
                result["plan"] = analyze(task)
        except Exception as exc:
            reason = str(exc)
            result["error"] = reason if reason in ("links", "title", "date", "language", "isolation", "policy", "robots", "refused", "response") else "analysis"

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    while thread.is_alive():
        thread.join(6)
        if thread.is_alive():
            try:
                send("claim", html_busy=True)
            except (ValueError, OSError):
                pass
    task.clear()
    send("claim", html_result=result)


if __name__ == "__main__":
    TOKEN = sys.stdin.readline().strip()
    if len(TOKEN) < 40 or not isolated():
        raise SystemExit("Runner configuration rejected")
    import select

    while not select.select([sys.stdin], [], [], 0)[0]:
        try:
            job = send("claim")
            if job and "check" in job:
                verify(job["check"])
            elif job and "html_review" in job:
                review_html(job["html_review"])
            elif job:
                process(job)
            else:
                time.sleep(3)
        except (OSError, ValueError, KeyError, TypeError):
            time.sleep(4)

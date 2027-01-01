"""Offline transport checks. No publisher or gateway access."""
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4
import json
import feed_transport as ft
from url_review import ReviewGate, check_rules

def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected rejection")

now = [10]
policy = SimpleNamespace(ready=lambda: True, nonce=str(uuid4()))
calls = []
def fetch(host, path, review):
    calls.append((host, path, review))
    return bodies[path]

bodies = {"/robots.txt":b"User-agent: *\nAllow: /",
          "/news.aspx":b'<a href="/news/item">Item</a>', "/news/item": b"<h1>Item</h1>"}
gate = ReviewGate(policy,fetch,lambda:now[0])
ticket = str(uuid4())
spec = dict(ticket=ticket,url="https://example.org/",step=0,proof=policy.nonce,
            section=dict(path="/news.aspx",article_root="/news/"),article="/news/item",delay=2)

def read(step):
    return gate.read(dict(ticket=ticket,step=step))

for url in ["https://127.0.0.1/", "http://example.org/", "https://user@example.org/", "https://example.org:88/"]:
    rejected(lambda: gate.grant(dict(spec,url=url)))
for target in ["//example.org/item", "/other", "/news/../x", "/news/item?token=1"]:
    rejected(lambda: gate.grant(dict(spec,article=target)))
rejected(lambda: gate.grant(dict(spec,step=1)))
assert read(0) is None and not calls
for step in range(3):
    gate.grant(dict(spec,step=step))
    assert read(5) is None
    assert "body" in json.loads(read(step))
    assert read(step) is None
    rejected(lambda:gate.grant(spec))
    now[0] += 2
assert [p for _,p,_ in calls] == list(bodies)
gate.grant(spec)
now[0] += 9
assert read(0) is None
for rules in ("", "User-agent: *\nDisallow: /news/", "User-agent: SC-Hub\nDisallow: /",
              "User-agent: *\nCrawl-delay: 12"):
    rejected(lambda:check_rules(rules,spec["url"].rstrip("/"),"/news.aspx","/news/item",2))
bodies["/robots.txt"]=b"User-agent: *\nDisallow: /"
gate.grant(spec)
assert json.loads(read(0))["error"]=="robots"
now[0]+=3
rejected(lambda:gate.grant(dict(spec,step=1)))
with patch.object(ft,"Tunnel") as tunnel:
    response=tunnel.return_value.getresponse.return_value
    response.status=302
    rejected(lambda:ft.fetch("example.org","/news.aspx",review="html"))
    assert not response.read.called
print("URL review gate OK")

import agent_v2 as agent
bodies["/robots.txt"]=b"User-agent: *\nAllow: /"
for fmt, xml in [
    ("rss", b'<rss version="2.0"><channel><language>fr</language><item><title>Actualite</title><link>https://example.org/news/item</link><pubDate>Thu, 01 Jan 2026 12:00:00 GMT</pubDate></item></channel></rss>'),
    ("atom", b'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr"><entry><title>Actualite</title><link href="https://example.org/news/item"/><updated>2026-01-01T12:00:00Z</updated></entry></feed>')]:
    calls.clear()
    results=[]
    ticket=str(uuid4())
    section=dict(path="/news.xml",format=fmt,article_root="/news/")
    bodies["/news.xml"]=xml
    permit=dict(spec,ticket=ticket,section=section,feed=True,article=None,delay=1)
    def send(action, **kw):
        if "html_step" in kw:
            gate.grant(dict(permit,**kw["html_step"]))
            return {"permitted":True}
        results.append(kw["html_result"])
    def local(path, body, **kw):
        assert path=="/review"
        reply=gate.read(json.loads(body))
        now[0]+=1
        return reply
    task=dict(ticket=ticket,remote=True,feed=True,url=spec["url"],sections=[section],
              languages=["fr"],delay=1,kind="news",excerpt=False)
    with patch.multiple(agent,send=send,local=local,available=lambda:True,isolated=lambda:True):
        agent.review_html(task)
    assert not task and results==[dict(ticket=ticket,feed_count=1)],results
    assert calls==[("example.org","/robots.txt","robots"),("example.org","/news.xml","feed")],calls
    rejected(lambda:gate.grant(dict(permit,step=2)))
with patch.object(ft,"Tunnel") as tunnel:
    response=tunnel.return_value.getresponse.return_value
    response.headers.get_content_charset.return_value="utf-8"
    response.headers.get_content_type.return_value="text/html"
    for status in (302,200):
        response.status=status
        rejected(lambda:ft.fetch("example.org","/news.xml",review="feed"))
    assert not response.read.called
print("RSS and Atom review gate OK")

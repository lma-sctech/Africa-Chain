"""Exercise Django, the Unix reader and a separate v2 worker on an ephemeral DB."""
from contextlib import ExitStack
import json
import threading
import time
from unittest.mock import patch
import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.test import Client, TransactionTestCase

from hub import services
from hub.models import Publication, Site, Job
from private_link import Quiet, Server, ALLOWED
from reader import Registry, server

PAGES = {
    "/news/": b'<article><a href="fr">A</a><a href="ar">B</a></article>',
    "/news/fr": b'<html lang="fr"><h1>Transport</h1><time>2026-12-30</time></html>',
    "/news/ar": '<html lang="ar"><h1>النقل</h1><time>2026-12-30</time></html>'.encode(),
}


class Relay(Quiet):
    def forward(self, method, path, body):
        if method != "POST":
            return None
        if path == "/api/chat":
            # Real model checked independently on Ubuntu.
            return b'{"done":true,"message":{"content":"{\\"index\\":0}"}}'
        if path not in ALLOWED:
            return None
        try:
            response = Client().post(path, body, content_type="application/json",
                                     HTTP_AUTHORIZATION=self.headers["Authorization"])
            if response.status_code != 200:
                return None
            payload = response.json()
            registry = self.server.registry
            if path.endswith("/claim") and "scope" in payload:
                registry.register(payload, getattr(self.server, "paths", PAGES))
            if path.endswith("/finish") or payload.get("stop"):
                registry.revoke(json.loads(body)["token"])
            elif path.endswith("/heartbeat"):
                registry.renew(json.loads(body)["token"])
            return response.content
        finally:
            connections.close_all()


class RoundTrip(TransactionTestCase):
    def test_roundtrip(self):
        self.assertEqual(connection.settings_dict["NAME"],"test_hub")
        self.assertEqual(settings.RUNNER_TOKEN, "isolated-tests-only")
        self.client.force_login(get_user_model().objects.create_user("lab",is_staff=True))
        section = dict(path="/news/", links="article a", title="h1", date="time")
        for idx in range(3):
            Site.objects.create(name=f"Lab {idx}",url=f"https://lab{idx}.invalid/",
                languages=["fr","ar"],kind="news",group="Lab",priority="normal",pages=3,delay=1,
                qualification=dict(rights="allowed",evidence="lab",reviewed="lab",version=1,
                                   validated_version=1,sections=[section]))
        reads = []

        def provider(host,path):
            if host not in {f"lab{i}.invalid" for i in range(3)}:
                raise ValueError
            reads.append((host,path))
            return PAGES[path]

        def post(route, body, expected=200):
            response = self.client.post("/api/v1/campaigns"+route,body,content_type="application/json")
            self.assertEqual(response.status_code,expected)
            return response.json()

        def wait_for(predicate):
            end = time.monotonic()+35
            while not predicate():
                if time.monotonic()>end:
                    self.fail("Timeout: "+str(list(Job.objects.values("state","reason"))))
                time.sleep(.2)

        registry = Registry(provider)
        with ExitStack() as stack:
            # Test policy for these three .invalid domains only, never mounted in the portal.
            stack.enter_context(patch("hub.pilot.policy_ready",return_value=True))
            relay = Server("/bus/local.sock",Relay)
            relay.registry = registry
            for service in (relay,server("/bus/reader.sock",registry)):
                stack.callback(service.server_close)
                threading.Thread(target=service.serve_forever,daemon=True).start()
                stack.callback(service.shutdown)
            wait_for(services.online)
            for cycle in (1,2):
                report = post("/preview",{"selection":{"pilot":True}})
                self.assertTrue(report["ready"])
                request = dict(selection={k:report[k] for k in ("ids","revisions")},key=str(uuid.uuid4()))
                campaign = post("",request,202)["id"]
                self.assertEqual(post("",request,202)["id"],campaign)
                wait_for(lambda: Job.objects.filter(state="done").count()==3)
                wait_for(lambda: not registry.jobs)
                dashboard = self.client.get("/api/v1/dashboard").json()
                self.assertEqual(len(dashboard["publications"]),6)
                jobs = dashboard["campaign"]["jobs"]
                self.assertEqual(sum(j["counts"]["pages"] for j in jobs),9)
                counter = "new" if cycle==1 else "same"
                self.assertEqual(sum(j["counts"][counter] for j in jobs),6)
                post("/"+campaign+"/close",{"confirm":True})
                self.assertFalse(Job.objects.exists())
                self.assertEqual(Publication.objects.count(),6)
                self.assertEqual(len(reads),9*cycle)
                print("Passage",cycle,"9 pages, 6",counter,flush=True)

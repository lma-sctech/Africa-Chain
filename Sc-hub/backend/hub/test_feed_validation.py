from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Site, Campaign, Publication, Source
from .qualification import blockers


class ValidationFlow(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user("editor", is_staff=True))
        self.site = self.post("catalogue", dict(name="Feed", url="https://example.org/",
            group="Test", languages=["fr"], kind="news", priority="normal", pages=5, delay=10)).json()
        self.plan = dict(id=self.site["id"], updated=self.site["updated"], rights="pending",
                         sections=[dict(name="News", format="rss", path="/feed.xml", article_root="/news/")])
        self.site = self.post("qualification", self.plan).json()
        self.xml = ("<rss version='2.0'><channel><language>fr</language><item><title>Private title</title>"
                    "<link>https://example.org/news/item</link><pubDate>Thu, 31 Dec 2026 10:30:00 GMT</pubDate>"
                    "</item></channel></rss>")
        self.data = dict(id=self.site["id"], version=1, updated=self.site["updated"],
                         xml=self.xml, confirmed=True, source_url="https://example.org/feed.xml")

    def post(self, route, data):
        return self.client.post("/api/v1/sources/"+route, data, content_type="application/json")

    def start_url(self):
        from uuid import uuid4
        from .services import execute
        from .monitor import record
        reader,nonce=str(uuid4()),str(uuid4())
        self.signal=dict(version=2,isolated=True,html_capable=True,feed_url=True,
                         reader_id=reader,reader_instance=reader,reader_verified=nonce,catalogue_transport=True)
        record("host",dict(link="connected",vpn="online",error=""))
        execute("claim",self.signal)
        record("verification",dict(ok=True,reader_id=reader,nonce=nonce))
        args={k:v for k,v in self.data.items() if k!="xml"}
        self.assertEqual(self.post("feed-url",args).status_code,400)
        reviewed=self.post("qualification",dict(self.plan,updated=self.site["updated"],
            confirmed=True,rights="allowed",evidence="test")).json()
        args.update(updated=reviewed["updated"],version=2)
        for change in (dict(confirmed=False),dict(source_url="https://other.invalid/feed.xml"),dict(xml=self.xml)):
            self.assertEqual(self.post("feed-url",dict(args,**change)).status_code,400)
        response=self.post("feed-url",args)
        self.assertEqual(response.status_code,202,response.content)
        self.ticket=response.json()["ticket"]
        self.status="/api/v1/sources/feed-url/"+self.ticket
        self.assertEqual(self.post("feed-url",args).status_code,409)
        task=execute("claim",self.signal)["html_review"]
        self.assertTrue(task["feed"])
        self.assertNotIn("xml",task)

    def permit(self, step):
        from .services import execute
        return execute("claim",dict(self.signal,html_busy=True,html_step=dict(ticket=self.ticket,step=step)))

    def finish(self, **result):
        from .services import execute
        execute("claim",dict(self.signal,html_result=dict(ticket=self.ticket,**result)))
        return self.client.get(self.status).json()

    def test_url_validation(self):
        self.start_url()
        self.assertFalse(self.permit(1))
        for step in (0,1):
            self.assertTrue(self.permit(step)["url_permit"]["feed"])
            self.assertFalse(self.permit(step))
        self.assertFalse(self.permit(2))
        self.assertFalse(self.client.post(self.status.replace("feed-url","html-review"),
            {"confirmed":True},content_type="application/json").status_code==200)
        result=self.finish(feed_count=1)
        self.assertEqual(result["state"],"done")
        q=Site.objects.get().qualification
        self.assertEqual(q["validation"]["method"],"url_xml")
        self.assertEqual(q["validated_version"],2)
        self.assertFalse(Publication.objects.exists() or Campaign.objects.exists() or Source.objects.exists())

    def test_url_revocation(self):
        self.start_url()
        self.permit(0)
        site=Site.objects.get()
        site.qualification["rights"]="denied"
        site.save()
        self.assertFalse(self.permit(1))
        self.assertEqual(self.finish(feed_count=1)["state"],"failed")
        self.assertNotIn("validation",Site.objects.get().qualification)

    def test_url_missing_step(self):
        self.start_url()
        self.assertEqual(self.finish(feed_count=1)["state"],"failed")
        self.assertNotIn("validation",Site.objects.get().qualification)

    def test_url_probe_loss(self):
        from .models import Health
        self.start_url()
        self.permit(0)
        Health.objects.filter(name="verification").delete()
        self.assertFalse(self.permit(1))
        self.assertEqual(self.client.get(self.status).json()["error"],"policy")

    def test_separate_from_permissions_and_no_storage(self):
        result = self.post("validate-feed", self.data)
        self.assertEqual(result.status_code, 200)
        q = result.json()["qualification"]
        self.assertEqual(q["validated_version"], 1)
        self.assertEqual(q["validation"]["count"], 1)
        self.assertNotIn("Private title", str(Site.objects.get().qualification))
        self.assertNotIn("Private title", str(result.json()))
        self.assertEqual(blockers(Site.objects.get(), network_ready=True), ["authorization"])
        self.assertEqual(self.post("validate-feed", self.data).status_code, 409)
        self.assertFalse(Publication.objects.exists() or Campaign.objects.exists() or Source.objects.exists())
        changed = self.post("catalogue", {**result.json(), "delay":20}).json()
        self.assertNotIn("validated_version", changed["qualification"])
        self.assertNotIn("validation", changed["qualification"])

    def test_rights_and_version(self):
        saved = self.post("validate-feed", self.data).json()
        reviewed = self.post("qualification",dict(self.plan, updated=saved["updated"],
            confirmed=True, rights="allowed", evidence="test")).json()
        self.assertNotIn("validated_version", reviewed["qualification"])
        self.assertIn("qualification", reviewed["blockers"])
        self.assertEqual(self.post("validate-feed", dict(self.data, updated=reviewed["updated"])).status_code,409)
        result = self.post("validate-feed",dict(self.data, updated=reviewed["updated"], version=2)).json()
        self.assertEqual(result["blockers"], ["privacy"])
        self.assertFalse(Campaign.objects.exists())

    def test_invalid_samples_and_access(self):
        for patch in [dict(confirmed=False),dict(source_url="https://example.org/other"),
                      dict(xml="<rss>"),dict(xml="<!DOCTYPE rss>"+self.xml),
                      dict(xml=self.xml.replace("fr","ar")),dict(xml=self.xml.replace("/news/","/other/")),
                      dict(xml="x"*524289)]:
            self.assertEqual(self.post("validate-feed",dict(self.data,**patch)).status_code,400)
        self.assertNotIn("validated_version",Site.objects.get().qualification)
        self.client.logout()
        self.assertEqual(self.post("validate-feed",self.data).status_code,403)

    def test_atom(self):
        self.plan["sections"][0]["format"]="atom"
        saved = self.post("qualification",dict(self.plan, updated=self.site["updated"])).json()
        atom = ('<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr"><entry>'
                '<title>Title</title><link href="https://example.org/news/1"/>'
                '<updated>2026-12-31T11:30:00Z</updated></entry></feed>')
        result = self.post("validate-feed",dict(self.data, version=2, updated=saved["updated"], xml=atom))
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["qualification"]["validated_version"],2)

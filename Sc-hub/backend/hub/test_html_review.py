from django.contrib.auth import get_user_model
from django.test import TestCase

from .catalogue import SiteForm
from .html_review import sample_file
from .models import Site, Health, Campaign
from .monitor import record
from .services import execute


class ReviewTest(TestCase):
    url = "/api/v1/sources/html-review"
    signal = dict(version=2, isolated=True, html_capable=True)

    def setUp(self):
        self.client.force_login(get_user_model().objects.create(username="review",is_staff=True,is_superuser=True))
        self.site = Site.objects.create(name="Test",url="https://unit.invalid/",languages=["fr"],
            group="Test",kind="news",priority="normal",pages=2,delay=10,
            qualification=dict(rights="allowed",version=1,sections=[dict(name="Info",path="/news",format="html")]))
        record("host",dict(link="connected",vpn="online",error=""))
        execute("claim", self.signal)
        self.args = dict(id=self.site.pk,updated=SiteForm(self.site).data["updated"],article="/news/1",
                         confirmed=True,listing="<main>Private</main>",detail="<article>Private</article>")

    def post(self,url,data):
        return self.client.post(url,data,content_type="application/json")

    def propose(self):
        response = self.post(self.url,self.args)
        self.assertEqual(response.status_code,202,response.content)
        ticket = response.json()["ticket"]
        self.addCleanup(sample_file(ticket).unlink,missing_ok=True)
        self.assertTrue(sample_file(ticket).exists())
        self.assertNotIn("Private",str(Health.objects.get(name="html-review").signal))
        self.assertEqual(self.post(self.url,self.args).status_code,409)
        task = execute("claim",self.signal)["html_review"]
        self.assertEqual(task["detail"],self.args["detail"])
        self.assertFalse(sample_file(ticket).exists())
        self.assertEqual(task["kind"],"news")
        plan = dict(replayed=True,links="article a",title="h1",date="time",language="fr",count=1,candidates=2)
        execute("claim",dict(self.signal,html_result=dict(ticket=ticket,plan=plan)))
        url = self.url+"/"+ticket
        self.assertEqual(self.client.get(url).json()["state"],"done")
        self.site.refresh_from_db()
        self.assertEqual(self.site.qualification["version"],1)
        return url

    def test_confirm(self):
        url = self.propose()
        self.assertEqual(self.post(url,{}).status_code,409)
        self.assertEqual(self.post(url,dict(confirmed=True)).status_code,200)
        self.site.refresh_from_db()
        self.assertEqual(self.site.qualification["validated_version"],2)
        self.assertEqual(self.site.qualification["rights"],"pending")
        self.assertFalse(Campaign.objects.exists())
        self.assertEqual(self.post(url,dict(confirmed=True)).status_code,409)

    def test_revision(self):
        url = self.propose()
        self.site.save()
        self.assertEqual(self.post(url,dict(confirmed=True)).status_code,409)

    def test_url_requires_scope_and_rechecks_permit(self):
        from uuid import uuid4
        reader, nonce = str(uuid4()), str(uuid4())
        signal=dict(self.signal,reader_id=reader,reader_instance=reader,reader_verified=nonce,
                    catalogue_transport=True,url_capable=True)
        execute("claim",signal)
        record("verification",dict(reader_id=reader,nonce=nonce,ok=True))
        self.site.pages=3
        self.site.save()
        args=dict(mode="url",article=self.site.url+"news/1",confirmed=True,id=self.site.pk,
                  version=1,updated=SiteForm(self.site).data["updated"])
        self.assertEqual(self.post(self.url,args).status_code,400)
        self.site.qualification.update(evidence="test",reviewed=self.site.updated.isoformat())
        self.site.save()
        args["updated"]=SiteForm(self.site).data["updated"]
        for change in (dict(article="https://other.invalid/news/1"),dict(version=2),
                       dict(article=self.site.url+"news/1?x=2"),dict(confirmed=False)):
            self.assertEqual(self.post(self.url,dict(args,**change)).status_code,400)
        response=self.post(self.url,args)
        self.assertEqual(response.status_code,202,response.content)
        ticket=response.json()["ticket"]
        self.addCleanup(sample_file(ticket).unlink,missing_ok=True)
        task=execute("claim",signal)["html_review"]
        self.assertTrue(task["remote"])
        self.assertNotIn("detail",task)
        def step(n):
            return execute("claim",dict(signal, html_busy=True, html_step=dict(ticket=ticket,step=n)))
        self.assertEqual(step(1),{})
        self.assertEqual(step(0)["url_permit"]["step"],0)
        self.assertEqual(step(0),{})
        self.site.save()
        self.assertEqual(step(1),{})
        self.assertFalse(Campaign.objects.exists())
        Health.objects.filter(name="verification").delete()
        self.assertEqual(step(1),{})

    def test_scope(self):
        for change in (dict(confirmed=False),dict(article="/other/1")):
            self.assertEqual(self.post(self.url,dict(self.args,**change)).status_code,400)
        self.client.logout()
        self.assertIn(self.post(self.url,self.args).status_code,(401,403))

import json
import unittest
from unittest.mock import patch, Mock
import agent_v2 as agent
from catalogue import collect, choose_plan
from private_link import isolated


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(isolated())
        self.assertFalse(agent.available())
        self.stop = Mock()
        self.stop.wait.return_value = False
        self.job = dict(version=2, token="local-test", discover=True, delivered=False, scope=dict(
            url="https://test.invalid/", languages=["ar","fr"], kind="press", pages=3, delay=10,
            excerpt=False, sections=[dict(path="/news/", links="a", title="h1", date="time")]))
        self.pages = {"/news/":b'<a href="a">A</a><a href="a">A</a><a href="b">B</a><a href="c">C</a>'}
        for path, lang, title in [("a","fr","Actualités"),("b","ar","أخبار")]:
            self.pages["/news/"+path]=f'<html lang="{lang}"><h1>{title}</h1><time>30/12/2026</time></html>'.encode()

    def run_job(self):
        return collect(self.job, self.pages.__getitem__, self.stop, lambda counts:0)

    def test_batch(self):
        result = self.run_job()
        self.assertEqual(result["pages"],3)
        self.assertEqual([r["title"] for r in result["items"]],["Actualités","أخبار"])
        self.assertTrue(all(not i["excerpt"] for i in result["items"]))
        self.assertGreater(self.stop.wait.call_args.args[0],9)

    def test_scope(self):
        for path in ("https://outside.invalid/news/a","/other/a","//outside.invalid/a","../a"):
            self.pages["/news/"]=f'<a href="{path}">X</a>'.encode()
            with self.assertRaises(ValueError):
                self.run_job()

    def test_stop_and_missing_reader(self):
        self.stop.wait.return_value=True
        with self.assertRaises(InterruptedError):
            self.run_job()
        with self.assertRaises(ValueError):
            agent.read_page("test","/news/")

    @patch("catalogue.local")
    def test_model(self, local):
        local.return_value=json.dumps(dict(done=True,message=dict(content='{"index": 12}')))
        with self.assertRaises(ValueError):
            choose_plan([{"unique":1,"duplicates":0}])

    @patch("agent_v2.local")
    @patch("agent_v2.read_page")
    def test_wire(self, read, local):
        self.job["discover"]=False
        self.job["scope"]["delay"]=1
        read.side_effect=lambda token,path:self.pages[path]
        local.return_value=b'{"accepted":true}'
        agent.process(self.job)
        calls=[(call.args[0],json.loads(call.args[1])) for call in local.call_args_list]
        self.assertEqual([p.split("/")[-1] for p,d in calls],["batch","finish"])
        self.assertEqual(calls[0][1]["pages"],3)
        self.assertTrue(all(d["version"]==2 for p,d in calls))


if __name__ == "__main__":
    unittest.main()

"""Only mounted in compose.feeds.yaml. No external reader or production DB."""
import os
import threading
from wsgiref.simple_server import make_server
from pathlib import Path

os.environ["DJANGO_SETTINGS_MODULE"] = "config"
import django
from django.conf import settings

assert settings.RUNNER_TOKEN == "isolated-tests-only"
assert settings.DATABASES["default"]["PASSWORD"] == "ephemeral-atlas"
assert Path("/bus").is_mount()
settings.DATABASES["default"]["NAME"] = "feed_lab"
settings.ALLOWED_HOSTS += ["testserver"]
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application
from hub import pilot
from hub.models import Site
from reader import Registry, server
from private_link import Server
from transport_api import Relay

call_command("migrate", interactive=False, verbosity=0)
assert not Site.objects.exists()
get_user_model().objects.create_user("admin", password="isolated-tests-only", is_staff=True)
titles = {"fr": "Transport", "ar": "النقل", "en": "Shipping"}
reads = {lang: 0 for lang in titles}
for lang in titles:
    section = dict(name="Flux", format="atom" if lang == "ar" else "rss",
                   path="/feed.xml", article_root="/news/")
    Site.objects.create(name="Lab "+lang, url=f"https://{lang}.invalid/", group="Lab",
                        kind="press" if lang == "ar" else "news", pages=1, delay=1,
                        priority="normal", languages=[lang], qualification=dict(
                            rights="allowed", evidence="Lab", reviewed="Lab",
                            version=1, sections=[section]))


def fixture(host, path):
    lang = host.split(".")[0]
    if lang not in titles or host != lang+".invalid" or path != "/feed.xml":
        raise ValueError
    reads[lang] += 1
    entries = []
    for n in (1, 2, 2):
        title = titles[lang]+" "+str(n)
        if reads[lang] >= 2 and n == 1 and lang == "fr":
            title += " corrigé"
        url = f"https://{host}/news/{n}"
        if lang == "ar":
            entries.append(f'<entry><title>{title}</title><link href="{url}"/>'
                           '<content>SECRET-LAB</content><updated>2026-12-30T11:30:00Z</updated></entry>')
        else:
            entries.append(f'<item><title>{title}</title><link>{url}</link>'
                           '<description>SECRET-LAB</description>'
                           '<pubDate>Wed, 30 Dec 2026 10:30:00 GMT</pubDate></item>')
    print("Read", lang, reads[lang])
    body = "".join(entries)
    if lang == "ar":
        return f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ar">{body}</feed>'.encode()
    return f'<rss version="2.0"><channel><language>{lang}</language>{body}</channel></rss>'.encode()


# Only the lab namespace can pass the simulated policy. No network provider exists.
pilot.policy_ready = lambda status: set(Site.objects.values_list("url", flat=True)) == {
    f"https://{lang}.invalid/" for lang in titles
}
relay = Server("/bus/local.sock", Relay)
relay.registry = Registry(fixture)
relay.paths = ["/feed.xml"]
for service in (relay, server("/bus/reader.sock", relay.registry)):
    threading.Thread(target=service.serve_forever, daemon=True).start()
make_server("0.0.0.0", 8000, get_wsgi_application()).serve_forever()

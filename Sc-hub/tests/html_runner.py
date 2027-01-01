"""Only for network-disabled Docker tests."""
from html_review import analyze

sample = dict(kind="news",url="https://unit.invalid", languages=["fr"], section={"path":"/news"},
              article="/news/1", listing='<main><article><a class="entry" href="/news/1">Lien</a></article></main>',
              detail='<html lang="fr"><h1>Texte</h1><time datetime="2026-12-01"></time></html>')
seen = []
def rank(stats):
    seen.extend(stats)
    return 0

plan = analyze(sample, rank)
assert plan["replayed"] and plan["count"] == 1 and len(seen) > 1
assert all(s == dict(unique=1, duplicates=0) for s in seen)
for k,v,reason in [("listing", '<a href="https://other.invalid/news/1">Lien</a>', "links"),
                   ("languages", ["en"], "language"), ("detail", '<html lang="fr"><h1>Titre</h1>', "date")]:
    try:
        analyze({**sample, k:v},rank)
    except ValueError as exc:
        assert str(exc)==reason
    else:
        raise AssertionError(reason)
more = '<a class="entry" href="/news/2">B</a>'
multiple = dict(sample, kind="press", listing=sample["listing"].replace("<article>", "<article>"+more))
assert analyze(multiple, rank)["count"] == 2
print("HTML offline replay OK")

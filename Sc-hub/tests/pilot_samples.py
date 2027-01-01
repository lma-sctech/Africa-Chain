"""Synthetic HTML only. Default mode requires no network, database or credentials."""
import argparse
from datetime import date
from time import perf_counter


# Listing wrapper, article selector, title, date, article template.
LAYOUTS = (
    ("<main>{}</main>", "main a", "h1", "time",
     '<article><h1>{}</h1><time datetime="2026-12-30">Mercredi</time></article>'),
    ('<ul class="news"><li>{}</li></ul>', "ul.news li a", ".headline", "span.day",
     '<div dir="rtl"><h2 class="headline">{}</h2><span class="day">٣٠/١٢/٢٠٢٦</span></div>'),
    ("<table><tr><td>{}</td></tr></table>", "table td a", "#title", ".published",
     '<header><h1 id="title">{}</h1><div class="published">30/12/2026</div></header>'),
    ('<section class="cards">{}</section>', ".cards > a", "article h1", "article time",
     '<article><h1><b>{}</b></h1><time datetime="2026-12-30T23:45:00+01:00"></time></article>'),
    ('<div id="press">{}</div>', "#press a", "header h2", "time",
     '<header><h2>{}<script>ignore()</script></h2><time>2026-12-30</time></header>'),
    ('<nav class="bulletins">{}</nav>', "nav.bulletins a", "h1", ".date",
     '<div hidden><h1>Ignore</h1></div><h1>{}</h1><span class="date">30/12/2026</span>'),
)


def sample(index, size):
    wrapper, links, title, stamp, template = LAYOUTS[index % len(LAYOUTS)]
    section = dict(name="Pilote fictif", path="/test/", links=links, title=title, date=stamp)
    paths = [f"/test/{i}" for i in range(1, size)]
    listing = wrapper.format("".join(f'<a href="{p}">Atlas</a>' for p in paths + paths[:1]))
    label = ("Port de démonstration", "ميناء تجريبي")[index % 2]
    details = {path: (template.format(f"{label} {i}"), f"{label} {i}")
               for i, path in enumerate(paths, 1)}
    return section, listing, details


def offline():
    from hub.extraction import extract

    previous = {}
    for run in (1, 2):
        start = perf_counter()
        records = {}
        for i in range(18):
            section, listing, details = sample(i, 50)
            origin = f"https://atlas-{i}.invalid"
            for path, (fragment, title) in details.items():
                result, counts, errors = extract(section, listing, fragment, origin=origin)
                assert not errors and counts["links"] == 50
                assert result == dict(links=list(details), title=title, date=date(2026, 12, 30))
                records[origin, path] = (result["title"], result["date"])
        assert len(records) == 882
        if run == 2:
            assert records == previous
        previous = records
        print(f"Passage {run} : 18 listes, 882 articles, 6 formats, {perf_counter()-start:.2f} s")


def portal():
    from check import call

    def snapshot():
        state = call("infrastructure/status")
        assert state["privacy"]["collection_allowed"] is False
        board = call("dashboard")
        assert not board["campaign"] and not any(r["enabled"] for r in board["schedules"])
        sites = sorted(call("sources/catalogue"), key=lambda row: row["id"])
        assert all("privacy" in s["blockers"] for s in sites if not s["archived"])
        return sites, board["publications"], board["schedules"]

    try:
        before = snapshot()
        active = [s for s in before[0] if not s["archived"]]
        assert len(active) == 18 and all(s["pages"] >= 3 for s in active)
        for i, site in enumerate(active):
            section, listing, details = sample(i, 3)
            body = dict(site_id=site["id"], section=section, listing=listing)
            for fragment, _ in details.values():
                result = call("sources/simulate", dict(body, detail=fragment))
                assert result["matched"] and result["unique_links"] == 2
                assert result["counts"]["links"] == 3
            # A broken publication must not prevent the next source from being tested.
            bad = call("sources/simulate", dict(body, detail="<p>Structure modifiée</p>"))
            assert not bad["matched"] and set(bad["errors"]) == {"title", "date"}
        assert snapshot() == before
        print("18 fiches, 36 articles fictifs validés, 18 dérives refusées, état inchangé")
    finally:
        call("session", method="DELETE")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--portal", action="store_true", help="Test the local simulator via Next.js")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Les assertions doivent être actives.")
    portal() if args.portal else offline()

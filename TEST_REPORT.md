# OpenRest Japan v2.2 — verification

Date: 2026-12-28 (JST). This report covers the revised user-interface package. It is not a field check of any location.

| Check | Result |
|---|---|
| Dataset unit tests | 23/23 passed |
| Ontology unit tests | 12/12 passed |
| AI unit tests | 13/13 passed (model output mocked) |
| Integration scenario | Passed: synthetic Collector ZIP → review → mocked AI → corrections → approved Dataset/RDF release |
| `release.py verify` | Passed: Dataset and RDF agree; 459 unverified candidates, 452 with a sourced position |
| Asset, relative link, anchor, schema and JavaScript syntax checks | Passed, including nested HTML and 18 JavaScript checks |
| Public navigation boundary | Passed: Map and Collector contain only links to the two public applications, apart from external sources/attribution |
| Browser regression test | Updated for two-link menus, bilingual switch and in-page candidate selection; execution blocked by managed Chromium URL policy (`ERR_BLOCKED_BY_ADMINISTRATOR`) |

## Not verified in this environment

Rendered layouts, browser interaction, live maps, real iPhone/Android camera and GPS, offline behavior, home-screen installation, live GitHub Pages, Supabase, live Overpass and real AI inference. Candidate locations are unchanged and unverified. The Aizuwakamatsu source was last updated in January 2020. The supplied approved dataset is empty. Public navigation separation does not prevent direct URL access on public hosting.

## Run again

```sh
pip install -r openrest-ontology/requirements.txt beautifulsoup4 playwright
playwright install chromium
(cd openrest-dataset && python3 -m unittest discover -s tests -q)
(cd openrest-ontology && python3 -m unittest discover -s tests -q)
(cd openrest-ai && python3 -m unittest discover -s tests -q)
python3 tests/check_assets.py
python3 tests/integration.py
python3 tools/release.py verify
python3 tests/browser_test.py
```

For the browser test use an unrestricted local test browser. To exercise Leaflet without its CDN, set `LEAFLET_DIR` to an installed Leaflet 1.9.4 distribution directory.

# study-pack kit

The fixed generator behind the `study-pack` skill. Same options ⇒ same pages for every course.

| File | What it does |
|---|---|
| `questions.py` | The one personalization form: always the same 16 questions in the same order (new pack or update, material, then the options); flags only pre-select answers (`--existing`, `--from pack.json`, `--methods`…), the student changes what they like and submits once. Themes shown with their colors. `--page` prints the same form as a stand-alone page (artifact) for sessions without the inline-form tool; there is no text version. |
| `SCHEMA.md` | The JSON Claude writes (`pack.json`, `topics/<n>.json`, `map.json`, `tests.json`) and the quality gate (explanations, complete corrections). |
| `plan.py` | Makes `plan.json` (first pass, reviews at +1/+3/+7 days, a daily test at the end of each day when Testes is on, mixed test the day before, ~10 % free). The Plano page then adapts it live to the student's pace and test results. |
| `tests.py` | Makes the skeleton of `tests.json` from the plan: daily tests, topic tests, full mock tests, with how many questions each needs. Extra arguments merge question files written in parallel (`{"<test id>": [questions]}`). |
| `build.py` | Builds `silabo.html`, `resumo.html`, `revisao.html`, `testes.html`, `mapa.html`, `plano.html` (the last three optional) from the JSON. Stops on schema errors and on thin content (quality gate). `--lint [4-6]`: the quality gate per topic, no build (writers check their own topics). `--placeholders`: tiny pages to publish first, to get the URLs before the one real build. |
| `methods.py` | Method parts: one block per study method (active recall, spaced, learning by doing, Kumon, worked examples, Shuhari, problem first, interleaving, Feynman, mind map, SQ3R, Cornell, Hansei), checked and drawn by `build.py` from `pack.methods` + `topics/<n>.json › parts`. Script: `assets/methods.js`. |
| `check.py` | Render check (Playwright): overflow, clipped maths, KaTeX errors, JS errors, fixed header and tool order, interactions (top bar hide/show, the side dock: dock, stack, float, swap, close; the attach button on free answers). Must pass before publishing. Renders the pages in parallel: about 10–20 s. |
| `extract.py` | Update mode: rebuilds the JSON from published kit pages (lossless round trip); says when a pack was built with an older kit. |
| `VERSION` | The kit version. The skill compares it with the version it was written for, so an old copy of the skill knows it must follow the newer SKILL.md. |
| `check_contrast.py` | Contrast check for the themes or a custom theme. |
| `themes.json` · `i18n.json` | 6 themes (light + dark tokens) · interface text in pt / fr / en. |
| `assets/` | The one stylesheet and the scripts (layout taken from the CDI pack). `testes.js`: tests answered first, corrected at the end, results saved and read by the Plano. `mapa.js` + `mapa.css`: the generic idea-map engine (kinds causal / prereq / process, layouts timeline / layers). |
| `example-methods/` | The demo pack with every method part on: `python3 example-methods/make.py && python3 build.py example-methods && python3 check.py example-methods/out`. |
| `example/` | A 2-topic demo pack (with a `prereq` / `layers` map of maths and its tests): `python3 build.py example && python3 check.py example/out --shots`. Its plan starts on 2 Nov 2026 (re-run `plan.py` and `tests.py` for new dates), so the adaptive plan has past days to show. |

Maths: KaTeX 0.16.9 (fonts embedded as data URIs, since artifacts only load scripts from cdnjs), auto-render + copy-tex. Graph calculator: math.js 12.4.1.

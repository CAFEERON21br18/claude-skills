---
name: study-pack
description: Turns course material from Notion or uploaded files into a linked study pack (Sílabo, Resumo, Revisão, optional Testes, Mapa and Plano), or updates an existing pack, with one fixed question form and a fixed page kit so every course looks and works the same.
---

# Study Pack

*Skill for kit 7.1. Step 0 checks that it is still the latest version.*

Linked pages for one course (three always, three optional), always built by the **kit** (`kit/` in github.com/CAFEERON21br18/claude-skills, folder `study-pack/kit`):

1. **Sílabo**: numbered topics, bare essentials.
2. **Resumo**: the full course, explained so that someone who reads it understands it, ≥ 3 solved examples per topic.
3. **Revisão**: short but clear lesson + exercises (yours / the user's), each with a complete step-by-step correction, plus the parts of the student's study methods (Resumo gets the SQ3R, Cornell and mind-map parts); grading, history, notes, tutor (its notes are saved on the exercise or block the chat is about and shown at the top of it).
4. **Testes** (optional): a daily test at the end of each plan day on that day's topics, tests on a few topics, full mock tests; answer everything, then see the full correction; results feed the Plano.
5. **Mapa** (optional): an idea map for any kind of course (causes in history, prerequisites in maths/CS, steps in biology/procedures). Every card carries context, explanation, key points, vocabulary and a memory image; three tabs: Mapa · Rotas (guided paths) · Treino (questions).
6. **Plano** (optional): dated plan to the exam, charts, ticks; it adapts by itself to what the student really did (unfinished sessions move on, load follows their pace, weak topics from the tests get an extra review).

## Rule zero: the kit decides the look, you only write content

- Every page comes out of `kit/build.py`. Never write or patch page HTML, CSS or JS by hand, never "improve" the layout, never add a page-specific style. Same options ⇒ same pages, whatever the course (CDI, AL, LP…).
- You write **only** the JSON described in `kit/SCHEMA.md` (with Python `json.dump`), then build, check, publish.
- The questions are **always** the one form from `kit/questions.py`: same questions, same order, every time (what you know only pre-selects answers, it never adds or removes a question). The student changes any answer they like and submits **once**, with Continue, when they are done. Never reword, reorder or split it, never ask its questions one by one, never use another question tool (no AskUserQuestion-style buttons, no "question 1 of 5"), never add a second form. Never list theme names without their colors.
- If something can't be done with the kit, say so in one line in the final message. Don't work around it in HTML.

What the kit fixes for you (don't re-implement): the header (CDI layout: course line + title on the left, the pack tabs on the right (3 to 6), tools on the second row: countdown · page tools · *As minhas notas* · light/dark button with the sun/moon icon of ruben-bonanni-ribeiro.dev · ⌃ to hide the bar), a layout that uses the width of the screen, the side dock (calculator and tutor open on the right and the page makes room; drag one out to float it, drop it back to dock, drop it on the other's half to swap, handles for their sizes), the attach button on every free answer (photos, PDFs, text files), the correction by Claude (checks the working before it gives the verdict; a new correction updates the previous one), notes saved one by one in the account (a long tutor note or a note saved while the page loads is never lost), answers kept after a reload (chosen options, typed work, the last correction, until *Refazer*), discreet scrollbars without arrows, the topic rail (can be hidden on a wide screen), KaTeX with embedded fonts, wide-maths fitting, notes, tutor chat (it sees the course passages of the topic and what the student did on the block: options, choice, typed working, attached photos, the correction, the reference once tried), graph calculator, focus mode (one part of a concept at a time: intro, one rule, one application), countdown in calendar days, same-tab links, phone layout, storage.

Tools per page (fixed order, an option that is off is simply absent):

| Page | Header tools | Strip under header |
|---|---|---|
| Sílabo | countdown · Foco · As minhas notas · ☾/☀ · ⌃ | — |
| Resumo | countdown · Calculadora · Foco · As minhas notas · ☾/☀ · ⌃ | — |
| Revisão | countdown · Calculadora · Foco · Só erradas · Histórico · As minhas notas · ☾/☀ · ⌃ | done / right / to review + saved |
| Testes | countdown · Hoje · ☾/☀ · ⌃ | tests done + average |
| Mapa | countdown · ☾/☀ · ⌃ (the map has its own Mapa · Rotas · Treino tabs, zoom and Ouvir inside the page) | — |
| Plano | countdown · Plano original · Hoje · Esconder feitas · ☾/☀ · ⌃ | sessions done + hours |

## Speed: where the time went, and the rules that keep it short

A pack used to take long because of: long reading before the form, an extraction wave then a separate writing wave, the main thread re-reading every topic file, the map and the tests written only after the topics, a second build/check/publish round just to put the URLs in, a render check that waited 30 s on every hidden block (fixed in kit 5: the check now takes about 10–20 s), and update runs paging through whole published pages. So:

- **Form first.** Before the form: only the kit clone and the artifact list, in one message. Nothing else.
- **Every independent call in one message**, in parallel: Notion fetches, page reads, subagent launches, placeholder publishes.
- **One writing wave**: topic writers, the map writer and the test writers start together (Step 3). Each subagent reads its own sources and returns a short report, never the content.
- **Nobody re-reads the JSON to check it**: `python3 kit/build.py pack --lint [topics]` runs the quality gate per topic and lists every topic to fix at once. Writers run it on their own topics before returning.
- **One build, one check, one publish per page**: placeholders reserve the URLs first (Step 5).
- **Update = only what changed**: rewrite only the topics whose material changed or that fail `--lint`.
- Look at 3 screenshots at most. If `check.py` fails, fix everything it listed at once, then re-run once.

## Step 0 — Latest kit, latest skill, existing pack (one message, under a minute)

In **one message**, in parallel:
1. `rm -rf /tmp/sp && git clone --depth 1 https://github.com/CAFEERON21br18/claude-skills /tmp/sp && rm -rf ./kit && cp -r /tmp/sp/study-pack/kit ./kit && cat kit/VERSION`
2. List the user's artifacts (`Artifact` list, scope "all", limit 200).

**Always the latest version.** This SKILL.md goes with **kit 7.1**. If `kit/VERSION` prints a higher number, this copy of the skill is out of date: read `/tmp/sp/study-pack/SKILL.md` and follow it instead, and say once at the end that the installed skill should be re-uploaded. Never use a copy of the skill or of the kit from project files, memory or an earlier chat: only the fresh clone. Read `kit/SCHEMA.md` after the form, not before.

**Existing pack?** In the list, look for "Sílabo/Syllabus/Programa — <Course>", "Resumo — <Course>", "Revisão/Revision — <Course>", "Testes tipo/Tests — <Course>", "Mapa/Map/Carte — <Course>", "Plano — <Course>" or close names. Pass the matches to the form (`--existing "Name|Name"`): the student picks "new" or "update" **in the form**, never in a separate question. No course named yet → no `--existing`.

## Step 1 — The form (right away)

1. `python3 kit/questions.py --lang <pt|fr|en> [--existing "…"] [--from pack/pack.json] [--mine] [--calc] [--lesson-style] [--exam YYYY-MM-DD] [--methods a,b,c]`
   Flags only from what is known **without reading the material**: the user's message, the Study Pack app (`--methods` = its study-profile quiz result, plus `hansei` if on), the course name (`--calc` for maths, physics, statistics, engineering, finance), a `pack.json` already at hand (`--from`). Unknown → leave the flag out: the form's pre-selected answers stand, and the material settles them later (rules below).
2. **Always the inline form, every time, no exception** (the student asked for it: the same form as in the Study Pack app, never questions in a text message). The inline-form tool (Visualizer: `read_me` + `show_widget`) is often a **deferred tool**: if `show_widget` is not in your tool list, load it first with the tool search (query `show_widget` or `visualize`), then call `read_me` (module `elicitation`) and `show_widget` with **exactly** the printed HTML, title `study_pack_details`. Nothing else in the widget, no extra question. End the turn with one short line ("Preenche o formulário e carrega em Continuar quando acabares."); the answer comes back as the next message.
3. The answer comes back as one line (`Pack: … · Changes: … · Material: … · Theme: … · Font: … · Features: … · Exercise format: … · Source: … · Per topic: … · Methods: … · Language: … · Graph calc: … · Tutor: … · Plan: … · Deadline: … · Hours: …`). Map it to `pack.json` (Methods → `methods.learning`, Hansei → `methods.hansei: true`; no methods picked → no `methods`).
4. Only if the tool search really finds no inline-form tool: `python3 kit/questions.py … --page > form.html`, publish it as a private artifact (title "Formulário — Study Pack" in the pack language) and send only its link and one line: fill it in, press Continue, copy the line and paste it here. It is the same form; its Continue shows the same answer line as in point 3. **Never** write the questions as text, never ask them one by one, never another question tool.
5. Skipped or unanswered (unattended run) → the pre-selected answers (Focus theme, Atkinson Hyperlegible, sidebar + focus + history + progress + countdown, multiple choice + free answer, 5 per topic, conversation language, tutor yes, methods from `--methods` else active recall + spaced repetition + worked examples), settled by the material as below. Say which defaults were used.

**Answers the material settles** (silently, then one line each at the end): lesson-style picked but no such Notion page → multiple choice + free answer; lesson-style page found and the format left at its default → lesson-style; source "mine" or "50/50" but the user has no exercises → "yours"; the user has exercises and source left at "yours" → keep "yours" but say so; calculator "Decides tu" → yes if calculation-heavy; plan yes with no date → the exam date found in the material; an exam date found and plan left at "no" → keep "no" but say so.

## Step 2 — The material (after the form; always the latest)

- **Always the live source, never a copy.** Fetch the Notion pages and files now, even if a summary exists in memory, project files or an earlier chat. In update mode, also re-fetch every source in `pack.sources` and compare with the pack to see what is new or changed.
- Sources: the form's *Material* answer, Notion pages named or linked (fetch each, follow the course's child pages), uploaded files (PDF, docx, slides, images), pasted text. Course named but no source → search Notion, take the page that matches the course, say which in one line. All fetches in **one message**, in parallel.
- In the same message, search Notion for a page named like **"lesson-style"** (the user's own exercise format). If it is used, read it: its rules win.
- **Long sources (a textbook, many lectures)**: do not read them in full here. Read the table of contents / headings, make the master topic list, and note which chapters or pages belong to which topic. The writer subagents read their own chapters in Step 3.
- Collect: the master topic list, numbered 1, 2, 3… in course order, never letters, never renumbered later; the exam date; the user's own exercises with their source (sheet + number), topic, difficulty, methods, resolution (full / partial / answer only / none).
- **Statements missing** (a sheet with only answers): never invent a statement. A statement rebuilt from another page of the user's or from the answer table gets `"reconstructed": true` ("enunciado reconstituído").
- Unreadable source → say which one, continue.

**Only blockers become questions, all in one message**: statements missing (ask for the PDF), *Mine only* with topics that have none of the user's exercises (leave them without exercises, with the notice, or fill those topics with course / Claude exercises), plan wanted but no date anywhere. Nothing else is asked after the form.

Then:
- "Other" theme → copy the closest preset in `kit/themes.json`, change only colors, run `python3 kit/check_contrast.py <file>` until it passes, put the object in `pack.json` `theme`.
- Formats → exercise types: *lesson-style* = its rules (below); *Como na fonte* = keep the sheet's form (open question → `free`; MCQ / true-false only where the sheet has them); *Escolha múltipla* = `mcq`; *Resposta livre* = `free`; *V/F* = `tf`. (Fill-in-the-blank is not in the kit.)
- Write `pack/pack.json` (settings, topics, `sources` = every source used, `"kit"` = the number in `kit/VERSION`). Plan on → Step 4 now (seconds). Testes on → `python3 kit/tests.py pack` right after, so the test writers start with everyone else.

## Step 3 — Write the content (JSON only)

**One wave, in one message.** Launch together:
- **Topic writers**, up to 4 (e.g. 1–3, 4–6, 7–9, 10–11). Give each: the path to `kit/SCHEMA.md`, its topics' sources (the Notion pages / file pages / chapters it reads itself), the form's answers, the user's exercises for its topics, and these rules (Explanations, Complete corrections, Method parts, and the page rules below). While it reads the sources, it also copies into each topic's `source` the passages the tutor and the grader will need (SCHEMA.md › Course passages): this is how they know what the course says. For textbook chapters the writer extracts and writes in one go: definitions and theorems with the book's numbering, traps, worked examples with steps (what + why); every number recomputed with sympy; book errors become `bookerr` blocks ("Gralha no livro"), never fixed silently.
- **Map writer** (if `features.map`), one subagent: the skeleton and every node, from the sources and the master topic list (rules under Mapa below).
- **Test writers** (if `features.tests`), 1–2 subagents, each with its own list of test ids from `tests.json` (rules under Testes below).
- In the same message: the placeholder publishes (Step 5.1).

Every subagent writes only its own files (never `pack.json`) with a Python script (`json.dump`, never by hand) and checks every computation with sympy. Topic writers run `python3 kit/build.py pack --lint <their topics>` until it prints **LINT OK**, before returning. Each returns a report of at most 10 lines (topics done, the user's resolutions flagged as wrong, gaps in the material, facts added from outside it), never the content. Do not read their files back: `--lint` and `build.py` check them.

**Explanations — someone who reads must understand quickly.** Short is fine; unclear is not. Every notion is a **concept** (SCHEMA.md › Concepts), always in this order, in the Resumo and in the Revisão:
1. **What it is** (`intro`): a short introduction — what the notion is and what it is for — before any formula. E.g. "Le déterminant est un nombre calculé à partir d'une matrice carrée ; il dit si la matrice est inversible…".
2. **The rules, one by one** (`rules`): each rule on its own, with a short name, when to use it, the statement, and "En mots simples" (what it means and why it works). Never a list of 6 rules in one box: one rule = one entry.
3. **One application per rule** (`example` in each rule): a small exercise that uses only that rule, solved in short steps (`do` + `why`), with the result.
4. Traps last (`traps`), one sentence each.
Also:
- Define every symbol and word the first time it appears. Never "é óbvio", "basta ver", "trivialmente", "como sabemos".
- Link ideas: what this notion is needed for, what it comes from (recall links `[[n]]`).
- One idea per sentence, ≤ ~20 words, concrete words, no filler and no "AI" phrasing ("Il est important de noter que…", "En résumé…", "Plongeons dans…").
- The Revisão lesson is short: write `"lesson": "resumo"` and the Revisão shows only the key points of the Resumo concepts (first sentence of the intro, each rule's name and statement, the traps) with a link to the full explanation. Write a separate `lesson` list only when the key points of the Resumo would still be too long.
- The kit refuses thin topics (see SCHEMA.md › Quality gate). The floors are a minimum, not the goal.

**Complete corrections — exactly how you should have solved it.** Every exercise key, every Resumo example and the Revisão worked example:
- `method` ("Como abordar"): what in the statement tells you which method to use, and why that one.
- `steps`: every step written out, none skipped ("simplificando…" is not a step); each with `do` (the working) and `why` (the rule or idea that justifies it), `trap` where students usually slip.
- `answer`, and `check` ("Verificação": substitute back, test a value, check units or signs) whenever one exists.
- MCQ: each `why` is a full sentence; the right one says why it is right, each wrong one names the mistake that leads to it. The full key is shown after answering.

**Comprehension check (always, one wave).** When the writers are done, give each topic group to a **fresh subagent that has not seen the source**, all in one message. It reads the Resumo and Revisão parts (method parts included) as a student and **fixes in place** (Python edit of the JSON, then `--lint`) every sentence, step or symbol it cannot follow and every correction step that jumps, whenever the file itself holds what is needed (define the symbol, split the step, add the missing `why`). It returns only what needs the source (at most 10 lines); fix those with targeted edits, then build.

**Mapa** (only if `features.map`; the map writer reads `kit/MAP-GUIDE.md`): `pack/map.json`, written alongside the topics; every card points to its topic (`topic`, from the master list). Choose the engine switches from the course, never from the look:
- `kind`: `causal` (history, geography, economics, literature), `prereq` (maths, physics, CS, grammar), `process` (biology, chemistry, algorithms, procedures).
- `layout`: `timeline` when a real calendar orders the ideas (one coloured band per theme, `cols` in order), else `layers` (the engine orders by dependency).
- 1–5 `groups` (the main themes), 15–50 `nodes`, every arrow with a one-sentence `why`, 4–8 `routes` (guided paths; each step must be an edge).
Every node needs `label` (≤ 40 chars), `text` (one line), `ctx` (context), `what` (3–5 short sentences), `keys` (3–5 things to remember), and where the material allows `terms`, `hook` (a picture to remember), `pages`. The map writer writes the skeleton (groups, cols, nodes with label/text/topic, edges, routes), then fills every node from the user's material. Dyslexia-friendly rules: sentences ≤ 18 words, one idea per sentence, concrete words. Nothing outside the user's material goes in the main fields: put it in `extra` (shown as "Acrescentado por Claude") and say so in the final message. Add `"map": true` to `features` and `"mapa": ""` to `urls`.

**Sílabo** (`syllabus`): 2–6 bullets per topic, ≤ 12 words, noun phrases / rules / formulas, no sentences, no filler. Every exam-relevant rule, nothing invented.

**Resumo** (`resumo` + `examples`): every definition, theorem, rule and method of the topic, explained as concepts (what it is → the rules one by one → one application per rule), course notation; `trap` / `bookerr` blocks beside them. **≥ 3 solved examples** per topic, simple → exam level, different methods: the user's exercises with resolutions first, then course examples, then new ones. Every step has `do` + `why` (+ `trap` where students slip). Origin label: the real source, or `"new"` → "Novo". Never label an invented example with a course source. When an MCQ is reused as an example, keep only the solution steps: drop sentences about the options ("A troca…", "A opção B…", "C e D…").

**Revisão** (`lesson`, `worked`, `exercises`): the key points of the Resumo concepts (`"lesson": "resumo"`), one `worked` example, then the exercises.

**Method parts** (only when `pack.methods` is set; shapes and minimums in `kit/SCHEMA.md` › Method parts). The pack adapts to how the student learns: every method listed gets its own part in **every topic** (`topics/<n>.json › parts`), and the build refuses a missing one. Write them from the same material, same notation, same correction rules (every exercise inside a part has a complete key). No flashcards, ever.
- **Active recall**: closed-book questions on the core of the topic (what, why, when), short answers; `keys` = the 3–5 points a good "write everything you remember" page must contain.
- **Spaced repetition**: 4–6 quick questions answerable in 5 minutes in total, the ones worth seeing again after 1, 3, 7 days.
- **Learning by doing**: give every plain exercise a `level` (1 direct application · 2 one extra step · 3 exam level), at least one of each; add exercises if needed.
- **Kumon**: 3–5 levels of very short drills (≥ 3 each), one small step harder per level, the last close to exam level; each drill tests one thing.
- **Worked examples**: 2–3 solved examples (not the Resumo ones), each followed by its twin: the same problem with other numbers, same method.
- **Shuhari**: Shu = the model problem again with `hints` that walk its steps; Ha = the same method on a changed case; Ri = an open `free` problem (choose the method, invent a case, explain).
- **Problem first**: a starter problem solvable by intuition before the lesson, ≥ 2 progressive `hints`, and `compare`: how the lesson's method solves it and why it beats a first try.
- **Interleaving** (from topic 2): ≥ 4 exercises mixing this topic with earlier ones (`topic` on each), similar-looking on purpose so the student must first recognise the topic; at least one from this topic.
- **Feynman**: one task "explain … to a 12-year-old" on the hardest idea of the topic, and 4–6 checklist points a good explanation covers (the idea, an example, the why, no jargon).
- **Mind map**: the topic as a centre + 3–6 branches of 2–4 short leaves (≤ 6 words), and 3+ `blanks` on leaves worth recalling.
- **SQ3R**: a 2–3 sentence survey of the topic, 3–5 guiding questions the Resumo answers, and the `recap` answers in the same order.
- **Cornell**: 4–8 rows, cue = a question or keyword, note = its short answer; a 2–3 sentence summary.
- **Hansei** (`hansei: true`): nothing to write; optionally 1 topic-specific question in `parts.hansei`.
- Time method (`pomodoro` · `kaizen` · `finnish`): nothing to write in the pages.

Exercise selection:
- *Mine only, All*: every user exercise under its topic, nothing added; a topic with none gets the notice. *Mine only, N*: the best N per topic — most exam-relevant first, then variety (each method once, easy → exam level, no two testing the same thing the same way); fewer than N → all of them + `shortage` notice.
- *50/50, All*: every user exercise + as many by Claude, aimed at what theirs covers least. *50/50, N*: half the user's (chosen as above, rounded up), half Claude's in the same style.
- *Yours*: course exercises first, then new ones in the same style.

Resolutions given by the user: they are the answer key — keep their steps and notation, explain each step (what, why, trap). Missing steps: complete them, `by_claude: true`. Check every resolution (recompute with sympy); a wrong step is never fixed silently: `flag` with the text and the correction. No resolution: write one and verify it.

**lesson-style rules** (when chosen; the Notion page wins if it says more): `mcq` with exactly 4 options A–D; calculation questions `gate: true` ("Resolve no papel primeiro" + "Já resolvi — mostrar opções") and `free_too: true` (paste working or a photo, Claude grades it); maths options one per line (default layout), each on a single line; every wrong option is a typical mistake and its `why` names it; the correct letter varies (never the same letter more than twice in a row).

Text: `**bold**`, never italics; maths in `$…$` / `$$…$$`; recall links `[[n]]` when Recall is on.

**Testes** (only if `features.tests`; needs the plan for the daily tests): `python3 kit/tests.py pack` (end of Step 2) writes `pack/tests.json` with every test, its topics and how many questions it needs (`need`), consistent with the plan: one **daily test** per plan day on that day's topics (so a student who studies 3 topics a day gets a short test on those 3 at the end of the day), **topic tests** on blocks of 3 topics (a mini test after every 3 topics), and 2 **full mock tests** at the end, like two exam papers. Each test writer writes `pack/tests-<k>.json` = `{"<test id>": [questions…]}` for its test ids, then `python3 kit/tests.py pack pack/tests-*.json` merges them into `tests.json`. Questions: **new** questions (not copies of the Revisão exercises), same style, types and difficulty as the exam and as the Revisão, mixed types, every one with `topic` and a complete correction (same rules as above). Daily tests check that day's material only; mocks look like the real test. Add `"tests": true` to `features` and `"testes": ""` to `urls`. Re-running `tests.py` after a plan change keeps the questions of tests whose id did not change.

## Step 4 — Plan (only if Plano = yes; run at the end of Step 2)

Put the settings in `pack.json` → `plan` (start = today, `hours`: "auto" or the number, `busy` days with other exams and their notes, `weights` for heavy topics, `hours_note` in the pack language), then `python3 kit/plan.py pack`. It prints what had to be cut when time is short: say it in the final message. With Testes on, each day ends with its 15-min daily test (linked to the Testes page); run `tests.py` right after it.

The Plano adapts itself in the page (nothing to write, never edit the plan for it): sessions of past days that were not ticked move to the next days (learning and exercises first), the next days' load follows the student's real pace over the last 4 days (50–100 % of the plan), a topic scored under 60 % in a finished test gets a 20-min extra review the next day, and when time runs out only plain reviews are dropped (learning, exercises and extra reviews never are). A box says what was adjusted; "Plano original" shows the plan as made.

## Step 5 — Build, check, publish (once)

1. **Reserve the URLs** (new pack, or a page added to a pack): `python3 kit/build.py pack --placeholders` writes one tiny page per new page in `pack/placeholders/`. Publish each one (same message as the Step 3 wave; icon "book", "map" for the Mapa, "check" for the Testes) and put the URLs in `pack.json` → `urls` (`testes` and `mapa` included). Update: the URLs are already in `pack.json`.
2. `python3 kit/build.py pack --out pack/out` (stops on any schema error: fix the JSON, never the HTML).
3. `python3 kit/check.py pack/out --shots` must print **ALL CHECKS PASSED** (no page overflow at 400 / 1440 px light & dark, nothing clipped, 0 KaTeX errors, no raw `$`, no JS error, fixed header and tool order, no new-tab links, interactions work). It takes about 10–20 s. Look at 3 shots at most in `pack/out/shots/` (a header, the densest maths block, phone dark). On a failure, fix the JSON for everything listed, rebuild, re-check once.
4. Load `artifact-capabilities` and declare what the pages use: account storage (`db`) and viewer identity (`user`) for notes, history and ticks; asking Claude **with images** (`sample: {images: true}`) for the tutor and the grading (Sílabo, Resumo, Revisão, Testes): without `images: true` the photos and PDFs attached to an answer cannot be graded. Plano and Mapa: `db` + `user` only (the build warns that `sample` is mentioned in the shared code; ignore it for those two).
5. Publish every page to its `url`, all in one message, on the version from the placeholder's publish result (update: from the read in Update mode). The pages already carry each other's URLs: no second build, no second publish.
6. Adding the Mapa or the Testes to an existing pack: its placeholder gives the URL; the existing pages are rebuilt with the new tab and published to their own URLs in the same step (progress is kept: storage keys do not change). Adding the Testes to an existing plan: set `features.tests`, re-run `plan.py` only if the user agrees to lose the old ticks (say so); otherwise keep `plan.json` and the daily tests are made only for days that already have a `quiz`.

## Update mode (the form said "Update: …")
- Read every page of the pack in **one message**, in parallel: `Artifact` `action:"read"` **without `path`** (this is what lets you republish it later), and `read` with `path:"index.html"` saved to a file for `extract.py`. Do not page through a big result: `extract.py` reads the saved file. Only if a publish is later refused because a page was not read in full, read that page's saved file to the end and retry.
- `python3 kit/extract.py pack <saved pages…>` rebuilds `pack/` (pack.json, topics, plan.json, map.json, tests.json) from kit pages. Then `python3 kit/build.py pack --lint`: rewrite (Step 3) only the topics it lists and the topics whose material is new or changed (Step 2); leave the others as they are. `extract.py` says when the pack was built with an older kit. Keep `slug`, `storage`, `urls`, topic numbers and exercise ids as they are. A topic without `source` (packs built before kit 6) gets its course passages from the sources in `pack.json` › `sources`, so the tutor and the grader know the course too. A pack built before kit 7 has its explanations as loose cards: `--lint` lists every topic; rewrite only `resumo` and `lesson` as concepts (keep examples, exercises and parts as they are).
- **Old pack (no kit data)**: infer the settings from the page (theme, font, language, features, count) and write `pack.json`. Copy its storage keys into `"storage"` so progress survives: the localStorage key (e.g. `cdi-revisao-v1`, `lp-revision-v2`) in `storage.ls.revisao`, the db document name (e.g. `revisao`, `lp-revision-v2`) in `storage.docs.revisao`, and the same for `plano` and the theme prefix.
- Exercises: the same exercise (same sheet + number) keeps its id; new ones take the next numbers. Attempts on removed exercises show as "Exercício da versão anterior": say so at the end.
- Plano kept: never move dated sessions (ticks are keyed by date + index); only update texts, counts and links. A plan rebuilt from scratch loses the old ticks: say so at the end.
- Settings: the form's option answers count only if the student ticked "Mudar as opções abaixo" (or the form was pre-filled with `--from`); otherwise keep everything in `pack.json`.
- Publish to the existing `url` of each page (Step 5). Finish with what changed, per page.

## Finish

A few lines only: what was built or updated (the cards carry the links), anything missing from the material, exercises from the user / the course / written by Claude, **the list of the user's resolutions flagged as wrong** (exercise + step), what the plan had to cut, how many tests and questions were written, which map facts come from outside the user's material (`extra`), which study methods got their own parts, and anything that couldn't be enabled (tutor, account storage), which form answers the material settled (Step 1), and, if the clone was newer than this skill, that the skill should be re-uploaded. Say once that formulas copy as LaTeX (select + copy, or double-click a formula). No recap of the steps.

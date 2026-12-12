#!/usr/bin/env python3
"""study-pack kit — update mode: rebuild PACK_DIR from the published pages.

    python3 extract.py PACK_DIR page1.html [page2.html ...]

Each kit page carries <script id="pack-config"> and <script id="pack-src">. This writes pack.json,
topics/<n>.json and plan.json so you can merge the new material and rebuild with the SAME ids,
storage keys and URLs. A page without these blocks is an old (pre-kit) pack: the script says so;
then infer the settings from the page and write pack.json yourself (keep its storage keys: see SKILL.md).
"""
import sys, re, json, html, pathlib
KIT_VERSION = (pathlib.Path(__file__).resolve().parent / 'VERSION').read_text().strip()

def block(s, id_):
    m = re.search(rf'<script type="application/json" id="{id_}">(.*?)</script>', s, re.S)
    return json.loads(m.group(1).replace('<\\/', '</')) if m else None

def main(d, files):
    d = pathlib.Path(d); (d / 'topics').mkdir(parents=True, exist_ok=True)
    pack = None; topics = {}; plan = None; mp = None; tests = None; old = []; built = set()
    for f in files:
        s = open(f, encoding='utf-8').read()
        cfg, src = block(s, 'pack-config'), block(s, 'pack-src')
        for n, passages in (block(s, 'pack-course') or {}).items():
            topics.setdefault(int(n), {'n': int(n)})['source'] = passages
        if not cfg or src is None:
            old.append(f); continue
        page = cfg.pop('page'); cfg.pop('built', None); built.add(cfg.pop('kit', 'study-pack kit ?'))
        pack = pack or cfg
        if page == 'plano':
            plan = src
        elif page == 'mapa':
            mp = src
        elif page == 'testes':
            tests = src
        else:
            for n, part in src.items():
                topics.setdefault(int(n), {'n': int(n)}).update({k: v for k, v in part.items() if v is not None})
    if pack:
        json.dump(pack, open(d / 'pack.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for n, t in topics.items():
            json.dump(t, open(d / 'topics' / f'{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if plan:
            json.dump(plan, open(d / 'plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if mp:
            json.dump(mp, open(d / 'map.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if tests:
            json.dump(tests, open(d / 'tests.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'pack.json + {len(topics)} topics' + (' + plan.json' if plan else '') + (' + map.json' if mp else '') + (' + tests.json' if tests else '') + f' written to {d}')
    for k in sorted(built):
        v = k.rsplit(' ', 1)[-1]
        if v != KIT_VERSION:
            print(f'BUILT WITH AN OLDER KIT ({k}, this kit is {KIT_VERSION}): bring every topic up to the current quality gate before building')
    for f in old:
        print(f'OLD PACK (no kit data): {f} — infer settings from the page, keep its storage keys')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])

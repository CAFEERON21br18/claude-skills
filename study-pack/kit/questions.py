#!/usr/bin/env python3
"""study-pack kit — the personalization form: ALWAYS the same questions, in the same order, whatever was found.

    python3 questions.py --lang pt [--existing "Name|Name"] [--from pack/pack.json] [--mine] [--calc] [--lesson-style] [--exam 2026-11-06] [--methods a,b] [--text]

Prints the HTML for the one inline form (Visualizer show_widget, elicitation module). Pass it unchanged.
The flags never add or remove a question: they only pre-select answers, so the form looks the same every time.
The student changes anything they like and presses Continue once, at the end.
--existing      packs of this course already published (names, "|"-separated): offered as "Update: <name>"; one name → pre-selected
--from          an existing pack.json (update mode): pre-selects every answer from it
--mine          the user said they have their own exercises (pre-selects 50/50)
--calc          the course is calculation-heavy (pre-selects the graph calculator)
--lesson-style  the Notion page "lesson-style" is known to exist (pre-selects it)
--exam          exam date already known (pre-fills the deadline and turns the plan on)
--methods       learning methods to pre-select, comma-separated (from the app's study-profile quiz, or what the user said); add hansei to pre-select it
--text          prints the plain-text fallback instead (numbered questions, theme colors as hex)
"""
import json, argparse, pathlib, html
KIT = pathlib.Path(__file__).resolve().parent

L = {
 'pt': {'title': 'Detalhes do pacote de estudo', 'skip': 'Saltar', 'go': 'Continuar', 'other': 'Outro',
        'intro': 'Responde a tudo, muda o que quiseres, e carrega em Continuar só quando terminares.',
        'pq': 'Pacote', 'new': 'Criar um pacote novo', 'upd': 'Atualizar: {}',
        'cq': 'Se atualizas, o que muda? (sem «Mudar as opções abaixo», o pacote guarda as suas)', 'chg': ['Juntar material novo', 'Mudar as opções abaixo', 'Juntar uma página que falta', 'Refazer os exercícios'],
        'matq': 'Onde está o material? (página Notion, ficheiros que juntaste…; deixa em branco se já disseste)', 'mat_ph': 'ex.: Notion › IST › CDI, aulas 1–11',
        'ls_hint': ' (se existir no Notion)',
        'q': ['Que tema de cores queres?', 'Que letra?', 'Que funções queres nas páginas?', 'Em que formato são os exercícios?',
              'De onde vêm os exercícios?', 'Quantos exercícios por tópico?', 'Em que língua?', 'Juntar uma calculadora gráfica?',
              'Juntar o chat tutor (perguntas e notas do que não percebeste)?', 'Fazer um plano de estudo?', 'Data do teste ou exame', 'Horas por dia'],
        'fonts': [('Atkinson Hyperlegible', 'a mais legível'), ('Lexend', 'leitura fluida'), ('OpenDyslexic', 'feita para dislexia'), ('IBM Plex Sans', 'clássica')],
        'feat': ['Barra lateral', 'Modo foco', 'Histórico', 'Progresso', 'Contagem decrescente', 'Links para tópicos anteriores', 'Só erradas', 'Mapa de ideias (página extra)', 'Testes tipo e teste do dia (página extra)'],
        'fmt': ['A minha página lesson-style', 'Como na fonte', 'Escolha múltipla', 'Resposta livre corrigida pelo Claude', 'Verdadeiro / falso'],
        'src': [('Só os meus', 'mine'), ('50/50 meus e teus', 'mix'), ('Os teus (curso + Claude)', 'yours')],
        'all': 'Todos os meus', 'yes': 'Sim', 'no': 'Não', 'auto': 'Decides tu', 'theme_other': 'Outro (descreve)',
        'mq': 'Que métodos de estudo? (cada um junta a sua parte a cada tópico; 2 a 4 é o ideal)',
        'm': ['Recordação ativa', 'Repetição espaçada', 'Aprender fazendo (exercícios por níveis)', 'Kumon', 'Exemplos resolvidos', 'Shuhari', 'Problema primeiro', 'Prática intercalada', 'Feynman', 'Mapa mental', 'SQ3R', 'Notas Cornell', 'Hansei (reflexão de 2 min)']},
 'fr': {'title': "Détails du pack d'étude", 'skip': 'Passer', 'go': 'Continuer', 'other': 'Autre',
        'intro': 'Réponds à tout, change ce que tu veux, et clique sur Continuer seulement quand tu as fini.',
        'pq': 'Pack', 'new': 'Créer un nouveau pack', 'upd': 'Mettre à jour : {}',
        'cq': 'Si tu mets à jour, qu’est-ce qui change ? (sans « Changer les options ci-dessous », le pack garde les siennes)', 'chg': ['Ajouter du nouveau contenu', 'Changer les options ci-dessous', 'Ajouter une page qui manque', 'Refaire les exercices'],
        'matq': 'Où est le contenu du cours ? (page Notion, fichiers joints… ; laisse vide si tu l’as déjà dit)', 'mat_ph': 'ex. : Notion › Fac › Algèbre, cours 1–8',
        'ls_hint': ' (si elle existe dans Notion)',
        'q': ['Quel thème de couleurs veux-tu ?', 'Quelle police ?', 'Quelles fonctions veux-tu dans les pages ?', 'Quel format pour les exercices ?',
              "D'où viennent les exercices ?", "Combien d'exercices par thème ?", 'Dans quelle langue ?', 'Ajouter une calculatrice graphique ?',
              "Ajouter le chat tuteur (questions et notes de ce que tu n'as pas compris) ?", "Faire un plan d'étude ?", "Date du test ou de l'examen", 'Heures par jour'],
        'fonts': [('Atkinson Hyperlegible', 'la plus lisible'), ('Lexend', 'lecture fluide'), ('OpenDyslexic', 'faite pour la dyslexie'), ('IBM Plex Sans', 'classique')],
        'feat': ['Barre latérale', 'Mode focus', 'Historique', 'Progression', 'Compte à rebours', 'Liens vers les thèmes précédents', 'Erreurs seulement', "Carte d'idées (page en plus)", 'Tests types et test du jour (page en plus)'],
        'fmt': ['Ma page lesson-style', 'Comme dans la source', 'QCM', 'Réponse libre corrigée par Claude', 'Vrai / faux'],
        'src': [('Seulement les miens', 'mine'), ('50/50 les miens et les tiens', 'mix'), ('Les tiens (cours + Claude)', 'yours')],
        'all': 'Tous les miens', 'yes': 'Oui', 'no': 'Non', 'auto': 'Tu décides', 'theme_other': 'Autre (décris)',
        'mq': "Quelles méthodes d'étude ? (chacune ajoute sa partie à chaque thème ; 2 à 4, c'est l'idéal)",
        'm': ['Rappel actif', 'Répétition espacée', 'Apprendre en faisant (exercices par niveaux)', 'Kumon', 'Exemples résolus', 'Shuhari', "Le problème d'abord", 'Pratique entrelacée', 'Feynman', 'Carte mentale', 'SQ3R', 'Notes Cornell', 'Hansei (réflexion de 2 min)']},
 'en': {'title': 'Study pack details', 'skip': 'Skip', 'go': 'Continue', 'other': 'Other',
        'intro': 'Answer everything, change anything you like, and press Continue only when you are done.',
        'pq': 'Pack', 'new': 'Make a new pack', 'upd': 'Update: {}',
        'cq': 'If updating, what changes? (without "Change the options below", the pack keeps its own)', 'chg': ['Add new material', 'Change the options below', 'Add a missing page', 'Redo the exercises'],
        'matq': 'Where is the course material? (Notion page, attached files…; leave blank if you already said)', 'mat_ph': 'e.g. Notion › Uni › Linear algebra, lectures 1–8',
        'ls_hint': ' (if it exists in Notion)',
        'q': ['Which color theme do you want?', 'Which font?', 'Which features do you want on the pages?', 'Which format for the exercises?',
              'Where should the exercises come from?', 'How many exercises per topic?', 'Which language?', 'Add a graph calculator?',
              "Add the tutor chat (questions, and notes of what you didn't get)?", 'Make a study plan?', 'Test or exam date', 'Hours per day'],
        'fonts': [('Atkinson Hyperlegible', 'most readable'), ('Lexend', 'smooth reading'), ('OpenDyslexic', 'made for dyslexia'), ('IBM Plex Sans', 'classic')],
        'feat': ['Sidebar', 'Focus mode', 'Question history', 'Progress', 'Exam countdown', 'Links to earlier topics', 'Missed only', 'Idea map (extra page)', 'Practice tests and daily test (extra page)'],
        'fmt': ['My lesson-style page', 'As in the source', 'Multiple choice', 'Free answer graded by Claude', 'True / false'],
        'src': [('Mine only', 'mine'), ('50/50 mine and yours', 'mix'), ('Yours (course + Claude)', 'yours')],
        'all': 'All of mine', 'yes': 'Yes', 'no': 'No', 'auto': 'You decide', 'theme_other': 'Other (describe)',
        'mq': 'Which study methods? (each adds its own part to every topic; 2 to 4 is best)',
        'm': ['Active recall', 'Spaced repetition', 'Learning by doing (graded exercises)', 'Kumon', 'Worked examples', 'Shuhari', 'Problem first', 'Interleaving', 'Feynman', 'Mind map', 'SQ3R', 'Cornell notes', 'Hansei (2-min reflection)']},
}
FEAT_KEYS = ['sidebar', 'focus', 'history', 'progress', 'countdown', 'recall', 'review_only', 'map', 'tests']
FMT_KEYS = ['lesson-style', 'source', 'mcq', 'free', 'tf']
METHOD_KEYS = ['active_recall', 'spaced', 'learning_by_doing', 'kumon', 'worked_examples', 'shuhari', 'problem_first', 'interleaving', 'feynman', 'mindmap', 'sq3r', 'cornell', 'hansei']
DEFAULT_METHODS = ['active_recall', 'spaced', 'worked_examples']

def picked(a):
    m = [x.strip().replace('blurting', 'active_recall') for x in (a.methods or '').split(',') if x.strip()]
    return [x for x in m if x in METHOD_KEYS] or DEFAULT_METHODS

def answers(a):
    """The pre-selected answers. Same keys every time; only the values change."""
    P = json.load(open(a.from_, encoding='utf-8')) if a.from_ else {}
    F = P.get('features', {}); X = P.get('exercise', {}); M = P.get('methods', {})
    ex = a.exam or (P.get('exam') or {}).get('date', '')
    names = [n.strip() for n in (a.existing or '').split('|') if n.strip()] or ([P.get('course', '')] if P else [])
    meth = (M.get('learning', []) + (['hansei'] if M.get('hansei') else [])) if M else picked(a)
    if a.methods and not P:
        meth = picked(a)
    return {
        'existing': names, 'pack': ('upd0' if len(names) == 1 or P else 'new'), 'changes': [],
        'theme': P.get('theme') if isinstance(P.get('theme'), str) else ('other' if P.get('theme') else 'focus'),
        'font': P.get('font', 'Atkinson Hyperlegible'),
        'features': [k for k in FEAT_KEYS if F.get(k)] if F else ['sidebar', 'focus', 'history', 'progress', 'countdown'],
        'format': X.get('format') or (['lesson-style'] if a.lesson_style else ['mcq', 'free']),
        'source': X.get('source') or ('mix' if a.mine else 'yours'),
        'count': str(X.get('count', 5)),
        'methods': meth, 'lang': P.get('lang', a.lang),
        'calc': ('yes' if F.get('calc') else 'no') if F else ('yes' if a.calc else 'auto'),
        'tutor': 'no' if F and not F.get('tutor') else 'yes',
        'plan': ('yes' if F.get('plan') else 'no') if F else ('yes' if ex else 'no'),
        'deadline': ex, 'hours': str((P.get('plan') or {}).get('hours', 'auto')),
    }

HEAD = '<svg viewBox="0 0 20 20" fill="currentColor"><path d="M11.586 2a1.5 1.5 0 0 1 1.06.44l2.914 2.914a1.5 1.5 0 0 1 .44 1.06V16.5a1.5 1.5 0 0 1-1.5 1.5h-9a1.5 1.5 0 0 1-1.492-1.347L4 16.5v-13A1.5 1.5 0 0 1 5.5 2zM5.5 3a.5.5 0 0 0-.5.5v13a.5.5 0 0 0 .5.5h9a.5.5 0 0 0 .5-.5V7h-2.5A1.5 1.5 0 0 1 11 5.5V3zm7.04 10.304a.5.5 0 0 1 .92.392c-.295.69-.871 1.304-1.66 1.304-.487 0-.892-.234-1.2-.574-.309.34-.713.574-1.2.574-.486 0-.892-.233-1.2-.574-.31.34-.714.574-1.2.574a.5.5 0 0 1 0-1c.212 0 .52-.18.74-.696l.034-.067a.5.5 0 0 1 .886.067c.221.516.528.696.74.696.213 0 .52-.18.74-.696l.035-.067a.5.5 0 0 1 .885.067c.22.516.527.696.74.696s.519-.18.74-.696m0-4a.5.5 0 0 1 .92.392c-.295.69-.871 1.304-1.66 1.304-.487 0-.892-.234-1.2-.574-.309.34-.713.574-1.2.574-.486 0-.892-.233-1.2-.574-.31.34-.714.574-1.2.574a.5.5 0 0 1 0-1c.212 0 .52-.18.74-.696l.034-.067a.5.5 0 0 1 .886.067c.221.516.528.696.74.696.213 0 .52-.18.74-.696l.035-.067a.5.5 0 0 1 .885.067c.22.516.527.696.74.696s.519-.18.74-.696M12 5.5a.5.5 0 0 0 .5.5h2.293L12 3.207z"/></svg>'
CARD = 'border-radius:12px; padding:12px 14px; display:flex; flex-direction:column; gap:8px; align-items:flex-start; text-align:left; min-width:150px; box-shadow:0 1px 2px rgba(0,0,0,0.04)'
e = lambda s: html.escape(str(s), quote=True)

def pill(v, label, on=False, other=False):
    return f'<button type="button" class="elicit-pill" data-value="{e(v)}"{" aria-pressed=\"true\"" if on else ""}{" data-other" if other else ""}>{e(label)}</button>'

def group(q, name, inner, multi=False, other_for=None):
    o = f'<input type="text" class="elicit-other" data-for="{name}" placeholder="…" hidden>' if other_for else ''
    return f'<div class="elicit-group"><label class="elicit-question">{e(q)}</label><div class="elicit-pills" data-name="{name}" data-multi="{"true" if multi else "false"}">{inner}</div>{o}</div>'

def html_form(a):
    S = L[a.lang]; T = json.load(open(KIT / 'themes.json', encoding='utf-8')); Q = S['q']; A = answers(a); out = []
    packs = pill('new', S['new'], on=A['pack'] == 'new') + ''.join(pill(f'upd{i}', S['upd'].format(n), on=A['pack'] == f'upd{i}') for i, n in enumerate(A['existing']))
    out.append(group(S['pq'], 'pack', packs))
    out.append(group(S['cq'], 'changes', ''.join(pill(f'c{i}', l) for i, l in enumerate(S['chg'])), multi=True))
    out.append(f'<div class="elicit-group"><label class="elicit-question">{e(S["matq"])}</label><textarea class="elicit-textarea" data-name="material" rows="2" placeholder="{e(S["mat_ph"])}"></textarea></div>')
    cards = ''
    for k, t in T.items():
        if k.startswith('_'):
            continue
        c = t['light']; sw = ''.join(f'<span style="width:18px;height:18px;border-radius:5px;border:1px solid rgba(0,0,0,.12);background:{c[x]}"></span>' for x in ('band', 'bg', 'accent', 'accent2'))
        cards += f'<button type="button" class="elicit-pill" data-value="{k}"{" aria-pressed=\"true\"" if A["theme"] == k else ""} style="{CARD}"><span style="display:flex;gap:4px">{sw}</span><span style="font-size:13px;font-weight:500">{e(t["name"][a.lang].split(" (")[0])}</span>' + (f'<span style="font-size:11px;color:var(--text-muted)">{e(t["name"][a.lang].split("(")[1].rstrip(")"))}</span>' if '(' in t['name'][a.lang] else '') + '</button>'
    cards += f'<button type="button" class="elicit-pill" data-value="other" data-other{" aria-pressed=\"true\"" if A["theme"] == "other" else ""} style="{CARD}"><i class="ti ti-palette" style="font-size:18px" aria-hidden="true"></i><span style="font-size:13px;font-weight:500">{e(S["theme_other"])}</span></button>'
    out.append(group(Q[0], 'theme', cards, other_for='theme'))
    known = [f for f, _ in S['fonts']]
    fonts = ''.join(f'<button type="button" class="elicit-pill" data-value="{e(f)}"{" aria-pressed=\"true\"" if A["font"] == f else ""} style="{CARD}"><span style="font-size:13px;font-weight:500">{e(f)}</span><span style="font-size:11px;color:var(--text-muted)">{e(d)}</span></button>' for f, d in S['fonts'])
    fonts += pill('other', S['other'], on=A['font'] not in known, other=True)
    out.append(group(Q[1], 'font', fonts, other_for='font'))
    out.append(group(Q[2], 'features', ''.join(pill(k, l, on=k in A['features']) for k, l in zip(FEAT_KEYS, S['feat'])), multi=True))
    out.append(group(Q[3], 'exercise_format', ''.join(pill(k, l + (S['ls_hint'] if k == 'lesson-style' else ''), on=k in A['format']) for k, l in zip(FMT_KEYS, S['fmt'])), multi=True))
    out.append(group(Q[4], 'source', ''.join(pill(v, l, on=v == A['source']) for l, v in S['src'])))
    counts = [pill('all', S['all'], on=A['count'] == 'all')] + [pill(n, n, on=n == A['count']) for n in ('3', '5', '8', '10')]
    counts += pill('other', S['other'], on=A['count'] not in ('all', '3', '5', '8', '10'), other=True)
    out.append(group(Q[5], 'per_topic', ''.join(counts), other_for='per_topic'))
    out.append(group(S['mq'], 'methods', ''.join(pill(k, l, on=k in A['methods']) for k, l in zip(METHOD_KEYS, S['m'])), multi=True))
    out.append(group(Q[6], 'language', pill('pt', 'Português', on=A['lang'] == 'pt') + pill('fr', 'Français', on=A['lang'] == 'fr') + pill('en', 'English', on=A['lang'] == 'en')))
    out.append(group(Q[7], 'graph_calc', pill('yes', S['yes'], on=A['calc'] == 'yes') + pill('no', S['no'], on=A['calc'] == 'no') + pill('auto', S['auto'], on=A['calc'] == 'auto')))
    out.append(group(Q[8], 'tutor', pill('yes', S['yes'], on=A['tutor'] == 'yes') + pill('no', S['no'], on=A['tutor'] == 'no')))
    out.append(group(Q[9], 'plan', pill('yes', S['yes'], on=A['plan'] == 'yes') + pill('no', S['no'], on=A['plan'] == 'no')))
    out.append(f'<div class="elicit-group"><label class="elicit-question">{e(Q[10])}</label><input type="date" class="elicit-date" data-name="deadline"{f" value=\"{e(A["deadline"])}\"" if A["deadline"] else ""}></div>')
    hrs = ('auto', '1', '2', '3', '4')
    out.append(group(Q[11], 'hours', pill('auto', S['auto'], on=A['hours'] == 'auto') + ''.join(pill(h, h + 'h', on=A['hours'] == h) for h in hrs[1:]) + pill('other', S['other'], on=A['hours'] not in hrs, other=True), other_for='hours'))
    intro = f'<p style="font-size:13px;color:var(--text-muted);margin:0 0 4px">{e(S["intro"])}</p>'
    return (f'<h2 class="sr-only">{e(S["title"])}</h2><form class="elicit"><div class="elicit-header">{HEAD}<span>{e(S["title"])}</span></div><div class="elicit-body">{intro}{"".join(out)}</div>'
            f'<div class="elicit-footer"><button type="button" class="elicit-skip">{e(S["skip"])}</button><button type="button" class="elicit-submit">{e(S["go"])}</button></div></form>')

def text_form(a):
    S = L[a.lang]; T = json.load(open(KIT / 'themes.json', encoding='utf-8')); Q = S['q']; A = answers(a); out = [S['intro'], '']
    ck = lambda on: ' ✓' if on else ''
    rows = [
        (S['pq'], ' · '.join([S['new'] + ck(A['pack'] == 'new')] + [S['upd'].format(n) + ck(A['pack'] == f'upd{i}') for i, n in enumerate(A['existing'])])),
        (S['cq'], ' · '.join(S['chg'])),
        (S['matq'], ''),
        (Q[0], '\n' + '\n'.join(f'   {i}) {t["name"][a.lang]} — {t["light"]["band"]} / {t["light"]["bg"]} / {t["light"]["accent"]} / {t["light"]["accent2"]}{ck(A["theme"] == k)}' for i, (k, t) in enumerate([(k, t) for k, t in T.items() if not k.startswith('_')], 1)) + f'\n   7) {S["theme_other"]}'),
        (Q[1], ' · '.join(f + ck(A['font'] == f) for f, _ in S['fonts']) + f' · {S["other"]}'),
        (Q[2], ' · '.join(l + ck(k in A['features']) for k, l in zip(FEAT_KEYS, S['feat']))),
        (Q[3], ' · '.join(l + (S['ls_hint'] if k == 'lesson-style' else '') + ck(k in A['format']) for k, l in zip(FMT_KEYS, S['fmt']))),
        (Q[4], ' · '.join(l + ck(v == A['source']) for l, v in S['src'])),
        (Q[5], ' · '.join(x + ck(v == A['count']) for x, v in [(S['all'], 'all'), ('3', '3'), ('5', '5'), ('8', '8'), ('10', '10')])),
        (S['mq'], ' · '.join(l + ck(k in A['methods']) for k, l in zip(METHOD_KEYS, S['m']))),
        (Q[6], ' · '.join(l + ck(A['lang'] == k) for k, l in (('pt', 'Português'), ('fr', 'Français'), ('en', 'English')))),
        (Q[7], f'{S["yes"]}{ck(A["calc"] == "yes")} · {S["no"]}{ck(A["calc"] == "no")} · {S["auto"]}{ck(A["calc"] == "auto")}'),
        (Q[8], f'{S["yes"]}{ck(A["tutor"] == "yes")} · {S["no"]}{ck(A["tutor"] == "no")}'),
        (Q[9], f'{S["yes"]}{ck(A["plan"] == "yes")} · {S["no"]}{ck(A["plan"] == "no")}'),
        (Q[10], A['deadline']),
        (Q[11], f'{S["auto"]}{ck(A["hours"] == "auto")} · 1h · 2h · 3h · 4h'),
    ]
    for n, (q, opts) in enumerate(rows, 1):
        out.append(f'{n}. {q} {opts}'.rstrip())
    return '\n'.join(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--lang', default='pt', choices=['pt', 'fr', 'en'])
    ap.add_argument('--existing', default=''); ap.add_argument('--from', dest='from_', default='')
    ap.add_argument('--mine', action='store_true'); ap.add_argument('--calc', action='store_true')
    ap.add_argument('--lesson-style', action='store_true'); ap.add_argument('--exam', default='')
    ap.add_argument('--text', action='store_true'); ap.add_argument('--methods', default='')
    a = ap.parse_args()
    print(text_form(a) if a.text else html_form(a))

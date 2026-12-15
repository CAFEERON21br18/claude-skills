#!/usr/bin/env python3
"""study-pack kit — the personalization form: ALWAYS the same questions, in the same order, whatever was found.

    python3 questions.py --lang pt [--existing "Name|Name"] [--from pack/pack.json] [--mine] [--calc] [--lesson-style] [--exam 2026-11-06] [--methods a,b] [--page]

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
--page          prints the SAME form as a stand-alone page, for when the session has no inline-form (Visualizer) tool:
                publish it as an artifact and give the link; its Continue button shows the answer line to paste back.
There is no text version: the student always gets this exact form, never questions in a message.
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

PAGE_UI = {
 'pt': {'copy': 'Copiar as respostas', 'copied': 'Copiado. Cola no chat do Claude e envia.', 'paste': 'Cola esta linha no chat do Claude e envia:'},
 'fr': {'copy': 'Copier les réponses', 'copied': 'Copié. Colle-le dans le chat de Claude et envoie.', 'paste': 'Colle cette ligne dans le chat de Claude et envoie :'},
 'en': {'copy': 'Copy the answers', 'copied': 'Copied. Paste it in the Claude chat and send.', 'paste': 'Paste this line in the Claude chat and send:'},
}
ANSWER_KEYS = [('pack', 'Pack'), ('changes', 'Changes'), ('material', 'Material'), ('theme', 'Theme'), ('font', 'Font'), ('features', 'Features'),
               ('exercise_format', 'Exercise format'), ('source', 'Source'), ('per_topic', 'Per topic'), ('methods', 'Methods'), ('language', 'Language'),
               ('graph_calc', 'Graph calc'), ('tutor', 'Tutor'), ('plan', 'Plan'), ('deadline', 'Deadline'), ('hours', 'Hours')]

PAGE_CSS = """
:root{--bg:#F2F2F7;--card:#fff;--ink:#1C1C1E;--muted:#6C6C70;--fill:#EFEFF4;--tint:#0A66D8;--tint-ink:#fff;--line:rgba(60,60,67,.18);color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#000;--card:#1C1C1E;--ink:#F2F2F7;--muted:#AEAEB2;--fill:#2C2C2E;--tint:#409CFF;--tint-ink:#000;--line:rgba(235,235,245,.18);color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.4 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,system-ui,sans-serif;--text-muted:var(--muted)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.elicit{max-width:760px;margin:24px auto 96px;padding:0 16px;display:flex;flex-direction:column;gap:16px}
.elicit-header{display:flex;align-items:center;gap:10px;font-size:22px;line-height:28px;font-weight:700}
.elicit-header svg{width:24px;height:24px;color:var(--tint)}
.elicit-body{display:flex;flex-direction:column;gap:12px}
.elicit-group{background:var(--card);border-radius:24px;padding:20px;display:flex;flex-direction:column;gap:12px}
.elicit-question{font-size:17px;line-height:22px;font-weight:600}
.elicit-pills{display:flex;flex-wrap:wrap;gap:8px}
.elicit-pill{font:inherit;font-size:15px;color:var(--ink);background:var(--fill);border:2px solid transparent;border-radius:999px;padding:8px 14px;min-height:44px;cursor:pointer;text-align:left}
.elicit-pill[aria-pressed="true"]{border-color:var(--tint);background:color-mix(in srgb,var(--tint) 12%,var(--card))}
.elicit-pill[style*="border-radius:12px"]{border-radius:16px!important}
.elicit-other,.elicit-textarea,.elicit-date{font:inherit;font-size:16px;color:var(--ink);background:var(--fill);border:0;border-radius:12px;padding:12px 14px;width:100%}
.elicit-footer{position:sticky;bottom:0;display:flex;justify-content:flex-end;gap:8px;padding:12px 0;background:linear-gradient(transparent,var(--bg) 30%)}
.elicit-skip,.elicit-submit,.copybtn{font:inherit;font-size:17px;font-weight:600;border:0;border-radius:999px;padding:12px 22px;min-height:44px;cursor:pointer}
.elicit-skip{background:var(--fill);color:var(--ink)}
.elicit-submit,.copybtn{background:var(--tint);color:var(--tint-ink)}
.out{background:var(--card);border-radius:24px;padding:20px;display:flex;flex-direction:column;gap:12px}
.out textarea{font:14px/1.5 ui-monospace,Menlo,monospace;color:var(--ink);background:var(--fill);border:0;border-radius:12px;padding:12px;width:100%;min-height:120px}
.out .ok{color:var(--muted);font-size:15px;margin:0}
"""

PAGE_JS = r"""
const f=document.querySelector('.elicit');
f.addEventListener('click',e=>{const b=e.target.closest('.elicit-pill'); if(!b) return; const g=b.closest('.elicit-pills'); const multi=g.dataset.multi==='true';
  const on=b.getAttribute('aria-pressed')==='true';
  if(!multi) g.querySelectorAll('.elicit-pill').forEach(x=>x.removeAttribute('aria-pressed'));
  if(multi&&on) b.removeAttribute('aria-pressed'); else b.setAttribute('aria-pressed','true');
  const o=f.querySelector('.elicit-other[data-for="'+g.dataset.name+'"]'); if(o) o.hidden=!g.querySelector('[data-other][aria-pressed="true"]');});
f.querySelectorAll('.elicit-other').forEach(o=>{const g=f.querySelector('.elicit-pills[data-name="'+o.dataset.for+'"]'); o.hidden=!g.querySelector('[data-other][aria-pressed="true"]');});
const lbl=b=>b.innerText.replace(/\s+/g,' ').trim();
function line(skip){
  return KEYS.map(([k,name])=>{let v='';
    const g=f.querySelector('.elicit-pills[data-name="'+k+'"]');
    if(g){ v=[...g.querySelectorAll('[aria-pressed="true"]')].map(b=>b.hasAttribute('data-other')?((f.querySelector('.elicit-other[data-for="'+k+'"]')||{}).value||lbl(b)):lbl(b)).join(', '); }
    else { const x=f.querySelector('[data-name="'+k+'"]'); v=x?x.value.trim():''; }
    return name+': '+(v||'—');}).join(' · ')+(skip?' · (skipped: defaults)':'');
}
function show(skip){ const t=line(skip); let o=document.querySelector('.out');
  if(!o){ o=document.createElement('div'); o.className='out'; o.innerHTML='<p><b>'+UI.paste+'</b></p><textarea readonly></textarea><button type="button" class="copybtn">'+UI.copy+'</button><p class="ok" hidden>'+UI.copied+'</p>'; f.appendChild(o);
    o.querySelector('.copybtn').addEventListener('click',async()=>{const ta=o.querySelector('textarea'); try{await navigator.clipboard.writeText(ta.value);}catch(e){ta.select();document.execCommand('copy');} o.querySelector('.ok').hidden=false;}); }
  o.querySelector('textarea').value=t; o.scrollIntoView({behavior:'smooth'}); }
f.querySelector('.elicit-submit').addEventListener('click',()=>show(false));
f.querySelector('.elicit-skip').addEventListener('click',()=>show(true));
"""

def page_form(a):
    S = L[a.lang]
    return (f'<!DOCTYPE html><html lang="{a.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(S["title"])}</title><style>{PAGE_CSS}</style></head><body>{html_form(a)}'
            f'<script>const KEYS={json.dumps(ANSWER_KEYS)};const UI={json.dumps(PAGE_UI[a.lang], ensure_ascii=False)};{PAGE_JS}</script></body></html>')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--lang', default='pt', choices=['pt', 'fr', 'en'])
    ap.add_argument('--existing', default=''); ap.add_argument('--from', dest='from_', default='')
    ap.add_argument('--mine', action='store_true'); ap.add_argument('--calc', action='store_true')
    ap.add_argument('--lesson-style', action='store_true'); ap.add_argument('--exam', default='')
    ap.add_argument('--page', action='store_true'); ap.add_argument('--methods', default='')
    a = ap.parse_args()
    print(page_form(a) if a.page else html_form(a))

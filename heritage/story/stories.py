#!/usr/bin/env python3
"""Stories Instagram / TikTok (1080x1920) dans le style « pro » des vidéos.

    python3 story/stories.py <id>        -> story/<id>/slide_1.jpg ... + consignes.txt

Chaque story = 2 ou 3 images à poster à la suite. Les stickers interactifs
(sondage, quiz, curseur, question) ne peuvent pas être dessinés : on laisse un
espace vide (sans pointillés) à l'endroit où les coller, et consignes.txt dit quoi mettre.
Zones sûres : rien d'important au-dessus de y=250 ni sous y=1580 (barre d'Instagram).
"""
import json, os, subprocess, sys, html
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---- blocs de mise en page ---------------------------------------------------
# ("tag", texte)                 étiquette en petites capitales (couleur selon le type)
# ("h", texte)                   titre Inter 600
# ("big", texte)                 mot fort en serif italique doré
# ("txt", texte)                 paragraphe
# ("ab", (A, B))                 deux cartes A / B
# ("list", [(txt, "✓"|"✗"|"?")]) carte liste
# ("sticker", "Sondage", "A / B") espace vide où coller le sticker (sans pointillés, demande du propriétaire)
# ("chat", "Maman", [("in"|"out", texte), ...])  conversation de messages (situation)
# ("notif", "App", "titre", "texte")              notification de téléphone (situation)
# ("reply",)                     flèche vers la barre « Envoyer un message »
# ("space", px)

STORIES = {
 "s01_ab": dict(type="buzz", slides=[
   [("tag", "🔥 SONDAGE DU SOIR"), ("h", "Le soir, sur ton téléphone,"), ("big", "tu es plutôt…"),
    ("ab", (("A", "Je scrolle", "et je passe à la suivante"), ("B", "Je note", "pourquoi la vidéo marche"))),
    ("sticker", "Sondage", "A 📱  /  B 📝")],
   [("tag", "LA RÉPONSE"), ("h", "Si tu as répondu B :"), ("big", "tu as déjà le réflexe n°1."),
    ("list", [("Regarder comme un créateur", "✓"), ("Repérer l'accroche", "✓"), ("Le réflexe n°2", "?")]),
    ("txt", "Le n°2, presque personne ne le fait.")],
   [("tag", "LE RÉFLEXE N°2"), ("h", "Tu veux le connaître ?"), ("big", "Réponds GO."),
    ("txt", "Écris GO en réponse à cette story, je te l'envoie en DM."), ("reply",)],
 ], consignes=[
   "Image 1 : colle un sticker SONDAGE sur la zone en pointillés. Question : « Tu es plutôt ? » · Réponses : « A 📱 » / « B 📝 ».",
   "Image 2 : rien à ajouter (option : sticker « Curseur » 🔥 « Tu le fais déjà ? »).",
   "Image 3 : rien à ajouter. Les réponses « GO » arrivent dans tes DM.",
   "À envoyer en DM à ceux qui répondent GO : « Le réflexe n°2 : publier ta propre vidéo dès le lendemain, même imparfaite. C'est là qu'on passe de spectateur à créateur. Tu veux que je te dise par où commencer ? »",
 ]),

 "s02_maman": dict(type="buzz", slides=[
   [("tag", "😅 SITUATION"), ("h", "Quand tu expliques l'affiliation"), ("big", "à ta mère…"),
    ("chat", "Maman ❤️", [("in", "Tu fais quoi comme travail exactement ?"), ("out", "De l'affiliation"),
                          ("in", "C'est légal ça ?"), ("out", "Je recommande des produits que j'utilise"),
                          ("in", "Donc tu regardes TikTok toute la journée 🙄")])],
 ], consignes=[
   "Image unique (story « situation », juste pour faire réagir, pas d'appel à l'action) : colle un sticker CURSEUR 😂 en haut à droite, à côté de l'étiquette SITUATION, question « Trop vrai ? ».",
   "Si quelqu'un répond en DM : « Haha toi aussi ? Tu fais déjà de l'affiliation ou tu y penses ? » (ça ouvre la discussion, puis GO / par où commencer comme d'habitude).",
 ]),

 "s03_vraifaux": dict(type="valeur", slides=[
   [("tag", "🎯 VRAI OU FAUX ?"), ("h", "Pour faire de l'affiliation,"), ("big", "il faut beaucoup d'abonnés."),
    ("txt", "Réponds avant de passer à la suite 👇"), ("sticker", "Quiz", "Vrai / Faux")],
   [("tag", "LA RÉPONSE"), ("h", "Faux."), ("big", "Ce qui compte vraiment :"),
    ("list", [("Beaucoup d'abonnés", "✗"), ("Une niche claire", "✓"), ("Du contenu qui aide", "✓"), ("Le 3e ingrédient", "?")]),
    ("txt", "Le 3e, presque personne n'y pense.")],
   [("tag", "LE 3e INGRÉDIENT"), ("h", "Tu veux savoir lequel ?"), ("big", "Réponds GO."),
    ("txt", "Écris GO en réponse à cette story, je te l'envoie en DM."), ("reply",)],
 ], consignes=[
   "Image 1 : colle un sticker QUIZ sous le texte. Question : « Vrai ou faux ? » · Réponses : « Vrai » / « Faux » (bonne réponse : Faux).",
   "Image 2 : rien à ajouter.",
   "Image 3 : rien à ajouter. Les réponses « GO » arrivent dans tes DM.",
   "À envoyer en DM à ceux qui répondent GO : « Le 3e ingrédient : un seul appel à l'action, toujours le même, à la fin de chaque contenu. Les gens savent exactement quoi faire. Tu veux que je te dise par où commencer ? »",
 ]),

 "s04_curseur2027": dict(type="buzz", slides=[
   [("tag", "🔥 HONNÊTEMENT"), ("h", "Sur 10, ton envie de te lancer"), ("big", "en 2027\u00a0?"),
    ("txt", "Glisse le curseur, personne ne voit ta réponse à part moi 👀"), ("sticker", "Curseur", "🔥")],
   [("tag", "SI TU AS MIS PLUS DE 5"), ("h", "Ce qui bloque,"), ("big", "c'est rarement l'envie."),
    ("list", [("L'envie", "✓"), ("Un téléphone", "✓"), ("Savoir par où commencer", "?")]),
    ("txt", "Le 3e, c'est là que presque tout le monde reste coincé.")],
   [("tag", "TON POINT DE DÉPART"), ("h", "Tu veux le tien ?"), ("big", "Réponds GO."),
    ("txt", "Écris GO en réponse à cette story, je te dis par où commencer en DM."), ("reply",)],
 ], consignes=[
   "Image 1 : colle un sticker CURSEUR avec l'émoji 🔥 sous le texte, question « Ton envie de te lancer ? ». Tu vois les notes de chacun : écris en DM à ceux qui mettent un curseur haut (« J'ai vu ton 🔥, tu penses à quoi ? »).",
   "Image 2 : rien à ajouter.",
   "Image 3 : rien à ajouter. Les réponses « GO » arrivent dans tes DM.",
   "À envoyer en DM à ceux qui répondent GO : « Top ! Pour savoir par où commencer, dis-moi juste : tu as déjà une idée de sujet (sport, cuisine, tech…) ou tu pars de zéro ? » (puis tu enchaînes comme d'habitude).",
 ]),

 "s05_vues": dict(type="buzz", slides=[
   [("tag", "😅 SITUATION"), ("h", "Toi, 5 minutes après avoir posté"), ("big", "ta vidéo\u00a0:"),
    ("notif", "Ta vidéo", "Ta vidéo est en ligne 🎉", "Elle est maintenant visible par tout le monde."),
    ("notif", "Ta vidéo", "12 vues", "Rafraîchi il y a 1 min"),
    ("notif", "Ta vidéo", "12 vues", "Rafraîchi il y a 10 s"),
    ("notif", "Ta vidéo", "13 vues 🤯", "C'était sûrement ta mère.")],
 ], consignes=[
   "Image unique (story « situation », juste pour faire réagir, pas d'appel à l'action) : colle un sticker CURSEUR 😭 en haut à droite, à côté de l'étiquette SITUATION, question « Toi aussi ? ».",
   "Si quelqu'un répond en DM : « Haha on est tous passés par là 😅 Tu postes sur quoi en ce moment ? » (puis par où commencer / GO comme d'habitude).",
 ]),

 "s06_questions": dict(type="valeur", slides=[
   [("tag", "💬 À TOI"), ("h", "Pose-moi ta question"), ("big", "sur l'affiliation."),
    ("txt", "Même celle que tu n'oses pas poser. Je réponds à tout en story 👇"), ("sticker", "Questions", "")],
   [("tag", "QUAND ON DÉBUTE"), ("h", "Les 3 questions"), ("big", "qu'on se pose tous\u00a0:"),
    ("list", [("Il faut beaucoup d'abonnés ?", "✗"), ("Il faut montrer son visage ?", "✗"), ("Par où je commence ?", "?")]),
    ("txt", "Les deux premières : non. La 3e dépend de toi.")],
   [("tag", "LA 3e QUESTION"), ("h", "Tu veux ta réponse ?"), ("big", "Réponds GO."),
    ("txt", "Écris GO en réponse à cette story, je te dis par où commencer en DM."), ("reply",)],
 ], consignes=[
   "Image 1 : colle un sticker QUESTIONS sous le texte, avec « Ta question sur l'affiliation ? ». Les questions reçues = idées de prochaines stories et vidéos (envoie-les-moi !).",
   "Image 2 : rien à ajouter.",
   "Image 3 : rien à ajouter. Les réponses « GO » arrivent dans tes DM.",
   "À envoyer en DM à ceux qui répondent GO : « Avec plaisir ! Pour te dire par où commencer, dis-moi : tu as déjà une idée de sujet (sport, cuisine, tech…) ou tu pars de zéro ? »",
 ]),

 "s07_lequel": dict(type="buzz", slides=[
   [("tag", "🔥 SOIS HONNÊTE"), ("h", "Quand il s'agit de te lancer,"), ("big", "tu es lequel ?"),
    ("list", [("📱 Le scrolleur", "A"), ("📅 Le « je commence lundi »", "B"), ("🎬 Celui qui poste", "C")]),
    ("sticker", "Sondage", "A / B / C")],
   [("tag", "SI TU AS RÉPONDU B"), ("h", "Mauvaise nouvelle :"), ("big", "lundi n'arrive jamais."),
    ("list", [("Attendre d'être prêt", "✗"), ("Attendre le bon moment", "✗"), ("La seule chose à faire", "?")]),
    ("txt", "Et c'est beaucoup plus simple que tu crois.")],
   [("tag", "LA SEULE CHOSE À FAIRE"), ("h", "Tu veux savoir laquelle ?"), ("big", "Réponds GO."),
    ("txt", "Écris GO en réponse à cette story, je te l'envoie en DM."), ("reply",)],
 ], consignes=[
   "Image 1 : colle un sticker SONDAGE sous la liste, question « Tu es lequel ? » · Réponses : « A 📱 » / « B 📅 » / « C 🎬 ».",
   "Image 2 : rien à ajouter.",
   "Image 3 : rien à ajouter. Les réponses « GO » arrivent dans tes DM.",
   "À envoyer en DM à ceux qui répondent GO : « La seule chose à faire : choisir ton sujet aujourd'hui, pas lundi. Juste ça. Tu as déjà une idée (sport, cuisine, tech…) ou tu veux que je t'aide à choisir ? »",
 ]),
}

TAGC = {"buzz": "#d2553f", "valeur": "#c9a24a", "promo": "#14120f"}

CSS = '''
@font-face { font-family:"Serif"; font-style:italic; src:url(../../fonts/InstrumentSerif-Italic.woff2); }
* { box-sizing:border-box; margin:0; padding:0; }
body { width:1080px; height:1920px; overflow:hidden; font-family:"Inter",sans-serif; color:#14120f; }
body.l { background:radial-gradient(120% 70% at 50% 40%, #faf6ee 0%, #f4efe4 60%, #e9e0cd 100%); }
body.d { background:radial-gradient(120% 70% at 50% 40%, #1a1814 0%, #0e0d0b 65%, #070605 100%); color:#f4efe4; }
.z { position:absolute; left:110px; right:110px; top:300px; bottom:340px; display:flex; flex-direction:column; justify-content:center; gap:34px; }
.tag { align-self:flex-start; font-size:28px; font-weight:700; letter-spacing:.2em; color:#fff; padding:14px 26px; border-radius:40px; }
.h { font-size:70px; font-weight:600; letter-spacing:-0.035em; line-height:1.08; }
.big { font-family:"Serif"; font-style:italic; font-size:128px; line-height:.95; color:#c9a24a; letter-spacing:-0.01em; margin-top:-14px; }
.txt { font-size:42px; line-height:1.3; font-weight:500; color:#6f695d; }
.d .txt { color:#b9b2a4; }
.ab { display:flex; gap:30px; align-items:stretch; }
.ab > div { flex:1; border-radius:44px; padding:36px 34px; }
.ab .a { background:#fff; box-shadow:0 40px 80px -40px rgba(80,60,25,.35); }
.ab .b { background:#191815; color:#f4efe4; border:2px solid rgba(201,162,74,.55); }
.ab .L { font-size:150px; font-weight:700; line-height:1; letter-spacing:-0.05em; }
.ab .b .L { font-family:"Serif"; font-style:italic; font-weight:400; color:#c9a24a; font-size:170px; }
.ab b { display:block; font-size:44px; margin-top:16px; letter-spacing:-0.02em; } .ab i { display:block; font-style:normal; font-size:30px; margin-top:8px; color:#8b8578; line-height:1.25; }
.card { border-radius:44px; padding:20px 44px; background:#fff; box-shadow:0 40px 80px -40px rgba(80,60,25,.35); }
.d .card { background:#191815; border:1px solid rgba(255,255,255,.07); box-shadow:0 40px 90px -30px rgba(0,0,0,.8); }
.row { display:flex; justify-content:space-between; align-items:center; height:104px; font-size:40px; font-weight:600; letter-spacing:-0.02em; }
.row + .row { border-top:1px solid rgba(20,18,15,.08); } .d .row + .row { border-top-color:rgba(255,255,255,.08); }
.pill { font-size:34px; font-weight:700; width:76px; height:64px; border-radius:22px; display:flex; align-items:center; justify-content:center; }
.lt { background:#191815; color:#e6c878; border:2px solid #c9a24a; } .d .lt { background:transparent; }
.ok { background:linear-gradient(150deg,#f1d68e,#c9a24a); color:#16110a; } .no { background:#d2553f; color:#fff; } .q { border:3px solid #d2553f; color:#d2553f; }
.stk { height:250px; border:4px dashed rgba(201,162,74,.75); border-radius:40px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; color:#a88a46; }
.stk b { font-size:30px; letter-spacing:.2em; } .stk span { font-size:36px; font-weight:600; color:#8b8578; }
.chat { border-radius:44px; padding:34px 34px 40px; background:#fff; box-shadow:0 40px 80px -40px rgba(80,60,25,.35); display:flex; flex-direction:column; gap:18px; }
.d .chat { background:#191815; border:1px solid rgba(255,255,255,.07); }
.ch { display:flex; gap:20px; align-items:center; padding-bottom:22px; border-bottom:1px solid rgba(20,18,15,.08); margin-bottom:6px; }
.d .ch { border-bottom-color:rgba(255,255,255,.08); }
.ch b { font-size:36px; } .ch small { display:block; font-size:24px; color:#8b8578; }
.av { width:72px; height:72px; border-radius:50%; background:linear-gradient(150deg,#f1d68e,#8f6c25); }
.bb { max-width:78%; font-size:38px; line-height:1.25; font-weight:500; padding:20px 30px; border-radius:34px; }
.bb.in { align-self:flex-start; background:#efe9dd; color:#14120f; border-bottom-left-radius:10px; }
.d .bb.in { background:#2a2722; color:#e9e3d6; }
.bb.out { align-self:flex-end; background:linear-gradient(150deg,#f1d68e,#c9a24a); color:#16110a; border-bottom-right-radius:10px; }
.nt { display:flex; gap:24px; align-items:flex-start; padding:30px 34px; border-radius:40px; background:rgba(255,255,255,.85); box-shadow:0 30px 60px -30px rgba(0,0,0,.4); font-size:34px; line-height:1.3; }
.d .nt { background:rgba(40,38,34,.92); color:#f4efe4; }
.ni { width:76px; height:76px; border-radius:20px; background:linear-gradient(150deg,#f1d68e,#c9a24a); flex:none; }
.nh { display:flex; justify-content:space-between; font-size:24px; color:#8b8578; letter-spacing:.1em; margin-bottom:6px; }
.reply { position:absolute; left:110px; right:110px; bottom:250px; text-align:center; font-size:34px; font-weight:600; color:#c9a24a; letter-spacing:.06em; }
.reply div { font-size:90px; line-height:1; margin-top:6px; }
'''

def block(b, kind):
    t = b[0]
    e = lambda s: html.escape(s)
    if t == "tag":  return f'<div class="tag" style="background:{TAGC[kind]}">{e(b[1])}</div>'
    if t == "h":    return f'<div class="h">{e(b[1])}</div>'
    if t == "big":  return f'<div class="big">{e(b[1])}</div>'
    if t == "txt":  return f'<div class="txt">{e(b[1])}</div>'
    if t == "space": return f'<div style="height:{b[1]}px"></div>'
    if t == "ab":
        return '<div class="ab">' + "".join(f'<div class="{c}"><div class="L">{e(L)}</div><b>{e(x)}</b><i>{e(y)}</i></div>'
                                           for c, (L, x, y) in zip("ab", b[1])) + '</div>'
    if t == "list":
        cls = {"✓": "ok", "✗": "no", "?": "q"}
        return '<div class="card">' + "".join(f'<div class="row"><span>{e(x)}</span><span class="pill {cls.get(m, 'lt')}">{m}</span></div>' for x, m in b[1]) + '</div>'
    if t == "sticker": return '<div style="height:250px"></div>'  # place libre pour le vrai sticker (pas de pointillés)
    if t == "chat":
        bub = "".join(f'<div class="bb {w}">{e(x)}</div>' for w, x in b[2])
        return f'<div class="chat"><div class="ch"><span class="av"></span><div><b>{e(b[1])}</b><small>en ligne</small></div></div>{bub}</div>'
    if t == "notif":
        return f'<div class="nt"><div class="ni"></div><div style="flex:1"><div class="nh"><b>{e(b[1].upper())}</b><span>maintenant</span></div><b>{e(b[2])}</b><div>{e(b[3])}</div></div></div>'
    if t == "reply":   return '<div class="reply">RÉPONDS ICI<div>↓</div></div>'
    raise ValueError(t)

SHOT = r'''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [h,o] of JSON.parse(process.argv[2])){await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o,type:'jpeg',quality:92});}
await b.close();})();'''

def build(sid):
    s = STORIES[sid]; d = HERE / sid; d.mkdir(exist_ok=True); jobs = []
    for i, slide in enumerate(s["slides"], 1):
        theme = "l" if i % 2 else "d"
        reply = "".join(block(b, s["type"]) for b in slide if b[0] == "reply")
        body = "".join(block(b, s["type"]) for b in slide if b[0] != "reply")
        h = d / f"_slide_{i}.html"
        h.write_text(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}</style></head>'
                     f'<body class="{theme}"><div class="z">{body}</div>{reply}</body></html>')
        jobs.append((str(h), str(d / f"slide_{i}.jpg")))
    js = d / "_shot.js"; js.write_text(SHOT)
    subprocess.run(["node", str(js), json.dumps(jobs)], check=True, cwd=HERE.parent)
    for h, _ in jobs: os.remove(h)
    os.remove(js)
    (d / "consignes.txt").write_text("\n".join(s["consignes"]) + "\n")
    return [o for _, o in jobs]

if __name__ == "__main__":
    for sid in sys.argv[1:] or list(STORIES):
        for o in build(sid): print(o)

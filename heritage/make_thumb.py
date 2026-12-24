#!/usr/bin/env python3
"""Miniatures TikTok/Instagram (1080x1920, branding carnet).
Tout l'important tient dans la zone centrale 3:4 (y 240..1680) = ce qu'on voit sur la grille du profil.
Usage : python3 make_thumb.py            -> génère toutes les miniatures de THUMBS
        python3 make_thumb.py v47_sousestime  -> une seule
        python3 make_thumb.py --grille v42_vallee v43_test ...  -> aperçu profil
"""
import json, subprocess, sys, os
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / "miniatures"
TAGS = {  # couleur par type : le profil se lit comme un sommaire
    "buzz":   ("🔥 À SAVOIR", "linear-gradient(180deg,#e06a52,#c04a35)"),
    "valeur": ("📌 À ENREGISTRER", "linear-gradient(180deg,#e2b54a,#b88a26)"),
    "promo":  ("⭐ LA FORMATION", "linear-gradient(180deg,#2b2822,#14120f)"),
}

def fig(x, y, s=1.0, mood="choc", w=12):
    """Bonhomme bâton. mood: choc (bras en l'air), doute (main à la tête), joie, triste."""
    r = 34*s; hy = y; by = y + r; hip = by + 120*s; sh = by + 30*s
    arms = {"choc": f"M{x} {sh} L{x-60*s} {sh-70*s} M{x} {sh} L{x+60*s} {sh-70*s}",
            "doute": f"M{x} {sh} L{x-55*s} {sh+55*s} M{x} {sh} L{x+50*s} {sh-30*s} L{x+30*s} {hy-10*s}",
            "joie": f"M{x} {sh} L{x-65*s} {sh-55*s} M{x} {sh} L{x+65*s} {sh-55*s}",
            "triste": f"M{x} {sh} L{x-40*s} {sh+70*s} M{x} {sh} L{x+40*s} {sh+70*s}"}[mood]
    face = {"choc": f'<ellipse cx="{x}" cy="{hy+10*s}" rx="{9*s}" ry="{13*s}" fill="#f6f1e6"/>',
            "doute": f'<path d="M{x-12*s} {hy+12*s} L{x+12*s} {hy+8*s}" stroke="#f6f1e6" stroke-width="{5*s}"/>',
            "joie": f'<path d="M{x-14*s} {hy+6*s} Q{x} {hy+22*s} {x+14*s} {hy+6*s}" stroke="#f6f1e6" stroke-width="{5*s}" fill="none"/>',
            "triste": f'<path d="M{x-14*s} {hy+16*s} Q{x} {hy+2*s} {x+14*s} {hy+16*s}" stroke="#f6f1e6" stroke-width="{5*s}" fill="none"/>'}[mood]
    return (f'<g stroke="#1b1915" stroke-width="{w*s}" stroke-linecap="round" fill="none">'
            f'<circle cx="{x}" cy="{hy}" r="{r}" fill="#1b1915" stroke="none"/>{face}'
            f'<path d="M{x} {by} V{hip} M{x} {hip} L{x-38*s} {hip+110*s} M{x} {hip} L{x+38*s} {hip+110*s} {arms}"/></g>')

VISUALS = {
 "qmark": lambda: f'''<svg class="vis" viewBox="0 0 1080 560">{fig(330,120,1.6,"doute")}
   <text x="720" y="360" font-family="Marker" font-size="260" fill="#d2553f" text-anchor="middle" transform="rotate(-6 720 300)">???</text></svg>''',
 "faux": lambda: '<div class="vis row">' + "".join(
   f'<div class="pn" style="background:{c}; transform:rotate({t}deg)"><b>MYTHE n°{i+1}</b><span class="st">FAUX</span></div>'
   for i,(c,t) in enumerate([("linear-gradient(170deg,#f8dc8c,#efc964)",-4),("linear-gradient(170deg,#f7c7b8,#efab98)",3),("linear-gradient(170deg,#cfe3f2,#b2d0e8)",-2)])) + '</div>',
 "check": lambda: '<div class="vis wid">' + "".join(
   f'<div class="ck"><i class="{ "on" if on else "" }">{"✓" if on else ""}</i><span class="cvl">{t}</span></div>'
   for t,on in [("Avis clients",1),("Page de vente",1),("Garantie",1),("???",0)]) + '</div>',
 "curve": lambda: f'''<svg class="vis" viewBox="0 0 1080 560"><path d="M120 120 C 300 120, 330 470, 520 470 S 760 140, 960 70" stroke="#1b1915" stroke-width="16" fill="none" stroke-linecap="round"/>
   <path d="M930 52 L978 62 L948 100" stroke="#1b1915" stroke-width="16" fill="none" stroke-linecap="round"/>
   {fig(520,245,0.9,"triste",13)}<text x="520" y="555" font-family="Caveat" font-weight="700" font-size="66" fill="#d2553f" text-anchor="middle">tu es ici ?</text></svg>''',
 "quiz": lambda: '<div class="vis wid">' + "".join(
   f'<div class="ck"><span class="cvl">Question {i}</span><b class="yn">OUI</b><b class="yn no">NON</b></div>' for i in (1,2,3)) +
   '<div class="score">Ton score : <span>?/5</span></div></div>',
 "promo": lambda: f'''<div class="vis"><div class="sticky"><div class="tape"></div><div class="mk" style="font-size:118px">HÉRITAGE</div>
   <div class="cv" style="font-size:70px; color:#d2553f">pour bien démarrer</div></div></div>''',
}

THUMBS = {
 "v42_vallee":       dict(tpl="A", type="buzz",   l1="Pourquoi tu vas", big="ABANDONNER", acc="(et comment tenir)", vis="curve"),
 "v43_test":         dict(tpl="D", type="buzz",   l1="Es-tu fait pour", big="l'affiliation ?", acc="fais le test", vis="quiz", giant="?/5"),
 "v44_promo_carnet": dict(tpl="E", type="promo",  l1="Tu ne sais pas", big="PAR OÙ", acc="commencer ?", vis="promo"),
 "v45_mythes":       dict(tpl="B", type="buzz",   l1="3 mythes", big="QUE TU", acc="crois encore…", vis="faux"),
 "v46_carte":        dict(tpl="F", type="valeur", l1="Vérifie ça", big="AVANT", acc="de promouvoir", vis="check"),
 "v50_pro2":         dict(tpl="G", type="valeur", tagtxt="TON PLAN AFFILIÉ", l1="3 étapes pour ton", big="premier lien.",
                          cardlab="ÉTAPES", count="2/3", badges=[("NICHE", "✓"), ("PRODUIT", "✓"), ("ÉTAPE 3", "?")],
                          acc="Celle que tout le monde rate"),
 "v58_reveil":       dict(tpl="G", type="buzz", tagtxt="⏰ 06:45", l1="Métro, boulot, dodo…", big="40 ans ?",
                         cardlab="TON ÉNERGIE", count="2 %", badges=[("MÉTRO", "✓"), ("BOULOT", "✓"), ("TOI", "?")],
                         acc="Le soir où tout change"),
 "v57_minuit":       dict(tpl="G", type="buzz", tagtxt="🌙 23:47", l1="Tu scrolles", big="encore ?",
                         cardlab="TON « UN JOUR »", count="365 j", badges=[("CE SOIR", "✓"), ("1 AN APRÈS", "✓"), ("LA FIN", "?")],
                         acc="Cette fois, change la fin"),
 "v56_bio":          dict(tpl="G", type="valeur", tagtxt="📌 À ENREGISTRER", l1="N'écris plus", big="« lien en bio »",
                         cardlab="TON LIEN", count="2/3", badges=[("PROMESSE", "✓"), ("1 SEUL LIEN", "✓"), ("LA PHRASE", "?")],
                         acc="Écris plutôt ça"),
 "v55_ecran":        dict(tpl="G", type="buzz", tagtxt="🔥 À SAVOIR", l1="Ton temps d'écran", big="+ de 3 h ?",
                         cardlab="TON ANNÉE", count="1095 h", badges=[("REGARDÉ", "✓"), ("SCROLLÉ", "✓"), ("POSTÉ", "?")],
                         acc="Regarde avant de scroller"),
 "v54_gratuit":      dict(tpl="G", type="buzz", tagtxt="🔥 À SAVOIR", l1="Tu le fais déjà", big="gratuitement.",
                          cardlab="GRÂCE À TOI", count="+1", badges=[("CONSEIL", "✓"), ("VENTE", "✓"), ("POUR TOI", "?")],
                          acc="Et toi, tu reçois quoi ?"),
 "v53_fuir":         dict(tpl="G", type="valeur", tagtxt="📌 À ENREGISTRER", l1="Ils partent en", big="2 secondes ?",
                          cardlab="TA VIDÉO", count="2/3", badges=[("ACCROCHE", "✓"), ("TEXTE", "✓"), ("ERREUR 3", "?")],
                          acc="La 3e est la pire"),
 "v52_lequel":       dict(tpl="G", type="buzz", tagtxt="LE MÊME SOIR", l1="Toi, tu es plutôt", big="A ou B ?",
                          cardlab="NOTES DE B", count="2/3", badges=[("ACCROCHE", "✓"), ("PRODUIT", "✓"), ("LIEN", "?")],
                          acc="Une question change tout"),
 "v51_pro3":         dict(tpl="G", type="valeur", tagtxt="TON PLAN AFFILIÉ", l1="3 étapes pour ton", big="premier lien.",
                          cardlab="ÉTAPES", count="2/3", badges=[("NICHE", "✓"), ("PRODUIT", "✓"), ("ÉTAPE 3", "?")],
                          acc="Celle que tout le monde rate"),
 "v48_bio":          dict(tpl="C", type="valeur", l1="Ta bio en", big="3 LIGNES", acc="qui font rester",
                          rows=[("Pour qui tu parles", "✓"), ("Ce qu'on trouve", "✓"), ("Citations, 5 liens…", "✗")]),
 "v47_sousestime":   dict(tpl="C", type="buzz",   l1="Le business", big="SOUS-ESTIMÉ", acc="que personne ne voit", vis="qmark",
                          rows=[("Stock", "Aucun"), ("Produit à créer", "Aucun"), ("Son nom", "???")]),
}

CSS = '''
@font-face { font-family:"Marker"; src:url(../fonts/PermanentMarker.ttf); }
@font-face { font-family:"Caveat"; font-weight:700; src:url(../fonts/Caveat-Bold.ttf); }
@font-face { font-family:"Serif"; font-style:italic; src:url(../fonts/InstrumentSerif-Italic.woff2); }
body.pro { background: radial-gradient(120% 70% at 50% 40%, #faf6ee 0%, #f4efe4 60%, #e9e0cd 100%); font-family:"Inter",sans-serif; }
.pro .ptag { margin-top:60px; font-size:34px; font-weight:600; letter-spacing:.2em; color:#c9a24a; }
.pro .pl1 { margin-top:26px; font-size:96px; font-weight:600; letter-spacing:-0.04em; color:#14120f; white-space:nowrap; }
.pro .pbig { font-family:"Serif"; font-style:italic; font-size:200px; line-height:1; color:#c9a24a; white-space:nowrap; margin-top:-6px; }
.pro .pcard { margin-top:60px; width:800px; background:#fff; border-radius:48px; padding:44px 50px; box-shadow:0 50px 90px -40px rgba(80,60,25,.4); }
.pro .plab { font-size:24px; font-weight:600; letter-spacing:.22em; color:#8b8578; }
.pro .pbad { width:200px; height:170px; border-radius:36px; background:linear-gradient(150deg,#f1d68e,#c9a24a 55%,#8f6c25); display:flex; flex-direction:column; align-items:center; justify-content:center; color:#1a1407; box-shadow:0 18px 30px -12px rgba(140,105,35,.6); }
.pro .pbad b { font-size:70px; line-height:1; } .pro .pbad i { font-style:normal; font-size:22px; font-weight:700; letter-spacing:.14em; margin-top:8px; }
.pro .pbad.q { background:#fff; border:4px solid #d2553f; color:#d2553f; box-shadow:none; }
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1080px; height:1920px; overflow:hidden; position:relative; color:#1b1915;
  background: radial-gradient(circle, rgba(27,25,21,.13) 2px, transparent 2.5px) 0 0/48px 48px,
              radial-gradient(90% 60% at 50% 45%, transparent 55%, rgba(150,120,60,.16)), #f6f1e6; }
.margin { position:absolute; left:96px; top:0; bottom:0; width:3px; background:rgba(210,85,63,.35); }
.mk { font-family:"Marker"; line-height:1.05; }
.cv { font-family:"Caveat"; font-weight:700; line-height:1; }
.zone { position:absolute; left:0; right:0; top:250px; height:1420px; display:flex; flex-direction:column; align-items:center; }
.tag { margin-top:40px; font-family:"Marker"; font-size:46px; color:#fff; padding:14px 44px; border-radius:60px; transform:rotate(-2deg);
  box-shadow:0 12px 20px -8px rgba(80,60,20,.5), inset 0 2px 0 rgba(255,255,255,.35); }
.l1 { margin-top:46px; font-size:110px; color:#a88c55; }
.big { margin-top:6px; font-size:196px; white-space:nowrap; position:relative; }
.acc { margin-top:4px; font-size:124px; color:#d2553f; position:relative; white-space:nowrap; }
.acc::before { content:""; position:absolute; left:-14px; right:-14px; top:52%; height:38%; background:#d9a93a; opacity:.55; border-radius:10px 26px 12px 30px; z-index:-1; }
.vis { margin:auto 0; width:1000px; }
svg.vis { height:520px; }
.row { display:flex; justify-content:center; gap:26px; height:420px; align-items:center; }
.pn { width:290px; height:260px; padding:24px; position:relative; box-shadow:0 22px 30px -18px rgba(80,60,20,.45); }
.pn b { font-family:"Marker"; font-size:34px; color:rgba(27,25,21,.55); font-weight:400; }
.st { position:absolute; left:40px; top:110px; font-family:"Marker"; font-size:74px; color:#d2553f; border:8px solid #d2553f; border-radius:18px; padding:0 18px; transform:rotate(-12deg); mix-blend-mode:multiply; }
.wid { width:820px; background:#fffdf8; border-radius:48px; padding:34px 56px; box-shadow:0 30px 50px -26px rgba(110,80,25,.45), 0 2px 8px rgba(110,80,25,.08); border:2px solid rgba(217,169,58,.2); }
.ck { display:flex; align-items:center; gap:30px; padding:14px 0; border-bottom:2px solid rgba(27,25,21,.07); }
.ck:last-child { border:none; }
.ck i { width:70px; height:70px; border:6px solid #1b1915; border-radius:14px; font-style:normal; font-family:"Marker"; font-size:58px; color:#b88a26; display:flex; align-items:center; justify-content:center; }
.cvl { font-family:"Caveat"; font-weight:700; font-size:72px; flex:1; }
.yn { font-family:"Marker"; font-weight:400; font-size:34px; color:#fff; background:linear-gradient(180deg,#e2b54a,#b88a26); padding:6px 22px; border-radius:40px; }
.yn.no { background:#d8d2c4; color:#6d675b; }
.score { font-family:"Caveat"; font-weight:700; font-size:70px; text-align:center; padding-top:16px; }
.score span { font-family:"Marker"; color:#d2553f; font-size:84px; }
.sticky { margin:0 auto; width:720px; height:380px; transform:rotate(-3deg); background:linear-gradient(170deg,#f8dc8c,#efc964);
  box-shadow:0 30px 40px -20px rgba(80,60,20,.45); display:flex; flex-direction:column; align-items:center; justify-content:center; gap:16px; position:relative; }
.tape { position:absolute; left:275px; top:-26px; width:170px; height:52px; background:rgba(233,204,127,.6); transform:rotate(3deg); }
.gpn { margin-top:70px; width:900px; height:1000px; transform:rotate(-2deg); background:linear-gradient(170deg,#f8dc8c,#efc964); position:relative;
  box-shadow:0 40px 50px -26px rgba(80,60,20,.5); display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; }
.gst { position:absolute; right:40px; bottom:60px; font-family:"Marker"; font-size:120px; color:#d2553f; border:12px solid #d2553f; border-radius:26px; padding:0 30px; transform:rotate(-12deg); mix-blend-mode:multiply; }
.gcard { position:absolute; left:70px; top:280px; width:940px; height:1360px; border-radius:76px; padding:110px 70px 80px; display:flex; flex-direction:column; align-items:center;
  background:linear-gradient(160deg, rgba(255,254,250,.97), rgba(250,245,233,.93)); border:3px solid #fff; box-shadow:0 50px 80px -40px rgba(110,80,25,.45), 0 6px 18px rgba(110,80,25,.1); }
.crow { display:flex; align-items:center; padding:16px 0; border-bottom:2px solid rgba(27,25,21,.07); }
.crow:last-child { border:none; }
.pl { font-family:"Marker"; font-weight:400; font-size:40px; color:#fff; padding:8px 30px; border-radius:40px; background:linear-gradient(180deg,#e2b54a,#b88a26); box-shadow:0 8px 14px -6px rgba(155,116,32,.6); }
.pl.r { background:linear-gradient(180deg,#e06a52,#c04a35); }
.giant { font-size:520px; line-height:1; color:#d2553f; position:relative; margin-top:40px; }
.giant::before { content:""; position:absolute; left:-30px; right:-30px; top:50%; height:34%; background:#d9a93a; opacity:.5; border-radius:20px 50px 24px 60px; z-index:-1; }
.band { margin-top:30px; width:1180px; transform:rotate(-3deg); background:linear-gradient(180deg,#1f1c17,#0f0d0a); padding:50px 0 60px; display:flex; flex-direction:column; align-items:center;
  box-shadow:0 30px 50px -20px rgba(0,0,0,.45); border-top:6px solid #d9a93a; border-bottom:6px solid #d9a93a; }
.rings { position:absolute; left:150px; right:60px; top:250px; display:flex; justify-content:space-between; }
.rings i { width:34px; height:80px; border:9px solid #6d675b; border-radius:20px; background:#e9e2d2; }
[data-max] { white-space:nowrap; }
.circ { position:absolute; left:-50px; top:-10px; width:calc(100% + 100px); height:110%; }
'''

FIT = '''<script>document.fonts.ready.then(()=>{for(const e of document.querySelectorAll('.big,.acc,.l1,[data-max]')){let s=parseFloat(getComputedStyle(e).fontSize);
 while(e.getBoundingClientRect().width>(+e.dataset.max||930)&&s>40){s-=4;e.style.fontSize=s+'px';}} document.body.dataset.ready=1;});</script>'''

def tpl_A(spec, tag, bg):  # A · Carnet titre
    return f'''<div class="margin"></div><div class="zone">
<div class="tag" style="background:{bg}">{tag}</div>
<div class="l1 mk">{spec["l1"]}</div><div class="big mk">{spec["big"]}</div><div class="acc cv">{spec["acc"]}</div>
{VISUALS[spec["vis"]]()}</div>'''

def tpl_B(spec, tag, bg):  # B · Post-it géant
    return f'''<div class="margin"></div><div class="zone">
<div class="tag" style="background:{bg}">{tag}</div>
<div class="gpn"><div class="tape" style="left:350px"></div>
 <div class="mk" data-max="760" style="font-size:118px; color:rgba(27,25,21,.55)">{spec["l1"]}</div>
 <div class="mk" data-max="780" style="font-size:190px">{spec["big"]}</div>
 <div class="cv" data-max="760" style="font-size:120px; color:#d2553f">{spec["acc"]}</div>
 <div class="gst">FAUX</div></div></div>'''

def tpl_C(spec, tag, bg):  # C · Carte (comme ton modèle)
    rows = "".join(f'<div class="crow"><span class="cvl">{a}</span><b class="pl{" r" if b in ("???", "✗") else ""}">{b}</b></div>' for a, b in spec.get("rows", []))
    return f'''<div class="gcard">
 <div class="mk" data-max="780" style="font-size:112px; color:#b39a68">{spec["l1"]}</div>
 <div class="mk" data-max="830" style="font-size:150px">{spec["big"]}<span style="color:#d9a93a">.</span></div>
 <div class="cv" data-max="780" style="font-size:104px; color:#d2553f">{spec["acc"]}</div>
 <div class="wid" style="width:780px; margin:auto 0; text-align:left">{rows}</div></div>'''

def tpl_D(spec, tag, bg):  # D · Affiche gros chiffre
    return f'''<div class="margin"></div><div class="zone">
<div class="tag" style="background:{bg}">{tag}</div>
<div class="mk" data-max="930" style="font-size:112px; margin-top:60px; text-align:center">{spec["l1"]}<br>{spec["big"]}</div>
<div class="giant mk">{spec["giant"]}</div>
<div class="cv" style="font-size:130px; color:#d2553f; margin-top:-10px">{spec["acc"]}</div></div>'''

def tpl_E(spec, tag, bg):  # E · Bandeau noir & doré
    return f'''<div class="margin"></div><div class="zone">
<div class="tag" style="background:{bg}">{tag}</div>
<div class="cv" style="font-size:116px; margin-top:60px; color:#d2553f">{spec["l1"]}</div>
<div class="band"><div class="mk" data-max="900" style="font-size:190px; color:#e9c46a">{spec["big"]}</div>
 <div class="cv" data-max="880" style="font-size:118px; color:#f6f1e6">{spec["acc"]}</div></div>
{VISUALS[spec["vis"]]()}</div>'''

def tpl_F(spec, tag, bg):  # F · Page annotée à la main
    return f'''<div class="rings">{"".join("<i></i>" for _ in range(9))}</div><div class="margin"></div><div class="zone" style="align-items:flex-start; padding-left:150px">
<div class="cv" style="font-size:118px; margin-top:110px; color:#a88c55">{spec["l1"]}</div>
<div style="position:relative; margin-top:10px"><div class="cv" data-max="820" style="font-size:250px">{spec["big"]}</div>
 <svg class="circ" viewBox="0 0 600 260" preserveAspectRatio="none"><path d="M40 140 C 30 40, 560 20, 575 120 C 590 230, 80 250, 30 150 C 10 100, 90 50, 160 45" stroke="#d2553f" stroke-width="10" fill="none" stroke-linecap="round"/></svg></div>
<div class="cv" data-max="820" style="font-size:120px; color:#d2553f">{spec["acc"]}</div>
<svg width="300" height="190" style="margin:20px 0 0 420px"><path d="M20 20 C 60 140, 180 150, 270 120" stroke="#1b1915" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M240 95 L275 118 L238 148" stroke="#1b1915" stroke-width="9" fill="none" stroke-linecap="round"/></svg>
<div style="margin-left:-60px; transform:scale(.85); transform-origin:top left">{VISUALS[spec["vis"]]()}</div></div>'''

def tpl_G(spec, tag, bg):  # G · Pro (interfaces, ivoire / doré, serif italique)
    bad = "".join(f'<div class="pbad{" q" if b=="?" else ""}"><b>{"✓" if b!="?" else "?"}</b><i>{lab}</i></div>' for lab, b in spec["badges"])
    return f'''<div class="zone">
<div class="ptag">{spec["tagtxt"]}</div>
<div class="pl1" data-max="900">{spec["l1"]}</div><div class="pbig" data-max="920">{spec["big"]}</div>
<div class="pcard"><div style="display:flex; justify-content:space-between"><span class="plab">{spec["cardlab"]}</span><span style="font-size:34px; font-weight:700; color:#c9a24a">{spec["count"]}</span></div>
<div style="display:flex; justify-content:space-between; margin-top:30px">{bad}</div>
<div style="margin-top:34px; font-size:38px; font-weight:600; color:#d2553f; text-align:center">{spec["acc"]}</div></div></div>'''

TPL = {"G": tpl_G, "A": tpl_A, "B": tpl_B, "C": tpl_C, "D": tpl_D, "E": tpl_E, "F": tpl_F}

def html(spec):
    tag, bg = TAGS[spec["type"]]
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"pro" if spec.get("tpl")=="G" else ""}">
{TPL[spec.get("tpl","A")](spec, tag, bg)}{FIT}</body></html>'''

SHOT = r'''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [h,o] of JSON.parse(process.argv[2])){await p.goto('file://'+h);await p.waitForFunction(()=>document.body.dataset.ready);await p.screenshot({path:o,type:'jpeg',quality:92});}
await b.close();})();'''

def build(names):
    jobs = []
    for n in names:
        h = OUT / f"_{n}.html"; h.write_text(html(THUMBS[n]), encoding="utf-8")
        jobs.append([str(h), str(OUT / f"miniature_{n}.jpg")])
    js = OUT / "_shot.js"; js.write_text(SHOT)
    subprocess.run(["node", str(js), json.dumps(jobs)], check=True, cwd=HERE)
    for h, _ in jobs: os.remove(h)
    os.remove(js)
    return [o for _, o in jobs]

def grille(names, out, label=True):
    """Aperçu 'profil' : recadrage 3:4 centré comme sur Instagram/TikTok, 3 colonnes."""
    cw, ch, g = 360, 480, 6
    rows = (len(names) + 2) // 3
    img = Image.new("RGB", (3*cw + 2*g, rows*ch + (rows-1)*g + 140), "#ffffff")
    d = ImageDraw.Draw(img)
    from PIL import ImageFont
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    d.text((24, 50), "Aperçu de ta grille de profil (recadrage 3:4)", fill="#333", font=fnt)
    for i, n in enumerate(names):
        im = Image.open(OUT / f"miniature_{n}.jpg")
        im = im.crop((0, 240, 1080, 1680)).resize((cw, ch), Image.LANCZOS)
        x, y = (i % 3)*(cw+g), 140 + (i//3)*(ch+g)
        img.paste(im, (x, y))
        if label:
            d.ellipse((x+cw-70, y+ch-70, x+cw-14, y+ch-14), fill="#1b1915")
            d.text((x+cw-42, y+ch-42), THUMBS[n].get("tpl", "A"), fill="#e9c46a", font=fnt, anchor="mm")
    img.save(out, quality=92)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--grille":
        grille(a[1:], OUT / "apercu_profil.jpg"); print(OUT / "apercu_profil.jpg")
    else:
        for o in build(a or list(THUMBS)): print(o)

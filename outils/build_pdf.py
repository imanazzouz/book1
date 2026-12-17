#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Composition du PDF « Escape Game Papier — Le Bureau des Heures Effacées ».

Source de vérité : pages/liminaires/page-de-titre.html (textes, styles).
Ce script restitue le PDF 7 × 10 po (504 × 720 pt) page par page.
Polices : Source Sans 3 (SIL OFL) — ss3-400/600/700.ttf dans /tmp/fonts-src
(ré-extraites des polices base64 embarquées dans le HTML si /tmp a été effacé).

Usage : python3 outils/build_pdf.py
"""
import pathlib
from fontTools.ttLib import TTFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTFont

SRC = pathlib.Path('/tmp/fonts-src')
OUT = str(pathlib.Path(__file__).resolve().parent.parent / 'pages/liminaires/page-de-titre.pdf')

pdfmetrics.registerFont(RLTTFont('SS3',    str(SRC/'ss3-400.ttf')))
pdfmetrics.registerFont(RLTTFont('SS3-SB', str(SRC/'ss3-600.ttf')))
pdfmetrics.registerFont(RLTTFont('SS3-B',  str(SRC/'ss3-700.ttf')))

MM = 72.0/25.4
MMp = 25.4/72
W, H = 504.0, 720.0
ASC, CONTENT = 1.024, 1.424

# --- métriques de mesure (fontTools) ---
_fonts = {}
def metrics(f):
    if f not in _fonts:
        ft = TTFont(str(SRC/f))
        _fonts[f] = (ft.getBestCmap(), ft['hmtx'], ft['head'].unitsPerEm)
    return _fonts[f]
def width_pt(s, size, ttf='ss3-400.ttf'):
    cmap, hmtx, upem = metrics(ttf)
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / upem

def wrap(text, size, maxw_mm=150.8, unbreakable=None, ttf='ss3-400.ttf'):
    """Retour à la ligne glouton, mesures fontTools."""
    if unbreakable:
        for u in unbreakable:
            text = text.replace(u, u.replace(' ', '\u00a0'))
    maxw = maxw_mm * MM
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = w if not cur else cur + ' ' + w
        if width_pt(t.replace('\u00a0', ' '), size, ttf) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def wrap2(text, size, first_mm, rest_mm):
    """Retour à la ligne avec première ligne plus large (retrait négatif CSS)."""
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = w if not cur else cur + ' ' + w
        lim = first_mm if not lines else rest_mm
        if width_pt(t, size) <= lim*MM:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

c = canvas.Canvas(OUT, pagesize=(W, H), pageCompression=1)
c.setTitle('Escape Game Papier — Le Bureau des Heures Effacées')
c.setAuthor('')

def Y(mm):
    return H - mm*MM

def line1(text, font, size_pt, lh_pt, track_em, x_mm, ytop_mm):
    """Une ligne : ytop_mm = haut du bloc de ligne (modèle boîte CSS)."""
    off = (size_pt*ASC + (lh_pt - size_pt*CONTENT)/2) * MMp
    t = c.beginText(x_mm*MM, Y(ytop_mm + off))
    t.setFont(font, size_pt)
    t.setCharSpace(track_em*size_pt)
    t.textOut(text)
    c.drawText(t)

def para(lines, font, size_pt, lh_pt, track_em, x_mm, ytop_mm):
    for i, ln in enumerate(lines):
        line1(ln, font, size_pt, lh_pt, track_em, x_mm, ytop_mm + i*lh_pt*MMp)
    return ytop_mm + len(lines)*lh_pt*MMp

# ================= PAGE 1 : PAGE DE TITRE =================
CX = 90.4 * MM
blk_top = 50.0 * MM
kicker_base = blk_top + 15*ASC + (15 - 15*CONTENT)/2
title_top   = blk_top + 15 + 9*MM
title_base1 = title_top + 30*ASC + (34 - 30*CONTENT)/2
rule_top    = title_top + 3*34 + 6.5*MM
sub_top     = rule_top + 0.25*MM + 6.5*MM
sub_base1   = sub_top + 12*ASC + (16 - 12*CONTENT)/2

def y(p):
    return H - p

def tracked(text, font, size, base_pt, track):
    vis = pdfmetrics.stringWidth(text, font, size) + track*(len(text)-1)
    t = c.beginText(CX - vis/2, y(base_pt))
    t.setFont(font, size)
    t.setCharSpace(track)
    t.textOut(text)
    c.drawText(t)

tracked('ESCAPE GAME PAPIER', 'SS3-SB', 15, kicker_base, 0.18*15)
tracked('LE BUREAU',  'SS3-B', 30, title_base1,      0.015*30)
tracked('DES HEURES', 'SS3-B', 30, title_base1 + 34, 0.015*30)
tracked('EFFACÉES',   'SS3-B', 30, title_base1 + 68, 0.015*30)
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
half = 25*MM/2
yr = y(rule_top + 0.125*MM)
c.line(CX-half, yr, CX+half, yr)
for i, line in enumerate(['40 énigmes de logique et d’enquête',
                          'pour ados et adultes dès 14 ans',
                          'À jouer en solo ou en duo']):
    tracked(line, 'SS3', 12, sub_base1 + i*16, 0.01*12)
c.showPage()

# ================= PAGE 2 : SOMMAIRE =================
xv = 12.0
ytop = 12.0
ytop = para(['SOMMAIRE'], 'SS3-B', 26, 30, 0.015, xv, ytop)
ytop += 3.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 5.5

def groupe(label, ytop, first=False):
    if not first:
        ytop += 9.0
    ytop = para([label], 'SS3-SB', 12, 15, 0.12, xv, ytop)
    return ytop + 2.0

def entree(txt, ytop, plage=False):
    if plage:
        return para([txt], 'SS3', 10.5, 13.5, 0.02, xv, ytop)
    return para([txt], 'SS3', 11.5, 15, 0.0, xv, ytop)

ytop = groupe('AVANT L’ENQUÊTE', ytop, first=True)
for s in ['Comment jouer', 'Lire les documents', 'Utiliser les indices',
          'Votre carnet d’enquête', 'Prologue — L’enveloppe grise']:
    ytop = entree(s, ytop)
ytop = groupe('LES DOSSIERS', ytop)
dossiers = [('DOSSIER 01', 'L’accueil des oubliés', 'Énigmes 01 à 06'),
            ('DOSSIER 02', 'La salle des identités', 'Énigmes 07 à 12'),
            ('DOSSIER 03', 'Le courrier intercepté', 'Énigmes 13 à 19'),
            ('DOSSIER 04', 'L’atelier des faux', 'Énigmes 20 à 26'),
            ('DOSSIER 05', 'Les témoins de minuit', 'Énigmes 27 à 33'),
            ('DOSSIER 06', 'La chambre des originaux', 'Énigmes 34 à 39')]
for j, (did, dt, dp) in enumerate(dossiers):
    if j:
        ytop += 3.2
    ytop = para([did], 'SS3-SB', 10, 13, 0.14, xv, ytop)
    ytop = para([dt],  'SS3-SB', 11.5, 15, 0.0, xv, ytop)
    ytop = para([dp],  'SS3', 10.5, 13.5, 0.02, xv, ytop)
ytop = groupe('POUR CONCLURE L’ENQUÊTE', ytop)
for s, isp in [('Enquête finale — Qui a effacé les heures ?', False), ('Énigme 40', True),
               ('Indices progressifs', False), ('Notes d’enquête', False),
               ('Accéder au livret de solutions', False)]:
    ytop = entree(s, ytop, plage=isp)
c.showPage()

# ================= PAGE 3 : COMMENT JOUER =================
xr = 15.0
ytop = 12.0
ytop = para(['COMMENT JOUER'], 'SS3-B', 26, 30, 0.015, xr, ytop)
ytop += 3.5
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 5.5
ytop = para(wrap("Une enveloppe vous a conduit aux Archives. Pour découvrir ce qui s’y cache, vous devrez observer les documents, croiser les informations et construire votre propre raisonnement.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 3.5
blocs3 = [
    ('01 — Préparez votre matériel',
     "Un crayon et du papier suffisent. Aucun découpage ni aucune recherche sur Internet ne sont nécessaires pour résoudre les énigmes."),
    ('02 — Avancez dans l’ordre',
     "Le livre contient 40 énigmes. Les six dossiers regroupent les énigmes 01 à 39 ; l’enquête finale constitue l’énigme 40. Suivez leur ordre : certaines découvertes seront utiles plus tard."),
    ('03 — Examinez les documents',
     "Lisez la consigne, puis observez les lettres, registres, plans et témoignages. Toutes les informations nécessaires se trouvent dans le livre. Certaines devront être rapprochées d’un document précédent."),
    ('04 — Gardez une trace',
     "Notez vos réponses et les éléments importants dans votre carnet d’enquête. Distinguez ce qu’un document prouve de ce qu’il vous laisse seulement supposer."),
    ('05 — Enquêtez à votre rythme',
     "Jouez seul ou à deux. Aucun chronomètre n’est imposé : l’urgence appartient à l’histoire. À deux, confrontez vos hypothèses et justifiez vos conclusions."),
    ('06 — Demandez un indice si nécessaire',
     "Les indices sont regroupés à la fin du livre et classés par numéro d’énigme. Consultez-les un par un, puis revenez à votre recherche. Vous pouvez faire une pause et reprendre plus tard."),
]
for j, (bt, btxt) in enumerate(blocs3):
    if j:
        ytop += 3.2
    ytop = para([bt], 'SS3-SB', 12, 15, 0.01, xr, ytop)
    ytop += 1.0
    ytop = para(wrap(btxt, 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 3.5
box_top = ytop
inner = wrap("Les solutions détaillées se trouvent dans un livret PDF séparé. La page « Accéder au livret de solutions », à la fin du livre, indiquera comment l’ouvrir. Un appareil connecté sera nécessaire pour consulter ce PDF, mais pas pour résoudre les énigmes.",
             12, maxw_mm=144.3, unbreakable=["« Accéder au livret de solutions »"])
cy = box_top + 0.25 + 2.5
cy = para(['POUR VÉRIFIER VOS RÉPONSES'], 'SS3-SB', 11, 13, 0.12, xr+3.25, cy)
cy += 1.2
cy = para(inner, 'SS3', 12, 16, 0.0, xr+3.25, cy)
box_bottom = cy + 2.5 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(box_bottom), 150.8*MM, (box_bottom-box_top)*MM, stroke=1, fill=0)
c.showPage()

# ================= PAGE 4 : VOTRE CARNET D'ENQUÊTE =================
xv = 12.0
ytop = 12.0
ytop = para(['VOTRE CARNET D’ENQUÊTE'], 'SS3-B', 26, 30, 0.015, xv, ytop)
ytop += 3.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 5.5
ytop = para(wrap("Au fil des dossiers, vous allez recueillir des noms, des horaires, des codes et des informations parfois contradictoires. Gardez une trace de vos découvertes : certaines vous serviront dans les énigmes suivantes et dans l’enquête finale.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 3.5
blocs = [
    ('01 — NOTEZ LA SOURCE',
     ["Indiquez le numéro de l’énigme et le titre ou le repère du document utilisé. Vous pourrez ainsi retrouver l’information sans parcourir tout le livre."]),
    ('02 — CONSERVEZ LES INFORMATIONS EXACTES',
     ["Recopiez les noms, les dates, les horaires et les codes avec soin. Si votre réponse est un code, conservez l’ordre des caractères et les éventuels zéros au début."]),
    ('03 — DISTINGUEZ LES FAITS DES HYPOTHÈSES',
     ["Un fait est une information directement observable ou établie par votre raisonnement. Une hypothèse est une explication qui reste à vérifier.",
      "Notez ce que les documents permettent de conclure, sans leur faire dire davantage."]),
    ('04 — METTEZ VOS NOTES À JOUR',
     ["Si un nouveau document confirme ou contredit une idée, ajoutez-le à vos notes. Ne confondez pas une première impression avec une conclusion définitive."]),
]
for j, (bt, paras) in enumerate(blocs):
    if j:
        ytop += 2.6
    ytop = para([bt], 'SS3-SB', 12, 15, 0.08, xv, ytop)
    ytop += 0.8
    for k, ptxt in enumerate(paras):
        if k:
            ytop += 1.0
        ytop = para(wrap(ptxt, 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.5
ytop = para(wrap("Vous pouvez utiliser la fiche ci-dessous, les pages « Notes d’enquête » ou une feuille séparée.", 12, unbreakable=["« Notes d’enquête »"]), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.0
ytop = para(['FICHE DE NOTES'], 'SS3-SB', 12, 15, 0.12, xv, ytop)
ytop += 1.2
TRAIT = -0.024

def ligne_mixte(label, traits, ytop):
    off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
    base = Y(ytop + off)
    t = c.beginText(xv*MM, base)
    t.setFont('SS3', 12)
    t.setCharSpace(0)
    t.textOut(label)
    c.drawText(t)
    x2 = xv + width_pt(label, 12) * MMp
    t2 = c.beginText(x2*MM, base)
    t2.setFont('SS3', 12)
    t2.setCharSpace(TRAIT*12)
    t2.textOut(traits)
    c.drawText(t2)

box_top = ytop
cy = box_top + 0.25 + 2.0
ligne_mixte('Énigme n° : ', '_'*10, cy)
cy += 16*MMp + 2.0
ligne_mixte('Document ou repère : ', '_'*26, cy)
cy += 16*MMp
for lab in ['Réponse obtenue, si nécessaire :', 'Fait établi :', 'Hypothèse à vérifier :', 'Lien avec une autre découverte :']:
    cy += 1.5
    cy = para([lab], 'SS3', 12, 16, 0.0, xv, cy)
    cy += 2.0
    cy = para(['_'*48], 'SS3', 12, 16, TRAIT, xv, cy)
box_bottom = cy + 2.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xv*MM, Y(box_bottom), 150.8*MM, (box_bottom-box_top)*MM, stroke=1, fill=0)
c.showPage()

# ================= PAGE 5 : PROLOGUE (recto) =================
xr = 15.0
ytop = 12.0
ytop = para(['PROLOGUE'], 'SS3-SB', 11, 13, 0.14, xr, ytop)
ytop += 1.5
ytop = para(['L’ENVELOPPE GRISE'], 'SS3-B', 24, 28, 0.015, xr, ytop)
ytop += 3.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 5.5

ytop = para(wrap("À 21 h 17, une enveloppe grise glisse sous votre porte.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4
ytop = para(wrap("Elle ne porte ni timbre ni nom d’expéditeur. À l’intérieur, vous trouvez une photographie des Archives municipales et une lettre.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4

lettre_x = xr + 8.5
lettre_top = ytop
for k, p in enumerate(["« Quelqu’un modifie les registres de la ville. Votre dossier figure parmi les prochains à être effacés.",
                       "À minuit, la destruction des originaux commencera. Les copies ne suffiront plus à prouver ce qui a été changé.",
                       "Rendez-vous à l’entrée de service des Archives, à 22 heures. La porte sera ouverte. Commencez par le registre de l’accueil.",
                       "Ne vous contentez pas de croire les documents. Comparez-les. »"]):
    if k:
        ytop += 2.0
    ytop = para(wrap(p, 12, 142.3), 'SS3', 12, 16, 0.0, lettre_x, ytop)
lettre_bottom = ytop + 2*1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line((xr+4.125)*MM, Y(lettre_top-1.2), (xr+4.125)*MM, Y(lettre_bottom))
ytop = lettre_bottom + 2.4

ytop = para(wrap("Vous relisez la lettre. Un détail vous trouble : votre nom et votre adresse figurent en tête de la page.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4
ytop = para(wrap("À 22 heures, vous arrivez devant les Archives. Le bâtiment est silencieux. Comme annoncé, la porte de service s’ouvre lorsque vous la poussez.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4
ytop = para(wrap("Dans le hall, une lampe éclaire le bureau d’accueil. Un registre est resté ouvert à côté d’une chemise portant la mention « Dossier 01 ».", 12, unbreakable=["« Dossier 01 »"]), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4
ytop = para(wrap("Vous posez l’enveloppe sur le bureau.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4
ytop = para(wrap("L’enquête commence ici.", 12), 'SS3', 12, 16, 0.0, xr, ytop)

ytop += 4.0
box_top = ytop
cy = box_top + 0.25 + 3.0
cy = para(['AVANT D’ENTRER'], 'SS3-SB', 11, 13, 0.12, xr+3.25, cy)
cy += 1.5
regles = [
    "• Toutes les informations nécessaires pour résoudre les énigmes se trouvent dans le livre. Aucune recherche sur Internet n’est nécessaire.",
    "• Conservez vos réponses et vos découvertes dans votre carnet d’enquête : certaines seront utiles plus tard.",
    "• Les indices sont facultatifs. Les solutions complètes se trouvent dans un PDF séparé, accessible selon les indications données à la fin du livre.",
    "• Aucun découpage ni aucune déchirure ne sont nécessaires.",
    "• L’échéance de minuit appartient à l’histoire : vous pouvez jouer à votre rythme.",
]
for j, rg in enumerate(regles):
    if j:
        cy += 2.0
    lines = wrap2(rg, 11.5, 144.3, 140.3)
    for i, ln in enumerate(lines):
        line1(ln, 'SS3', 11.5, 15, 0.0, xr+3.25 + (0 if i == 0 else 4.0), cy + i*15*MMp)
    cy += len(lines)*15*MMp
box_bottom = cy + 3.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(box_bottom), 150.8*MM, (box_bottom-box_top)*MM, stroke=1, fill=0)
c.showPage()

# ================= PAGE 6 : ÉNIGME 01 — LE REGISTRE INCOMPLET (verso) =================
xv = 12.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 3.0
ytop = para(['ÉNIGME 01'], 'SS3-SB', 11, 13, 0.14, xv, ytop)
ytop += 1.5
ytop = para(['LE REGISTRE INCOMPLET'], 'SS3-B', 20, 24, 0.015, xv, ytop)
ytop += 3.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 5.5

ytop = para(wrap("Le registre indiqué dans la lettre est ouvert sur le bureau d’accueil. Il répertorie les chemises préparées pour le classement.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.4
ytop = para(wrap("Une case est restée vide. Juste au-dessus du tableau, une note explique comment les numéros sont attribués.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 4.0

# --- DOCUMENT A : encadré (filet 0,25 mm #666, marge interne 3 mm) ---
doc_x, doc_w = xv, 150.8
in_x = doc_x + 3.25          # intérieur : bordure + marge
in_w = 144.3
doc_top = ytop
cy = doc_top + 0.25 + 3.0
cy = para(['DOCUMENT A — REGISTRE DE CLASSEMENT'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 2.5
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 2.5
cy = para(['RÈGLE D’ATTRIBUTION'], 'SS3-SB', 10, 13, 0.14, in_x, cy)
cy += 1.2
cy = para(wrap("Pour une même série, chaque nouvelle chemise reçoit le numéro de la précédente augmenté de 4. Le préfixe « A- » reste inchangé.",
               12, in_w, unbreakable=["« A- »"]), 'SS3', 12, 16, 0.0, in_x, cy)
cy += 3.0

# --- tableau du registre : 2 colonnes, 5 lignes de données ---
tab_x, tab_w = in_x, in_w
col1 = 56.0
row_h = 16*MMp + 2*1.8
tab_top = cy
rows = [('01', 'A-172'), ('02', 'A-176'), ('03', 'A-180'), ('04', 'A-___'), ('05', 'A-188')]
for i, (col_ordre, col_num) in enumerate([('Ordre d’enregistrement', 'Numéro de la chemise')] + rows):
    rt = tab_top + i*row_h
    fonte = 'SS3-SB' if i == 0 else 'SS3'
    cte = 0.0
    line1(col_ordre, fonte, 12, 16, cte, tab_x+2.0, rt+1.8)
    if col_num == 'A-___':
        off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
        base = Y(rt+1.8+off)
        t = c.beginText((tab_x+col1+2.0)*MM, base)
        t.setFont('SS3', 12)
        t.setCharSpace(0)
        t.textOut('A-')
        c.drawText(t)
        x2 = tab_x+col1+2.0 + width_pt('A-', 12)*MMp
        t2 = c.beginText(x2*MM, base)
        t2.setFont('SS3', 12)
        t2.setCharSpace(TRAIT*12)
        t2.textOut('___')
        c.drawText(t2)
    else:
        line1(col_num, fonte, 12, 16, cte, tab_x+col1+2.0, rt+1.8)
# filets du tableau
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+6*row_h), tab_w*MM, 6*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))   # souligné en-tête
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
c.line((tab_x+col1)*MM, Y(tab_top), (tab_x+col1)*MM, Y(tab_top+6*row_h))  # séparateur colonnes
for k in range(2, 6):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 6*row_h
doc_bottom = cy + 3.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(doc_x*MM, Y(doc_bottom), doc_w*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- mission, zone de réponse, conservation ---
ytop += 4.0
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 1.5
ytop = para(wrap("Quel numéro complète la quatrième ligne ?", 12), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 1.0
ytop = para(wrap("Écrivez la référence complète, avec le préfixe « A- ».", 12, unbreakable=["« A- »"]), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.5
off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
base = Y(ytop + off)
t = c.beginText(xv*MM, base)
t.setFont('SS3', 12)
t.setCharSpace(0)
t.textOut('Référence de la chemise : ')
c.drawText(t)
x2 = xv + width_pt('Référence de la chemise : ', 12)*MMp
t2 = c.beginText(x2*MM, base)
t2.setFont('SS3', 12)
t2.setCharSpace(TRAIT*12)
t2.textOut('_'*22)
c.drawText(t2)
ytop += 16*MMp

ytop += 3.5
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 1.2
ytop = para(wrap("Recopiez cette référence dans votre carnet d’enquête, à la ligne « Énigme 01 ».", 12, unbreakable=["« Énigme 01 »"]), 'SS3', 12, 16, 0.0, xv, ytop)
print(f'ÉNIGME 01 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 7 : ÉNIGME 02 — LES BADGES ÉCHANGÉS (recto) =================
xr = 15.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 2.3
ytop = para(['ÉNIGME 02'], 'SS3-SB', 11, 13, 0.14, xr, ytop)
ytop += 1.1
ytop = para(['LES BADGES ÉCHANGÉS'], 'SS3-B', 20, 24, 0.015, xr, ytop)
ytop += 2.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 4.0

ytop = para(wrap("Dans un tiroir du bureau d’accueil, quatre badges ont été rangés dans les mauvaises pochettes. Aucun ne porte de nom.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.0
ytop = para(wrap("Une fiche d’attribution est glissée sous le plateau. Elle contient les indications nécessaires pour retrouver le propriétaire officiel de chaque badge.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.4

def tracked_cx(text, font, size, base_mm, track, cx_mm):
    vis = pdfmetrics.stringWidth(text, font, size) + track*(len(text)-1)
    t = c.beginText(cx_mm*MM - vis/2, Y(base_mm))
    t.setFont(font, size)
    t.setCharSpace(track)
    t.textOut(text)
    c.drawText(t)

# --- DOCUMENT A : quatre badges identiques en grille 2 × 2 ---
doc_top = ytop
in_x = xr + 2.25          # bordure 0,25 + marge 2 mm
in_w = 146.3
cy = doc_top + 0.25 + 2.0
cy = para(['DOCUMENT A — BADGES RETROUVÉS'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.2

BADGE_W, BADGE_H = 58.0, 12.0
BADGE_HGAP, BADGE_VGAP = 10.0, 2.0
cluster_w = 2*BADGE_W + BADGE_HGAP
bx0 = in_x + (in_w - cluster_w)/2
badges = [('5831', 0, 0), ('2965', 1, 0), ('8624', 0, 1), ('4172', 1, 1)]
for num, col, row in badges:
    bx = bx0 + col*(BADGE_W + BADGE_HGAP)
    by = cy + row*(BADGE_H + BADGE_VGAP)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(bx*MM, Y(by+BADGE_H), BADGE_W*MM, BADGE_H*MM, stroke=1, fill=0)
    cx = bx + BADGE_W/2
    tracked_cx('ARCHIVES', 'SS3-SB', 10, by+1.0+(10*ASC+(10.5-10*CONTENT)/2)*MMp, 0.14*10, cx)
    tracked_cx(num, 'SS3-SB', 16, by+1.0+10.5*MMp+0.3+(16*ASC+(16.5-16*CONTENT)/2)*MMp, 0.015*16, cx)
cy += 2*BADGE_H + BADGE_VGAP
doc_bottom = cy + 2.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- DOCUMENT B : fiche d'attribution ---
ytop += 2.4
doc_top = ytop
cy = doc_top + 0.25 + 2.0
cy = para(['DOCUMENT B — FICHE D’ATTRIBUTION'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.2
cy = para(wrap("Ces quatre badges sont attribués à Nora, Sami, Camille et Émile. Chaque personne possède un seul badge, et chaque badge appartient à une seule personne.",
               12, in_w), 'SS3', 12, 16, 0.0, in_x, cy)
cy += 1.2
for k, b in enumerate(["• Le numéro du badge de Nora commence par 4.",
                       "• Le numéro du badge de Sami se termine par 24.",
                       "• Le numéro du badge d’Émile est inférieur à 3000."]):
    if k:
        cy += 1.2
    lines = wrap2(b, 12, in_w, in_w-4.0)
    for i, ln in enumerate(lines):
        line1(ln, 'SS3', 12, 16, 0.0, in_x + (0 if i == 0 else 4.0), cy + i*16*MMp)
    cy += len(lines)*16*MMp
doc_bottom = cy + 2.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- mission : question + tableau de réponse ---
ytop += 2.4
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 1.2
ytop = para(wrap("À qui chaque badge est-il attribué ?", 12), 'SS3-SB', 12, 16, 0.0, xr, ytop)
ytop += 0.6
ytop = para(wrap("Complétez le tableau en utilisant chaque numéro une seule fois.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.0

TAB_LH = 14.0
tab_pad = 1.0
row_h = TAB_LH*MMp + 2*tab_pad
col1 = 32.0
tab_x, tab_w = xr, 150.8
tab_top = ytop
rows7 = [('Employé', 'Numéro du badge', True), ('Nora', '_'*20, False), ('Sami', '_'*20, False),
         ('Camille', '_'*20, False), ('Émile', '_'*20, False)]
for i, (c1, c2, head) in enumerate(rows7):
    rt = tab_top + i*row_h
    fonte = 'SS3-SB' if head else 'SS3'
    line1(c1, fonte, 12, TAB_LH, 0.0, tab_x+2.0, rt+tab_pad)
    if head:
        line1(c2, fonte, 12, TAB_LH, 0.0, tab_x+col1+2.0, rt+tab_pad)
    else:
        line1(c2, 'SS3', 12, TAB_LH, TRAIT, tab_x+col1+2.0, rt+tab_pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+5*row_h), tab_w*MM, 5*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
c.line((tab_x+col1)*MM, Y(tab_top), (tab_x+col1)*MM, Y(tab_top+5*row_h))
for k in range(2, 5):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
ytop = tab_top + 5*row_h

# --- conservation ---
ytop += 2.2
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 1.0
ytop = para(wrap("Recopiez les quatre associations dans votre carnet d’enquête, à la ligne « Énigme 02 ». Elles vous serviront pour lire le journal des accès dans l’énigme suivante.", 12, unbreakable=["« Énigme 02 »"]), 'SS3', 12, 16, 0.0, xr, ytop)
print(f'ÉNIGME 02 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 8 : ÉNIGME 03 — LE PASSAGE DE TROP (verso) =================
xv = 12.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 2.3
ytop = para(['ÉNIGME 03'], 'SS3-SB', 11, 13, 0.14, xv, ytop)
ytop += 1.1
ytop = para(['LE PASSAGE DE TROP'], 'SS3-B', 20, 24, 0.015, xv, ytop)
ytop += 2.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 3.8

ytop = para(wrap("À côté du plateau à badges, une imprimante a laissé sortir le journal des accès. Plusieurs passages y figurent autour de l’heure de fermeture.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.8
ytop = para(wrap("Avant de comparer les horaires, vous remarquez une note du service technique.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.2

# --- DOCUMENT A : note technique ---
in_x = xv + 2.05          # bordure 0,25 + marge 1,8 mm
in_w = 146.7
doc_top = ytop
cy = doc_top + 0.25 + 1.8
cy = para(['DOCUMENT A — NOTE TECHNIQUE'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.0
for k, p in enumerate(["Les Archives ferment à 22 h 00. Aucun passage n’est autorisé après cette heure.",
                       "L’horloge du lecteur de badges avance de huit minutes. Ce décalage est resté constant pendant toute la période présentée dans le journal.",
                       "Toutes les heures du journal proviennent de ce lecteur. Pour retrouver l’heure réelle d’un passage, retirez huit minutes à l’heure enregistrée."]):
    if k:
        cy += 1.0
    cy = para(wrap(p, 12, in_w), 'SS3', 12, 16, 0.0, in_x, cy)
doc_bottom = cy + 1.8 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xv*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- DOCUMENT B : journal des accès ---
ytop += 2.2
doc_top = ytop
cy = doc_top + 0.25 + 1.8
cy = para(['DOCUMENT B — JOURNAL DES ACCÈS'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.0
cy = para(wrap("Tous les événements ci-dessous ont eu lieu le même soir.", 12, in_w), 'SS3', 12, 16, 0.0, in_x, cy)
cy += 1.0

TAB_LH = 14.0
tab_pad = 0.9
row_h = TAB_LH*MMp + 2*tab_pad
colA, colB = 38.0, 20.0
tab_x, tab_w = in_x, in_w
tab_top = cy
rows8 = [('Heure enregistrée', 'Badge', 'Événement', True),
         ('21 h 50', '8624', 'Sortie', False),
         ('21 h 59', '4172', 'Sortie', False),
         ('22 h 05', '2965', 'Sortie', False),
         ('22 h 14', '5831', 'Entrée', False)]
for i, (r1, r2, r3, head) in enumerate(rows8):
    rt = tab_top + i*row_h
    fonte = 'SS3-SB' if head else 'SS3'
    line1(r1, fonte, 12, TAB_LH, 0.0, tab_x+2.0, rt+tab_pad)
    line1(r2, fonte, 12, TAB_LH, 0.0, tab_x+colA+2.0, rt+tab_pad)
    line1(r3, fonte, 12, TAB_LH, 0.0, tab_x+colA+colB+2.0, rt+tab_pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+5*row_h), tab_w*MM, 5*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
c.line((tab_x+colA)*MM, Y(tab_top), (tab_x+colA)*MM, Y(tab_top+5*row_h))
c.line((tab_x+colA+colB)*MM, Y(tab_top), (tab_x+colA+colB)*MM, Y(tab_top+5*row_h))
for k in range(2, 5):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 5*row_h
doc_bottom = cy + 1.8 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xv*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- mission : question + trois champs de réponse ---
ytop += 2.2
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 1.0
ytop = para(wrap("Après correction des horaires, quel badge a été utilisé pour entrer après la fermeture ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.6
ytop = para(wrap("Indiquez son propriétaire officiel à l’aide des associations trouvées dans l’énigme 02, puis notez l’heure réelle de cette entrée.", 12, unbreakable=["« Énigme 02 »"]), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.2

def champ(parts, ytop):
    """Ligne de champ : suite de (texte, track_em) dessinés côte à côte."""
    off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
    base = Y(ytop + off)
    x = xv
    for txt, tr in parts:
        t = c.beginText(x*MM, base)
        t.setFont('SS3', 12)
        t.setCharSpace(tr*12)
        t.textOut(txt)
        c.drawText(t)
        x += (width_pt(txt, 12) + tr*12*(len(txt)-1)) * MMp

champ([('Numéro du badge : ', 0.0), ('_'*26, TRAIT)], ytop)
ytop += 16*MMp + 1.8
champ([('Badge attribué à : ', 0.0), ('_'*26, TRAIT)], ytop)
ytop += 16*MMp + 1.8
champ([('Heure réelle de l’entrée : ', 0.0), ('_'*6, TRAIT), (' h ', 0.0), ('_'*6, TRAIT)], ytop)
ytop += 16*MMp

# --- conservation ---
ytop += 2.0
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.8
ytop = para(wrap("Notez ces trois éléments dans votre carnet d’enquête, à la ligne « Énigme 03 ».", 12, unbreakable=["« Énigme 03 »"]), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.0
ytop = para(wrap("Ce journal prouve l’utilisation d’un badge, mais ne permet pas, à lui seul, de savoir qui le portait.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
print(f'ÉNIGME 03 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 9 : ÉNIGME 04 — LE MESSAGE DE PERMANENCE (recto) =================
xr = 15.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 2.3
ytop = para(['ÉNIGME 04'], 'SS3-SB', 11, 13, 0.14, xr, ytop)
ytop += 1.1
ytop = para(['LE MESSAGE DE PERMANENCE'], 'SS3-B', 20, 24, 0.015, xr, ytop)
ytop += 2.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 3.8

ytop = para(wrap("Sous le journal des accès, vous découvrez une note destinée au personnel de permanence. Une indication manuscrite explique comment retrouver le nom du document à consulter ensuite.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.5

# --- INDICATION d'extraction, en dehors du cadre de la note ---
ytop = para(['INDICATION'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 1.2
ytop = para(wrap("Prenez la première lettre de chacune des quatre consignes ci-dessous. Lisez ces lettres de haut en bas, sans les réorganiser.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.5

# --- DOCUMENT A : note de permanence — quatre consignes ---
in_x = xr + 2.25
in_w = 146.3
doc_top = ytop
cy = doc_top + 0.25 + 2.0
cy = para(['DOCUMENT A — NOTE DE PERMANENCE'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.2
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 2.0
for k, p in enumerate(["Préparez les dossiers demandés avant chaque relève.",
                       "Laissez les registres sur le bureau d’accueil.",
                       "Assurez-vous que les documents restent dans leur chemise.",
                       "Notez toute anomalie dans le cahier de permanence."]):
    if k:
        cy += 3.5
    cy = para(wrap(p, 12, in_w), 'SS3', 12, 16, 0.0, in_x, cy)
doc_bottom = cy + 2.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- mission : question + quatre cases ---
ytop += 3.0
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 1.2
ytop = para(wrap("Quel mot de quatre lettres obtenez-vous ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xr, ytop)
ytop += 1.0
ytop = para(wrap("Il désigne le type de document à consulter ensuite.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.0
ytop = para(['Mot obtenu :'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 2.5
CASE = 9.0
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
for i in range(4):
    cx0 = xr + i*(CASE + 6.0)
    c.rect(cx0*MM, Y(ytop+CASE), CASE*MM, CASE*MM, stroke=1, fill=0)
ytop += CASE

# --- conservation ---
ytop += 3.0
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 1.2
ytop = para(wrap("Recopiez ce mot dans votre carnet d’enquête, à la ligne « Énigme 04 ».", 12, unbreakable=["« Énigme 04 »"]), 'SS3', 12, 16, 0.0, xr, ytop)
print(f'ÉNIGME 04 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 10 : ÉNIGME 05 — LE PLAN INTERDIT (verso) =================
xv = 12.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 2.3
ytop = para(['ÉNIGME 05'], 'SS3-SB', 11, 13, 0.14, xv, ytop)
ytop += 1.1
ytop = para(['LE PLAN INTERDIT'], 'SS3-B', 20, 24, 0.015, xv, ytop)
ytop += 2.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 3.5

ytop = para(wrap("Dans le présentoir de l’accueil, vous trouvez le document indiqué par la note de permanence.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.6
ytop = para(wrap("Plusieurs passages sont fermés pour maintenance. Vous devez rejoindre le sas intérieur en utilisant uniquement les passages ouverts.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 2.0

# --- DOCUMENT A : plan de circulation (schéma vectoriel) ---
in_x = xv + 2.05
in_w = 146.7
doc_top = ytop
cy = doc_top + 0.25 + 1.8
cy = para(['DOCUMENT A — PLAN DE CIRCULATION'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.0
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.0
svg_top = cy

def stext(text, font, size, track, x_mm, baseline_mm):
    t = c.beginText(x_mm*MM, Y(baseline_mm))
    t.setFont(font, size)
    t.setCharSpace(track*size)
    t.textOut(text)
    c.drawText(t)

def stext_cx(text, font, size, track, cx_mm, baseline_mm):
    vis = pdfmetrics.stringWidth(text, font, size) + track*size*(len(text)-1)
    stext(text, font, size, track, cx_mm - (vis*MMp)/2, baseline_mm)

XC = [29.34, 73.35, 117.36]
YC = [6.25, 23.25, 40.25]
BW, BH = 35.0, 11.0

def sx(x): return in_x + x
def sy(y): return svg_top + y

# liaisons ouvertes (traits continus)
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
open_links = [(46.84, 40.25, 55.85, 40.25),    # Accueil — Réserve
              (90.85, 40.25, 99.86, 40.25),    # Accueil — Vestiaire
              (73.35, 34.75, 73.35, 28.75),    # Accueil — Galerie
              (46.84, 23.25, 55.85, 23.25),    # Salle de tri — Galerie
              (90.85, 23.25, 99.86, 23.25),    # Galerie — Reprographie
              (103.12, 17.75, 87.58, 11.75)]   # Reprographie — Sas intérieur
for x1, y1, x2, y2 in open_links:
    c.line(sx(x1)*MM, Y(sy(y1)), sx(x2)*MM, Y(sy(y2)))
# liaisons fermées (trait + croix X au milieu)
closed_links = [(29.34, 34.75, 29.34, 28.75, 29.34, 31.75),   # Réserve — Salle de tri
                (73.35, 17.75, 73.35, 11.75, 73.35, 14.75),   # Galerie — Sas intérieur
                (117.36, 34.75, 117.36, 28.75, 117.36, 31.75)]  # Vestiaire — Reprographie
for x1, y1, x2, y2, mx, my in closed_links:
    c.line(sx(x1)*MM, Y(sy(y1)), sx(x2)*MM, Y(sy(y2)))
    c.setLineWidth(0.3*MM)
    c.line(sx(mx-1.8)*MM, Y(sy(my-1.8)), sx(mx+1.8)*MM, Y(sy(my+1.8)))
    c.line(sx(mx-1.8)*MM, Y(sy(my+1.8)), sx(mx+1.8)*MM, Y(sy(my-1.8)))
    c.setLineWidth(0.25*MM)
# pièces (rectangles) et étiquettes
pieces = [('SAS INTÉRIEUR', 'ARRIVÉE', 73.35, 6.25),
          ('SALLE DE TRI', None, 29.34, 23.25),
          ('GALERIE', None, 73.35, 23.25),
          ('REPROGRAPHIE', None, 117.36, 23.25),
          ('RÉSERVE', None, 29.34, 40.25),
          ('ACCUEIL', 'DÉPART', 73.35, 40.25),
          ('VESTIAIRE', None, 117.36, 40.25)]
for name, mention, x_c, y_c in pieces:
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(sx(x_c-BW/2)*MM, Y(sy(y_c+BH/2)), BW*MM, BH*MM, stroke=1, fill=0)
    stext_cx(name, 'SS3-SB', 11.5, 0.0, sx(x_c), sy(y_c+0.6))
    if mention:
        stext_cx(mention, 'SS3-SB', 10, 0.12, sx(x_c), sy(y_c+4.2))
# légende sous le plan
stext('LÉGENDE', 'SS3-SB', 10, 0.14, sx(1), sy(51.55))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(sx(1)*MM, Y(sy(55.15)), sx(13)*MM, Y(sy(55.15)))
stext('Trait continu : passage ouvert.', 'SS3', 11.5, 0.0, sx(16), sy(56.55))
c.line(sx(1)*MM, Y(sy(60.15)), sx(13)*MM, Y(sy(60.15)))
c.setLineWidth(0.3*MM)
c.line(sx(5.2)*MM, Y(sy(58.35)), sx(8.8)*MM, Y(sy(61.95)))
c.line(sx(5.2)*MM, Y(sy(61.95)), sx(8.8)*MM, Y(sy(58.35)))
stext('Trait barré d’un X : passage fermé.', 'SS3', 11.5, 0.0, sx(16), sy(61.55))

cy = svg_top + 63.1
doc_bottom = cy + 1.8 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xv*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- règles de déplacement ---
ytop += 2.0
ytop = para(['RÈGLES DE DÉPLACEMENT'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 1.0
for k, b in enumerate(["• Partez de l’accueil et rejoignez le sas intérieur.",
                       "• Empruntez uniquement les liaisons dessinées.",
                       "• Un passage marqué d’un X est infranchissable.",
                       "• Ne revenez pas dans une pièce déjà visitée.",
                       "• Deux pièces voisines ne communiquent pas si aucun passage ne les relie."]):
    if k:
        ytop += 1.0
    lines = wrap2(b, 12, 150.8, 146.8)
    for i, ln in enumerate(lines):
        line1(ln, 'SS3', 12, 16, 0.0, xv + (0 if i == 0 else 4.0), ytop + i*16*MMp)
    ytop += len(lines)*16*MMp

# --- mission : question + zone de réponse ---
ytop += 2.0
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 1.0
ytop = para(wrap("Quel itinéraire permet de rejoindre le sas intérieur ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.5
ytop = para(wrap("Vous pouvez tracer votre parcours au crayon. Écrivez ensuite les noms des pièces traversées dans l’ordre, en incluant le départ et l’arrivée.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.0
ytop = para(['Itinéraire :'], 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.5
ytop = para(['_'*48], 'SS3', 12, 14, TRAIT, xv, ytop)
ytop += 1.8
ytop = para(['_'*48], 'SS3', 12, 14, TRAIT, xv, ytop)

# --- conservation ---
ytop += 2.0
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.8
ytop = para(wrap("Notez cet itinéraire dans votre carnet d’enquête, à la ligne « Énigme 05 ».", 12, unbreakable=["« Énigme 05 »"]), 'SS3', 12, 16, 0.0, xv, ytop)
print(f'ÉNIGME 05 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 11 : ÉNIGME 06 — LA PORTE SANS NOM (recto) =================
xr = 15.0
ytop = 12.0
ytop = para(['DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 2.3
ytop = para(['ÉNIGME 06'], 'SS3-SB', 11, 13, 0.14, xr, ytop)
ytop += 1.1
ytop = para(['LA PORTE SANS NOM'], 'SS3-B', 20, 24, 0.015, xr, ytop)
ytop += 2.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 3.0

ytop = para(wrap("Vous atteignez le sas intérieur. Quatre portes vous font face, sans nom de service. Seuls les repères I, II, III et IV permettent de les distinguer.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.4
ytop = para(wrap("Une fiche fixée au mur explique comment choisir la bonne porte à partir des informations recueillies à l’accueil.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.5

# --- DOCUMENT A : fiche d’orientation (instructions + tableau des portes) ---
in_x = xr + 2.25
in_w = 146.3
doc_top = ytop
cy = doc_top + 0.25 + 2.0
cy = para(['DOCUMENT A — FICHE D’ORIENTATION'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 1.0
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.line(in_x*MM, Y(cy+0.1), (in_x+in_w)*MM, Y(cy+0.1))
cy += 0.2 + 1.0
for k, ln in enumerate(['Retenez la seule ligne qui correspond à ces trois éléments :',
                        '• La référence de chemise complétée dans l’énigme 01.',
                        '• La dernière pièce traversée avant le sas intérieur dans l’énigme 05.',
                        '• Le badge utilisé pour entrer après la fermeture dans l’énigme 03.',
                        'Les trois éléments doivent correspondre sur une même ligne.']):
    if k:
        cy += 0.75
    cy = para([ln], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 0.8

# tableau : 4 colonnes, 1 ligne d’en-tête + 4 lignes de données
tab_x, tab_w = in_x, in_w
row_h = 7.2
pad = (row_h - 16*MMp)/2
cols = [20.0, 30.0, 48.0, 48.3]
c1, c2, c3, c4 = [tab_x] + [tab_x + sum(cols[:i]) for i in (1, 2, 3)]
trows = [(('Porte', 'SS3-SB'), ('Référence', 'SS3-SB'), ('Pièce précédente', 'SS3-SB'), ('Badge mentionné', 'SS3-SB')),
         (('I', 'SS3'), ('A-180', 'SS3'), ('Reprographie', 'SS3'), ('5831', 'SS3')),
         (('II', 'SS3'), ('A-184', 'SS3'), ('Galerie', 'SS3'), ('5831', 'SS3')),
         (('III', 'SS3'), ('A-184', 'SS3'), ('Reprographie', 'SS3'), ('8624', 'SS3')),
         (('IV', 'SS3'), ('A-184', 'SS3'), ('Reprographie', 'SS3'), ('5831', 'SS3'))]
tab_top = cy
for i, row in enumerate(trows):
    rt = tab_top + i*row_h
    for j, (txt, fnt) in enumerate(row):
        line1(txt, fnt, 12, 16, 0.0, (c1, c2, c3, c4)[j] + 2.0, rt + pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+5*row_h), tab_w*MM, 5*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for xk in (c2, c3, c4):
    c.line(xk*MM, Y(tab_top), xk*MM, Y(tab_top+5*row_h))
for k in range(2, 5):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 5*row_h
doc_bottom = cy + 2.0 + 0.25
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.rect(xr*MM, Y(doc_bottom), 150.8*MM, (doc_bottom-doc_top)*MM, stroke=1, fill=0)
ytop = doc_bottom

# --- champs de réponse ---
def champ6(parts, ytop):
    off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
    base = Y(ytop + off)
    x0 = xr
    for txt, tr in parts:
        t = c.beginText(x0*MM, base)
        t.setFont('SS3', 12)
        t.setCharSpace(tr*12)
        t.textOut(txt)
        c.drawText(t)
        x0 += (width_pt(txt, 12) + tr*12*(len(txt)-1)) * MMp

# --- mission : question + porte choisie ---
ytop += 1.5
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.6
ytop = para(wrap("Quelle porte correspond aux trois informations ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xr, ytop)
ytop += 0.6
champ6([('Porte choisie : ', 0.0), ('_'*30, TRAIT)], ytop)
ytop += 16*MMp

# --- relevé de l’incident ---
ytop += 1.5
ytop = para(['RELEVÉ DE L’INCIDENT'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.6
ytop = para(['Avant de poursuivre, rassemblez les éléments établis dans les énigmes 02 et 03.'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 0.8
champ6([('Badge utilisé après la fermeture : ', 0.0), ('_'*15, TRAIT)], ytop)
ytop += 16*MMp + 1.1
champ6([('Badge officiellement attribué à : ', 0.0), ('_'*15, TRAIT)], ytop)
ytop += 16*MMp + 1.1
champ6([('Heure réelle de l’entrée : ', 0.0), ('_'*6, TRAIT), (' h ', 0.0), ('_'*6, TRAIT)], ytop)
ytop += 16*MMp + 0.9
ytop = para(['Ce que le journal permet d’affirmer :'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 0.25
ytop = para(['Un badge a été utilisé pour entrer après la fermeture.'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 0.8
ytop = para(['Ce qu’il ne permet pas encore d’affirmer :'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 0.25
ytop = para(['L’identité de la personne qui portait ce badge.'], 'SS3', 12, 16, 0.0, xr, ytop)

# --- transition ---
ytop += 1.5
ytop = para(['POUR POURSUIVRE'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.6
ytop = para(wrap("Conservez le repère de la porte et votre relevé dans le carnet d’enquête. Vous pouvez maintenant poursuivre votre recherche dans la salle des identités.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
print(f'ÉNIGME 06 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

c.save()
print('PDF écrit :', OUT, pathlib.Path(OUT).stat().st_size, 'octets')

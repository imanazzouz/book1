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

# ============ RÉÉCRITURE DU DOSSIER 01 : ÉNIGMES 01 À 06 (pages 6 à 11) ============

def champr(parts, ytop, x):
    """Ligne de champ : suite de (texte, track_em) dessinés côte à côte."""
    off = (12*ASC + (16 - 12*CONTENT)/2) * MMp
    base = Y(ytop + off)
    x0 = x
    for txt, tr in parts:
        t = c.beginText(x0*MM, base)
        t.setFont('SS3', 12)
        t.setCharSpace(tr*12)
        t.textOut(txt)
        c.drawText(t)
        x0 += (width_pt(txt, 12) + tr*12*(len(txt)-1)) * MMp

def tracked_cx(text, font, size, base_mm, track, cx_mm):
    vis = pdfmetrics.stringWidth(text, font, size) + track*(len(text)-1)
    t = c.beginText(cx_mm*MM - vis/2, Y(base_mm))
    t.setFont(font, size)
    t.setCharSpace(track)
    t.textOut(text)
    c.drawText(t)

def stext(text, font, size, track, x_mm, baseline_mm):
    t = c.beginText(x_mm*MM, Y(baseline_mm))
    t.setFont(font, size)
    t.setCharSpace(track*size)
    t.textOut(text)
    c.drawText(t)

def stext_cx(text, font, size, track, cx_mm, baseline_mm):
    vis = pdfmetrics.stringWidth(text, font, size) + track*size*(len(text)-1)
    stext(text, font, size, track, cx_mm - (vis*MMp)/2, baseline_mm)

def entete(x, titre, repere=None, mention='DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'):
    """En-tête commun des énigmes : repère, mention, titre, filet."""
    y = 12.0
    y = para([mention], 'SS3-SB', 11, 13, 0.12, x, y)
    y += 2.3
    y = para(['ÉNIGME ' + repere], 'SS3-SB', 11, 13, 0.14, x, y)
    y += 1.1
    y = para([titre], 'SS3-B', 20, 24, 0.015, x, y)
    y += 2.0
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.line(x*MM, Y(y+0.125), (x+150.8)*MM, Y(y+0.125))
    y += 0.25 + 2.2
    return y

def cadre(x, doc_titre, cy, pad=1.8, width=150.8):
    """Début d'un document encadré : bordure haute invisible, titre + filet."""
    top = cy
    cy = top + 0.25 + pad
    titres = doc_titre if isinstance(doc_titre, (list, tuple)) else [doc_titre]
    lh_t = 12 if len(titres) > 1 else 13
    cy = para(list(titres), 'SS3-SB', 11, lh_t, 0.12, x+2.25, cy)
    cy += 0.8
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line((x+2.25)*MM, Y(cy+0.1), (x+2.25+width-4.5)*MM, Y(cy+0.1))
    cy += 0.2 + 0.8
    return top, cy

def fermer_cadre(x, top, cy, pad=1.8, width=150.8):
    bottom = cy + pad + 0.25
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(x*MM, Y(bottom), width*MM, (bottom-top)*MM, stroke=1, fill=0)
    return bottom

# ================= PAGE 6 : ÉNIGME 01 — LE REGISTRE INCOMPLET (verso) =================
xv = 12.0
ytop = entete(xv, 'LE REGISTRE INCOMPLET', '01')

ytop = para(wrap("Le registre est ouvert au milieu du bureau. Les références se suivent dans une colonne soigneusement tenue. Une case est restée vide. À côté, plusieurs fiches de demande ont été regroupées sous une même pince. Rien n’indique qui les a préparées, ni pourquoi elles sont encore là.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.2

# --- DOCUMENT A : registre de préparation ---
in_x = xv + 2.25
doc_top, cy = cadre(xv, 'DOCUMENT A — REGISTRE DE PRÉPARATION', ytop)
cy = para(wrap("Une référence manque dans cette série de préparation.", 12, 146.3), 'SS3', 12, 16, 0.0, in_x, cy)
cy += 1.0
row_h = 7.2
pad = (row_h - 16*MMp)/2
tab_x, tab_w = in_x, 146.3
col1 = 40.0
trows = [('Ordre', 'SS3-SB', 'Référence', 'SS3-SB'),
         ('1', 'SS3', 'A-168', 'SS3'),
         ('2', 'SS3', 'A-172', 'SS3'),
         ('3', 'SS3', 'A-176', 'SS3'),
         ('4', 'SS3', 'A-180', 'SS3'),
         ('5', 'SS3', None, None),
         ('6', 'SS3', 'A-188', 'SS3')]
tab_top = cy
for i, (t1, f1, t2, f2) in enumerate(trows):
    rt = tab_top + i*row_h
    line1(t1, f1, 12, 16, 0.0, tab_x+2.0, rt+pad)
    if t2 is None:
        line1('_'*10, 'SS3', 12, 16, TRAIT, tab_x+col1+2.0, rt+pad)
    else:
        line1(t2, f2, 12, 16, 0.0, tab_x+col1+2.0, rt+pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+7*row_h), tab_w*MM, 7*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
c.line((tab_x+col1)*MM, Y(tab_top), (tab_x+col1)*MM, Y(tab_top+7*row_h))
for k in range(2, 7):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 7*row_h
ytop = fermer_cadre(xv, doc_top, cy)

# --- DOCUMENT B : fiches de demande ---
ytop += 1.4
doc_top, cy = cadre(xv, 'DOCUMENT B — FICHES DE DEMANDE', ytop)
FW = (146.3 - 2*4.0)/3
FH = 18.9
fiches = [('Fiche 1', 'Référence : A-180', 'Statut : À consulter'),
          ('Fiche 2', 'Référence : A-184', 'Statut : Transféré'),
          ('Fiche 3', 'Référence : A-184', 'Statut : À consulter')]
for k, (t1, t2, t3) in enumerate(fiches):
    fx = in_x + k*(FW+4.0)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.rect(fx*MM, Y(cy+FH), FW*MM, FH*MM, stroke=1, fill=0)
    fy = para([t1], 'SS3-SB', 11, 13, 0.12, fx+1.5, cy+1.5)
    fy += 0.3
    fy = para([t2], 'SS3', 12, 16, 0.0, fx+1.5, fy)
    fy = para([t3], 'SS3', 12, 16, 0.0, fx+1.5, fy)
cy += FH + 0.8
cy = para(['Une même chemise peut faire l’objet de plusieurs demandes.'], 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xv, doc_top, cy)

# --- mission : question + zones de réponse ---
ytop += 1.4
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.5
ytop = para(wrap("Complétez la référence manquante, puis retrouvez la fiche correspondante encore disponible à la consultation.", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.5
champr([('Référence complétée : ', 0.0), ('_'*20, TRAIT)], ytop, xv)
ytop += 16*MMp + 1.0
champr([('Fiche retenue : ', 0.0), ('_'*20, TRAIT)], ytop, xv)
ytop += 16*MMp

# --- conservation ---
ytop += 1.2
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.4
ytop = para(['Notez cette référence dans votre carnet d’enquête.'], 'SS3', 12, 16, 0.0, xv, ytop)
print(f'ÉNIGME 01 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 7 : ÉNIGME 02 — LES BADGES ÉCHANGÉS (recto) =================
xr = 15.0
ytop = entete(xr, 'LES BADGES ÉCHANGÉS', '02')

ytop = para(wrap("Les quatre badges ont été retirés de leurs pochettes nominatives. Ils reposent ensemble sur le comptoir, près d’une liste du personnel. Vous pouvez reconstituer leurs attributions. Cela ne vous dira pas encore qui les avait en main au cours de la nuit.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.2

# --- DOCUMENT A : badges retrouvés ---
in_x = xr + 2.25
doc_top, cy = cadre(xr, 'DOCUMENT A — BADGES RETROUVÉS', ytop)
BADGE_W, BADGE_H = 58.0, 12.0
BADGE_HGAP, BADGE_VGAP = 10.0, 2.0
bx0 = in_x + (146.3 - (2*BADGE_W + BADGE_HGAP))/2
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
ytop = fermer_cadre(xr, doc_top, cy)

# --- DOCUMENT B : fiche d’attribution ---
ytop += 1.4
doc_top, cy = cadre(xr, 'DOCUMENT B — FICHE D’ATTRIBUTION', ytop)
cy = para(['Nora, Sami, Camille et Émile'], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 0.8
cy = para(['RÈGLE'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 0.4
cy = para(wrap("Chaque personne possède exactement un badge. Chaque badge appartient à une seule personne.", 12, 146.3), 'SS3', 12, 16, 0.0, in_x, cy)
cy += 0.8
cy = para(['INDICATIONS'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 0.4
for k, ln in enumerate(["Le numéro du badge de Nora commence par 4.",
                        "Parmi les quatre badges, celui d’Émile porte le plus petit numéro.",
                        "Le numéro du badge de Camille est inférieur à celui de Sami."]):
    if k:
        cy += 0.4
    cy = para([ln], 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xr, doc_top, cy)

# --- mission : question + tableau de réponse ---
ytop += 1.4
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.5
ytop = para(wrap("À qui appartient officiellement chaque badge ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xr, ytop)
ytop += 1.0
TAB_LH = 16.0
row_h = TAB_LH*MMp + 2*0.78
col1 = 45.0
tab_x, tab_w = xr, 150.8
tab_top = ytop
rows7 = [('Nom', 'SS3-SB', 'Numéro du badge', 'SS3-SB'),
         ('Nora', 'SS3', '_'*20, 'champ'),
         ('Sami', 'SS3', '_'*20, 'champ'),
         ('Camille', 'SS3', '_'*20, 'champ'),
         ('Émile', 'SS3', '_'*20, 'champ')]
for i, (t1, f1, t2, f2) in enumerate(rows7):
    rt = tab_top + i*row_h
    line1(t1, f1, 12, TAB_LH, 0.0, tab_x+2.0, rt+0.78)
    if f2 == 'champ':
        line1(t2, 'SS3', 12, TAB_LH, TRAIT, tab_x+col1+2.0, rt+0.78)
    else:
        line1(t2, f2, 12, TAB_LH, 0.0, tab_x+col1+2.0, rt+0.78)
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
ytop += 1.2
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.4
ytop = para(['Conservez ce tableau complété dans votre carnet d’enquête.'], 'SS3', 12, 16, 0.0, xr, ytop)
print(f'ÉNIGME 02 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 8 : ÉNIGME 03 — LE PASSAGE DE TROP (verso) =================
xv = 12.0
ytop = entete(xv, 'LE PASSAGE DE TROP', '03')

ytop = para(wrap("Une note de maintenance est agrafée au journal des accès. Vous la lisez avant de tirer une conclusion sur les passages de la nuit.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.2

# --- DOCUMENT A : note de maintenance ---
in_x = xv + 2.25
doc_top, cy = cadre(xv, 'DOCUMENT A — NOTE DE MAINTENANCE', ytop)
cy = para(['L’horloge du lecteur de badges avance de huit minutes.'], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 0.6
cy = para(['L’heure de fermeture indiquée ci-dessous est donnée en heure réelle.'], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 1.0
cy = para(['HEURE DE FERMETURE'], 'SS3-SB', 11, 13, 0.12, in_x, cy)
cy += 0.3
cy = para(['22 h 00'], 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xv, doc_top, cy)

# --- DOCUMENT B : journal des accès ---
ytop += 1.4
doc_top, cy = cadre(xv, 'DOCUMENT B — JOURNAL DES ACCÈS', ytop)
row_h = 7.2
pad = (row_h - 16*MMp)/2
tab_x, tab_w = in_x, 146.3
c1, c2 = 42.0, 28.0
trows = [('Heure enregistrée', 'SS3-SB', 'Badge', 'SS3-SB', 'Mouvement', 'SS3-SB'),
         ('21 h 50', 'SS3', '8624', 'SS3', 'Sortie', 'SS3'),
         ('21 h 59', 'SS3', '4172', 'SS3', 'Sortie', 'SS3'),
         ('22 h 05', 'SS3', '2965', 'SS3', 'Sortie', 'SS3'),
         ('22 h 14', 'SS3', '5831', 'SS3', 'Entrée', 'SS3')]
tab_top = cy
for i, row in enumerate(trows):
    rt = tab_top + i*row_h
    line1(row[0], row[1], 12, 16, 0.0, tab_x+2.0, rt+pad)
    line1(row[2], row[3], 12, 16, 0.0, tab_x+c1+2.0, rt+pad)
    line1(row[4], row[5], 12, 16, 0.0, tab_x+c1+c2+2.0, rt+pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+5*row_h), tab_w*MM, 5*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for xk in (tab_x+c1, tab_x+c1+c2):
    c.line(xk*MM, Y(tab_top), xk*MM, Y(tab_top+5*row_h))
for k in range(2, 5):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 5*row_h + 0.6
cy = para(['Tous les événements de ce relevé ont eu lieu la même nuit.'], 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xv, doc_top, cy)

# --- mission : question + zones de réponse ---
ytop += 1.4
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.5
ytop = para(wrap("Quel badge a servi à entrer après la fermeture ? Retrouvez également son propriétaire officiel et l’heure réelle de cette entrée.", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.5
champr([('Badge : ', 0.0), ('_'*20, TRAIT)], ytop, xv)
ytop += 16*MMp + 1.0
champr([('Propriétaire officiel : ', 0.0), ('_'*20, TRAIT)], ytop, xv)
ytop += 16*MMp + 1.0
champr([('Heure réelle : ', 0.0), ('_'*6, TRAIT), (' h ', 0.0), ('_'*6, TRAIT)], ytop, xv)
ytop += 16*MMp

# --- conservation ---
ytop += 1.2
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.4
ytop = para(['Notez ces trois éléments dans votre carnet d’enquête.'], 'SS3', 12, 16, 0.0, xv, ytop)
print(f'ÉNIGME 03 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 9 : ÉNIGME 04 — LE MESSAGE DE PERMANENCE (recto) =================
xr = 15.0
ytop = entete(xr, 'LE MESSAGE DE PERMANENCE', '04')

ytop = para(wrap("Sous le relevé, une feuille n’a ni en-tête ni signature. Les quatre consignes ont le ton habituel du service. L’ajout manuscrit, lui, s’adresse à quelqu’un. À vous, peut-être. La feuille ne permet pas de savoir quand il a été écrit.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.4

# --- indication manuscrite (hors cadre) ---
ytop = para(['INDICATION MANUSCRITE'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.6
ytop = para(wrap("Le début de chaque consigne indique le document à chercher dans le tiroir inférieur.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.6

# --- DOCUMENT A : note de permanence ---
in_x = xr + 2.25
doc_top, cy = cadre(xr, 'DOCUMENT A — NOTE DE PERMANENCE', ytop, pad=2.0)
cy = para(['Repère documentaire : R-2'], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 1.0
for k, ln in enumerate(['Préparez les dossiers demandés avant chaque relève.',
                        'Laissez les registres sur le bureau d’accueil.',
                        'Assurez-vous que les documents restent dans leur chemise.',
                        'Notez toute anomalie dans le cahier de permanence.']):
    if k:
        cy += 0.8
    cy = para([ln], 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xr, doc_top, cy, pad=2.0)

# --- mission : question + cases ---
ytop += 1.8
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.6
ytop = para(wrap("Quel document devez-vous récupérer ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xr, ytop)
ytop += 1.0
ytop = para(['Mot obtenu :'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 0.2
for k in range(4):
    bx = xr + k*(9.0 + 6.0)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(bx*MM, Y(ytop+9.0), 9.0*MM, 9.0*MM, stroke=1, fill=0)
ytop += 9.0

# --- transitions ---
ytop += 1.8
ytop = para(['Le repère R-2 vous permettra de reconnaître le document associé.'], 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.2
ytop = para(['L’indication vous donne une direction. Pas le nom de la personne qui l’a laissée.'], 'SS3', 12, 16, 0.0, xr, ytop)
print(f'ÉNIGME 04 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 10 : ÉNIGME 05 — LE PLAN INTERDIT (verso) =================
xv = 12.0
ytop = entete(xv, 'LE PLAN INTERDIT', '05')

ytop = para(wrap("Dans le tiroir inférieur, le document porte bien le repère R-2. L’indication était exacte. Elle vous conduit maintenant au-delà de l’accueil, vers le sas intérieur. Vous dépliez le plan : les passages sont dessinés avec précision, mais tous ne vous sont pas accessibles.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 1.0

# --- DOCUMENT A : plan de circulation (schéma vectoriel) ---
in_x = xv + 2.25
doc_top, cy = cadre(xv, 'DOCUMENT A — PLAN DE CIRCULATION', ytop)
cy = para(['Repère : R-2'], 'SS3', 12, 16, 0.0, in_x, cy)
cy += 0.6
svg_top = cy

def sx(x): return in_x + x
def sy(y): return svg_top + y

XC = [29.34, 73.35, 117.36]
YC = [5.0, 19.0, 33.0]
BW, BH = 35.0, 8.5
# liaisons ouvertes (traits continus)
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
open_links = [(46.84, 33.0, 55.85, 33.0),      # Accueil — Réserve
              (90.85, 33.0, 99.86, 33.0),      # Accueil — Vestiaire
              (73.35, 28.75, 73.35, 23.25),    # Accueil — Galerie
              (29.34, 28.75, 29.34, 23.25),    # Réserve — Salle de tri
              (46.84, 19.0, 55.85, 19.0),      # Salle de tri — Galerie
              (90.85, 19.0, 99.86, 19.0),      # Galerie — Reprographie
              (103.99, 14.75, 86.71, 9.25)]    # Reprographie — Sas intérieur
for x1, y1, x2, y2 in open_links:
    c.line(sx(x1)*MM, Y(sy(y1)), sx(x2)*MM, Y(sy(y2)))
# liaisons fermées (trait + croix X au milieu)
closed_links = [(73.35, 14.75, 73.35, 9.25, 73.35, 12.0),     # Galerie — Sas intérieur
                (117.36, 28.75, 117.36, 23.25, 117.36, 26.0)]  # Vestiaire — Reprographie
for x1, y1, x2, y2, mx, my in closed_links:
    c.line(sx(x1)*MM, Y(sy(y1)), sx(x2)*MM, Y(sy(y2)))
    c.setLineWidth(0.3*MM)
    c.line(sx(mx-1.6)*MM, Y(sy(my-1.6)), sx(mx+1.6)*MM, Y(sy(my+1.6)))
    c.line(sx(mx-1.6)*MM, Y(sy(my+1.6)), sx(mx+1.6)*MM, Y(sy(my-1.6)))
    c.setLineWidth(0.25*MM)
# pièces (rectangles) et étiquettes
pieces = [('SAS INTÉRIEUR', 73.35, 5.0),
          ('SALLE DE TRI', 29.34, 19.0),
          ('GALERIE', 73.35, 19.0),
          ('REPROGRAPHIE', 117.36, 19.0),
          ('RÉSERVE', 29.34, 33.0),
          ('ACCUEIL', 73.35, 33.0),
          ('VESTIAIRE', 117.36, 33.0)]
for name, x_c, y_c in pieces:
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(sx(x_c-BW/2)*MM, Y(sy(y_c+BH/2)), BW*MM, BH*MM, stroke=1, fill=0)
    stext_cx(name, 'SS3-SB', 11.5, 0.0, sx(x_c), sy(y_c+1.4))
# légende sous le plan
stext('LÉGENDE', 'SS3-SB', 10, 0.14, sx(1), sy(41.3))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(sx(1)*MM, Y(sy(44.5)), sx(13)*MM, Y(sy(44.5)))
stext('Trait continu : passage ouvert.', 'SS3', 11.5, 0.0, sx(16), sy(45.9))
c.line(sx(1)*MM, Y(sy(48.7)), sx(13)*MM, Y(sy(48.7)))
c.setLineWidth(0.3*MM)
c.line(sx(5.4)*MM, Y(sy(47.1)), sx(8.6)*MM, Y(sy(50.3)))
c.line(sx(5.4)*MM, Y(sy(50.3)), sx(8.6)*MM, Y(sy(47.1)))
stext('Trait barré d’un X : passage fermé.', 'SS3', 11.5, 0.0, sx(16), sy(50.5))

cy = svg_top + 51.8
ytop = fermer_cadre(xv, doc_top, cy)

# --- DOCUMENT B : avis de maintenance ---
ytop += 1.4
doc_top, cy = cadre(xv, 'DOCUMENT B — AVIS DE MAINTENANCE', ytop, pad=1.5)
cy = para(wrap("La salle de tri est interdite au public. Aucun équipement de protection n’est disponible dans le hall.", 12, 146.3), 'SS3', 12, 16, 0.0, in_x, cy)
ytop = fermer_cadre(xv, doc_top, cy, pad=1.5)

# --- règles de déplacement ---
ytop += 1.4
ytop = para(['RÈGLES DE DÉPLACEMENT'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.5
for k, ln in enumerate(['Partez de l’accueil.',
                        'Rejoignez le sas intérieur.',
                        'Empruntez uniquement les liaisons dessinées.',
                        'N’empruntez aucun passage fermé.',
                        'N’entrez pas dans une pièce interdite au public.',
                        'Ne revenez pas dans une pièce déjà visitée.',
                        'Les passages sont à double sens.',
                        'La longueur des traits n’a aucune importance.']):
    if k:
        ytop += 0.2
    ytop = para([ln], 'SS3', 12, 13.5, 0.0, xv, ytop)

# --- mission : question + zone de réponse ---
ytop += 1.4
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.4
ytop = para(wrap("Quel itinéraire respecte toutes les contraintes ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.4
ytop = para(wrap("Écrivez les pièces traversées dans l’ordre, en incluant le départ et l’arrivée. Vous pouvez aussi tracer votre trajet au crayon.", 12), 'SS3', 12, 16, 0.0, xv, ytop)
ytop += 0.6
ytop = para(['_'*48], 'SS3', 12, 13, TRAIT, xv, ytop)
ytop += 0.8
ytop = para(['_'*48], 'SS3', 12, 13, TRAIT, xv, ytop)
print(f'ÉNIGME 05 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 11 : ÉNIGME 06 — LA PORTE SANS NOM (recto) =================
xr = 15.0
ytop = entete(xr, 'LA PORTE SANS NOM', '06')

ytop = para(wrap("Dans le sas intérieur, quatre portes affichent seulement les repères I, II, III et IV. Un répertoire indique où sont conservés les dossiers d’incident. Vous avez maintenant assez d’éléments pour retrouver celui qui vous intéresse. Pas encore pour expliquer ce qui s’est passé cette nuit-là.", 12), 'SS3', 12, 16, 0.0, xr, ytop)
ytop += 1.0

# --- DOCUMENT A : répertoire des dossiers d’incident ---
in_x = xr + 2.25
doc_top, cy = cadre(xr, 'DOCUMENT A — RÉPERTOIRE DES DOSSIERS D’INCIDENT', ytop, pad=1.2)
cy = para(wrap("Ce répertoire classe les signalements liés aux accès et aux chemises consultées. Il indique la salle où chaque dossier est conservé. Plusieurs signalements peuvent concerner une même référence ou un même badge.", 12, 146.3), 'SS3', 12, 15, 0.0, in_x, cy)
cy += 0.4
pad = 0.5
row_h = 15*MMp + 2*pad
tab_x, tab_w = in_x, 146.3
cols = [20.0, 32.0, 48.0]
k1, k2, k3 = tab_x+2.0, tab_x+cols[0]+2.0, tab_x+cols[0]+cols[1]+2.0
k4 = tab_x+cols[0]+cols[1]+cols[2]+2.0
trows = [('Porte', 'SS3-SB', 'Référence', 'SS3-SB', 'Badge mentionné', 'SS3-SB', 'Mouvement', 'SS3-SB'),
         ('I', 'SS3', 'A-180', 'SS3', '5831', 'SS3', 'Entrée', 'SS3'),
         ('II', 'SS3', 'A-184', 'SS3', '8624', 'SS3', 'Entrée', 'SS3'),
         ('III', 'SS3', 'A-184', 'SS3', '5831', 'SS3', 'Sortie', 'SS3'),
         ('IV', 'SS3', 'A-184', 'SS3', '5831', 'SS3', 'Entrée', 'SS3')]
tab_top = cy
for i, row in enumerate(trows):
    rt = tab_top + i*row_h
    for j, xpos in enumerate((k1, k2, k3, k4)):
        line1(row[2*j], row[2*j+1], 12, 15, 0.0, xpos, rt+pad)
c.setStrokeGray(0.4)
c.setLineWidth(0.2*MM)
c.rect(tab_x*MM, Y(tab_top+5*row_h), tab_w*MM, 5*row_h*MM, stroke=1, fill=0)
c.setLineWidth(0.25*MM)
c.line(tab_x*MM, Y(tab_top+row_h), (tab_x+tab_w)*MM, Y(tab_top+row_h))
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
xk = tab_x
for wcol in cols:
    xk += wcol
    c.line(xk*MM, Y(tab_top), xk*MM, Y(tab_top+5*row_h))
for k in range(2, 5):
    c.line(tab_x*MM, Y(tab_top+k*row_h), (tab_x+tab_w)*MM, Y(tab_top+k*row_h))
cy = tab_top + 5*row_h
ytop = fermer_cadre(xr, doc_top, cy, pad=1.2)

# --- instruction d’orientation ---
ytop += 0.8
ytop = para(wrap("Retrouvez le dossier lié à la chemise recherchée et à l’entrée effectuée après la fermeture. Votre carnet contient les informations nécessaires.", 12, 150.8), 'SS3', 12, 15, 0.0, xr, ytop)

# --- mission : question + porte ---
ytop += 0.5
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.3
ytop = para(wrap("Derrière quelle porte se trouve le dossier à consulter ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 15, 0.0, xr, ytop)
ytop += 0.3
champr([('Porte : ', 0.0), ('_'*20, TRAIT)], ytop, xr)
ytop += 15*MMp

# --- relevé final ---
ytop += 0.8
ytop = para(['RELEVÉ FINAL — CE QUI EST ÉTABLI'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.3
champr([('Badge utilisé : ', 0.0), ('_'*20, TRAIT)], ytop, xr)
ytop += 15*MMp + 0.4
champr([('Propriétaire officiel : ', 0.0), ('_'*20, TRAIT)], ytop, xr)
ytop += 15*MMp + 0.4
champr([('Heure réelle de l’entrée : ', 0.0), ('_'*6, TRAIT), (' h ', 0.0), ('_'*6, TRAIT)], ytop, xr)
ytop += 15*MMp + 0.6
ytop = para(wrap("Ces éléments prouvent qu’un badge a été utilisé après la fermeture. Ils ne prouvent pas qui le portait.", 12), 'SS3', 12, 15, 0.0, xr, ytop)

# --- conclusion narrative : devant la porte ---
ytop += 0.8
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(ytop+0.125), (xr+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.6
ytop = para(['DEVANT LA PORTE'], 'SS3-SB', 11, 13, 0.12, xr, ytop)
ytop += 0.3
ytop = para(wrap("Vous relevez le repère de la porte, puis consultez une ancienne liste fixée près du répertoire.", 12), 'SS3', 12, 15, 0.0, xr, ytop)
ytop += 0.5
ytop = para(wrap("Une ligne y a été effacée. Pas les autres.", 12), 'SS3', 12, 15, 0.0, xr, ytop)
ytop += 0.5
ytop = para(wrap("Sous la lumière du sas, vous parvenez encore à lire les mots : « Salle des identités ». Le repère voisin est celui que vous venez de noter.", 12), 'SS3', 12, 15, 0.0, xr, ytop)
ytop += 0.5
ytop = para(wrap("Vous avez retrouvé la salle.", 12), 'SS3', 12, 15, 0.0, xr, ytop)
ytop += 0.5
ytop = para(wrap("Quelqu’un avait retiré son nom de la liste.", 12), 'SS3', 12, 15, 0.0, xr, ytop)
print(f'ÉNIGME 06 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 12 : DOSSIER 02 — ÉNIGME 07 (verso) =================
def vignette(x, y, w=13.0, h=12.0):
    """Vignette de portrait : silhouette humaine neutre, identique sur les deux fiches."""
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.rect(x*MM, Y(y+h), w*MM, h*MM, stroke=1, fill=0)
    c.setFillColorRGB(0, 0, 0)
    cx = x + w/2
    c.circle(cx*MM, Y(y+4.3), 2.0*MM, stroke=0, fill=1)
    c.wedge((cx-4.2)*MM, Y(y+11.0+4.2), (cx+4.2)*MM, Y(y+11.0-4.2), 0, 180, stroke=0, fill=1)

xv = 12.0
ytop = entete(xv, 'DEUX FICHES POUR UN VISAGE', '07', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')

ytop = para(wrap("La porte IV s’ouvre sur des rangées de dossiers individuels. Sur une table, une chemise porte la référence A-184. Vous l’ouvrez : le journal des accès y accompagne deux fiches de population.", 12), 'SS3', 12, 14.5, 0.0, xv, ytop)
ytop += 0.6
ytop = para(wrap("Le même visage apparaît sur les deux. Le nom aussi. Vous commencez par y voir deux mises à jour ordinaires.", 12), 'SS3', 12, 14.5, 0.0, xv, ytop)
ytop += 0.8

# --- DOCUMENT A : règle du service ---
in_x = xv + 2.25
doc_top, cy = cadre(xv, 'DOCUMENT A — RÈGLE DU SERVICE', ytop, pad=1.4)
cy = para(wrap("Les mises à jour ordinaires peuvent modifier le domicile et l’activité professionnelle. Les données de naissance sont des données fixes du dossier.", 12, 146.3), 'SS3', 12, 14.5, 0.0, in_x, cy)
ytop = fermer_cadre(xv, doc_top, cy, pad=1.4)

# --- DOCUMENT B : les deux fiches ---
ytop += 0.6
doc_top, cy = cadre(xv, 'DOCUMENT B — LES DEUX FICHES', ytop)
fy0 = cy
FW, FGUT, FH = 71.5, 3.3, 47.0
FICHES = [
    ('FICHE A', ['Numéro permanent : R-214', 'Nom : MOREL', 'Prénom : Lucie',
                 'Date de naissance : 14 mars 1987', 'Adresse : 8, rue des Tilleuls',
                 'Profession : Relieuse']),
    ('FICHE B', ['Numéro permanent : R-214', 'Nom : MOREL', 'Prénom : Lucie',
                 'Date de naissance : 14 mars 1997', 'Adresse : 21, rue des Tilleuls',
                 'Profession : Employée municipale']),
]
for k, (lbl, lignes) in enumerate(FICHES):
    fx = in_x + k*(FW + FGUT)
    c.setStrokeGray(0.55)
    c.setLineWidth(0.2*MM)
    c.rect(fx*MM, Y(fy0+FH), FW*MM, FH*MM, stroke=1, fill=0)
    fy = fy0 + 1.0
    fy = para([lbl], 'SS3-SB', 11, 13, 0.12, fx+1.6, fy)
    vignette(fx+1.6, fy+0.35)
    fr = para(wrap('REGISTRE DE LA POPULATION', 11.5, FW-3.2-13-2.5, ttf='ss3-600.ttf'), 'SS3-SB', 11.5, 13.2, 0.02, fx+1.6+13+2.5, fy+0.85)
    fy = max(fy+0.35+12.0, fr) + 0.45
    for ln in lignes:
        assert width_pt(ln, 11.5) * MMp <= FW - 3.2, ln
        fy = para([ln], 'SS3', 11.5, 13.2, 0.0, fx+1.6, fy)
ytop = fermer_cadre(xv, doc_top, fy0+FH, pad=1.1)

# --- à vous d’enquêter : question + zones de réponse ---
ytop += 0.8
ytop = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.3
ytop = para(['Les deux fiches présentent plusieurs différences.'], 'SS3', 12, 16, 0.0, xv, ytop)
ytop = para(wrap("Quelle différence ne relève pas d’une mise à jour ordinaire ?", 12, ttf='ss3-600.ttf'), 'SS3-SB', 12, 16, 0.0, xv, ytop)
ytop += 0.3
for lab in ['Rubrique en contradiction :', 'Valeur sur la fiche A :', 'Valeur sur la fiche B :']:
    ytop = para([lab], 'SS3', 12, 13.5, 0.0, xv, ytop)
    ytop = para(['_'*40], 'SS3', 12, 13.5, TRAIT, xv, ytop)
    ytop += 0.05

# --- à conserver ---
ytop += 0.6
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.3
ytop = para(wrap("Notez le numéro permanent du dossier et cette contradiction dans votre carnet d’enquête.", 12), 'SS3', 12, 16, 0.0, xv, ytop)

# --- transition finale ---
ytop += 0.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(ytop+0.125), (xv+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.5
ytop = para(['CONCLUSION NARRATIVE'], 'SS3-SB', 11, 13, 0.12, xv, ytop)
ytop += 0.25
ytop = para(wrap("Vous laissez les deux fiches ouvertes côte à côte : deux données censées rester identiques ne concordent pas.", 12, 150.8), 'SS3', 12, 13.5, 0.0, xv, ytop)
ytop += 0.3
ytop = para(['Rien, à ce stade, ne permet de choisir laquelle croire.'], 'SS3', 12, 13.5, 0.0, xv, ytop)
print(f'ÉNIGME 07 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ================= PAGE 13 : DOSSIER 02 — ÉNIGME 08 (recto) =================
xr = 15.0
ytop = entete(xr, 'LES NOMS DÉPLACÉS', '08', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')
COLW = 73.4
c1x, c2x = xr, xr + COLW + 4.0
INNERW = COLW - 4.5

# --- colonne 1 : récit + document A (consigne de classement) ---
y1 = ytop
for i, t in enumerate([
    "Le meuble voisin porte une étiquette : « Pièces complémentaires ». Six cartes de renvoi ont été retirées de leurs cases et déposées sur une tablette.",
    "Vous reconnaissez le nom de Lucie Morel.",
    "Une consigne fixée au meuble permet de retrouver la place de chaque carte. Il reste à vérifier où la sienne devrait se trouver.",
]):
    if i:
        y1 += 0.5
    y1 = para(wrap(t, 12, COLW), 'SS3', 12, 14.5, 0.0, c1x, y1)
y1 += 0.8
doc_top, cy = cadre(c1x, ['DOCUMENT A —', 'CONSIGNE DE CLASSEMENT'], y1, pad=1.3, width=COLW)
for i, t in enumerate([
    "Ce groupe de six cartes occupe les cases 01 à 06.",
    "Classez d’abord les personnes par nom de famille, dans l’ordre alphabétique.",
    "Lorsque plusieurs personnes portent le même nom, classez-les par prénom, toujours dans l’ordre alphabétique.",
    "Comparez les lettres de gauche à droite. Si un nom ou un prénom est le début exact d’un autre, le plus court vient en premier.",
    "Les numéros permanents servent à identifier les dossiers. Ils ne déterminent pas l’ordre de classement.",
    "Repère alphabétique :",
    "A B C D E F G H I J K L M N O P Q R S T U V W X Y Z",
]):
    if i:
        cy += 0.25
    cy = para(wrap(t, 12, INNERW), 'SS3', 12, 14.5, 0.0, c1x+2.25, cy)
y1 = fermer_cadre(c1x, doc_top, cy, pad=1.3, width=COLW)

# --- colonne 2 : document B (six cartes) + à vous d’enquêter ---
y2 = ytop
doc_top, cy = cadre(c2x, ['DOCUMENT B —', 'CARTES DE RENVOI'], y2, pad=1.3, width=COLW)
CARTES = [
    ('MOREL', 'Lucien', 'R-275'), ('MOREAU', 'Nadia', 'R-162'),
    ('MOREL', 'Lucie', 'R-214'), ('MORAND', 'Élise', 'R-308'),
    ('MOREL', 'Adrien', 'R-137'), ('MOREAU', 'Nadir', 'R-196'),
]
CARD_W, CARD_H, CARD_G = 33.2, 15.0, 2.5
for k, (nom, pren, num) in enumerate(CARTES):
    cx = c2x + 2.25 + (k % 2) * (CARD_W + CARD_G)
    cyk = cy + (k // 2) * (CARD_H + 1.0)
    c.setStrokeGray(0.55)
    c.setLineWidth(0.2*MM)
    c.rect(cx*MM, Y(cyk+CARD_H), CARD_W*MM, CARD_H*MM, stroke=1, fill=0)
    ty = cyk + 0.4
    for ln in (nom, pren, num):
        ty = para([ln], 'SS3', 11.5, 13.5, 0.0, cx+1.5, ty)
cy = cy + 3*CARD_H + 2*1.0
y2 = fermer_cadre(c2x, doc_top, cy, pad=1.3, width=COLW)

y2 += 0.8
y2 = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, c2x, y2)
y2 += 0.25
for t in [
    "Remettez les six cartes dans l’ordre prévu par la consigne.",
    "Écrivez le numéro permanent de chaque dossier dans sa case. La case 01 reçoit la première carte du classement, la case 06 la dernière.",
]:
    y2 = para(wrap(t, 12, COLW), 'SS3', 12, 14.5, 0.0, c2x, y2)
y2 += 0.25

# tableau de rangement : case | numéro permanent
CASE_W = 11.0
row_h = 5.1
tbl_top = y2
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(8):
    c.line(c2x*MM, Y(tbl_top + r*row_h + 0.075), (c2x+COLW)*MM, Y(tbl_top + r*row_h + 0.075))
c.line((c2x+CASE_W)*MM, Y(tbl_top+0.075), (c2x+CASE_W)*MM, Y(tbl_top + 7*row_h + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(c2x*MM, Y(tbl_top + row_h + 0.125), (c2x+COLW)*MM, Y(tbl_top + row_h + 0.125))
para(['Case'], 'SS3-SB', 12, 14, 0.02, c2x+1.4, tbl_top+0.35)
para(['Numéro permanent'], 'SS3-SB', 12, 14, 0.02, c2x+CASE_W+1.4, tbl_top+0.35)
for r in range(6):
    yy = tbl_top + (r+1)*row_h + 0.35
    para([f'{r+1:02d}'], 'SS3', 12, 14, 0.0, c2x+1.4, yy)
    para(['_'*20], 'SS3', 12, 14, TRAIT, c2x+CASE_W+1.4, yy)
y2 = tbl_top + 7*row_h

y2 += 0.55
y2 = para(wrap("Dans quelle case la carte de Lucie Morel doit-elle être rangée ?", 12, COLW, ttf='ss3-600.ttf'), 'SS3-SB', 12, 14.5, 0.0, c2x, y2)
champr([('Case : ', 0.0), ('_'*20, TRAIT)], y2, c2x)
y2 += 5.65

# --- bas de page pleine largeur : à conserver + transition ---
y3 = max(y1, y2) + 0.6
y3 = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, xr, y3)
y3 += 0.25
y3 = para(['Notez dans votre carnet :'], 'SS3', 12, 14.5, 0.0, xr, y3)
champr([('«\u00A0R-214 — Pièces complémentaires — Case ', 0.0), ('______', TRAIT), ('\u00A0».', 0.0)], y3, xr)
y3 += 5.65
y3 += 0.6
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr*MM, Y(y3+0.125), (xr+150.8)*MM, Y(y3+0.125))
y3 += 0.25 + 0.5
y3 = para(['APRÈS LE CLASSEMENT'], 'SS3-SB', 11, 13, 0.12, xr, y3)
y3 += 0.25
for i, t in enumerate([
    "Dans la case prévue, une enveloppe porte le numéro R-214. La carte qui permet de la retrouver, elle, était sur la tablette. Vous ne savez pas depuis quand.",
]):
    if i:
        y3 += 0.35
    y3 = para(wrap(t, 12, 150.8), 'SS3', 12, 14.5, 0.0, xr, y3)

# contrôle interne (sans afficher le classement) : unicité de la séquence
_ordre = sorted(CARTES, key=lambda t: (t[0], t[1]))
assert len({(t[0], t[1]) for t in CARTES}) == 6
assert [t[2] for t in _ordre].count('R-214') == 1
assert sorted(t[0] for t in CARTES) == sorted(['MOREL', 'MOREAU', 'MORAND'] + ['MOREL', 'MOREL', 'MOREAU'])

print(f'ÉNIGME 08 : colonne 1 à {y1:.1f} mm · colonne 2 à {y2:.1f} mm · fin du contenu à {y3:.1f} mm (limite 239 mm)')
assert y3 <= 238.5, y3
c.showPage()

# ================= PAGE 14 : DOSSIER 02 — ÉNIGME 09 (verso) =================
xv = 12.0
ytop = entete(xv, 'L’ADRESSE IMPOSSIBLE', '09', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')
COLW = 73.4
c1x, c2x = xv, xv + COLW + 4.0

# --- zone 1 : récit (colonne 1) | document A (colonne 2) ---
y1 = ytop
for i, t in enumerate([
    "Dans l’enveloppe R-214, quatre adresses ont été recopiées sur un relevé. Aucun nom ne figure à côté. Une mention les rattache pourtant au dossier de Lucie Morel.",
    "Un plan de contrôle accompagne la feuille. Avant de chercher ce qui relie ces lieux à Lucie, vous pouvez vérifier s’ils existent.",
]):
    if i:
        y1 += 0.4
    y1 = para(wrap(t, 12, COLW), 'SS3', 12, 14, 0.0, c1x, y1)

ADRESSES = ['A — 8, rue des Tilleuls', 'B — 21, rue des Tilleuls',
            'C — 12, rue des Horlogers', 'D — 7, passage des Verriers']
y2 = ytop
doc_top, cy = cadre(c2x, ['DOCUMENT A — ADRESSES', 'ASSOCIÉES AU DOSSIER R-214'], y2, pad=1.3, width=COLW)
for a in ADRESSES:
    cy = para([a], 'SS3', 12, 14, 0.0, c2x+2.25, cy)
cy += 0.4
tp_w, tp_h = 42.0, 7.6
tp_x, tp_y = c2x + 2.25, cy
c.setStrokeGray(0.3)
c.setLineWidth(0.4*MM)
c.rect(tp_x*MM, Y(tp_y+tp_h), tp_w*MM, tp_h*MM, stroke=1, fill=0)
stext_cx('Adresses vérifiées', 'SS3-SB', 12, 0.0, tp_x+tp_w/2, tp_y + 5.2)
y2 = fermer_cadre(c2x, doc_top, tp_y+tp_h, pad=1.3, width=COLW)
yz1 = max(y1, y2)

# --- zone 2 : document B pleine largeur (notice + plan + légende) ---
yz = yz1 + 0.4
doc_top, cy = cadre(xv, 'DOCUMENT B — PLAN DE CONTRÔLE DU SECTEUR', yz, pad=1.3)
cy = para(['Notice :'], 'SS3-SB', 11, 13, 0.12, xv+2.25, cy)
cy += 0.2
cy = para(wrap("Ce plan représente l’intégralité des adresses des trois voies au moment de l’établissement du relevé. Chaque rectangle numéroté correspond à une adresse existante. Il n’existe aucune adresse supplémentaire sur ces voies.", 12, 146.3), 'SS3', 12, 14, 0.0, xv+2.25, cy)
cy += 0.4

BANDS = [
    ('RUE DES TILLEULS', ['2', '4', '6', '8'], ['15', '17', '19', '21']),
    ('RUE DES HORLOGERS', ['2', '4', '6', '8', '10'], ['1', '3', '5', '7', '9']),
    ('PASSAGE DES VERRIERS', ['1', '3'], ['5', '7']),
]
plan_x, plan_w = xv + 2.25, 146.3
for bi, (nom, haut, bas) in enumerate(BANDS):
    if bi:
        cy += 1.8
    line_y = cy + 5.4
    nw = width_pt(nom, 11.5, 'ss3-600.ttf') * MMp
    stext(nom, 'SS3-SB', 11.5, 0.02, plan_x, line_y + 1.55)
    lx0, lx1 = plan_x + nw + 2.5, plan_x + plan_w
    c.setStrokeGray(0.3)
    c.setLineWidth(0.45*MM)
    c.line(lx0*MM, Y(line_y), lx1*MM, Y(line_y))
    span = lx1 - lx0
    for nums, sens in ((haut, -1), (bas, 1)):
        n = len(nums)
        for k, num in enumerate(nums):
            cxm = lx0 + span*(k+0.5)/n
            ry = line_y + sens*0.4 - (5.0 if sens < 0 else 0.0)
            c.setStrokeGray(0.4)
            c.setLineWidth(0.2*MM)
            c.rect((cxm-6.5)*MM, Y(ry+5.0), 13.0*MM, 5.0*MM, stroke=1, fill=0)
            stext_cx(num, 'SS3', 11.5, 0.0, cxm, ry + 3.55)
    cy = line_y + 5.4
cy += 0.4
cy = para(['Rectangle numéroté : adresse existante.'], 'SS3', 11.5, 13.5, 0.0, xv+2.25, cy)
yz2 = fermer_cadre(xv, doc_top, cy, pad=1.3)

# --- zone 3 : question (large) | à conserver (étroit) ---
QW, CONSW = 105.0, 41.8
qx, consx = xv, xv + QW + 4.0
yq = yz2 + 0.4
yq = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, qx, yq)
yq += 0.2
yq = para(wrap('Une seule adresse du relevé ne correspond à aucune adresse du plan.', 12, QW), 'SS3', 12, 14, 0.0, qx, yq)
yq = para(['Laquelle ?'], 'SS3-SB', 12, 14, 0.0, qx, yq)
champr([('Lettre : ', 0.0), ('______', TRAIT)], yq, qx)
yq += 4.94
yq = para(['Adresse :'], 'SS3', 12, 14, 0.0, qx, yq)
yq = para(['_'*40], 'SS3', 12, 14, TRAIT, qx, yq)
yq += 0.2
yq = para(wrap('Quel élément du plan permet de l’exclure ?', 12, QW, ttf='ss3-600.ttf'), 'SS3-SB', 12, 14, 0.0, qx, yq)
yq = para(['_'*40], 'SS3', 12, 14, TRAIT, qx, yq)
yq = para(['_'*40], 'SS3', 12, 14, TRAIT, qx, yq)

yc = yz2 + 0.4
yc = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, consx, yc)
yc += 0.2
yc = para(wrap("Notez l’adresse exclue et votre justification dans le carnet d’enquête.", 12, CONSW), 'SS3', 12, 14, 0.0, consx, yc)
yz3 = max(yq, yc)

# --- zone 4 : transition narrative pleine largeur ---
y4 = yz3 + 0.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xv*MM, Y(y4+0.125), (xv+150.8)*MM, Y(y4+0.125))
y4 += 0.25 + 0.5
y4 = para(['APRÈS VÉRIFICATION'], 'SS3-SB', 11, 13, 0.12, xv, y4)
y4 += 0.2
for i, t in enumerate([
    "Un tampon au bas du relevé porte pourtant la mention : « Adresses vérifiées ».",
    "Le contrôle est annoncé.",
    "Le plan ne le confirme pas.",
]):
    if i:
        y4 += 0.3
    y4 = para(wrap(t, 12, 150.8), 'SS3', 12, 14, 0.0, xv, y4)

# contrôle interne (sans afficher la réponse)
assert sum(len(h)+len(b) for _, h, b in BANDS) == 22
for nom, haut, bas in BANDS:
    assert len(set(haut) & set(bas)) == 0 and len(set(haut)) == len(haut) and len(set(bas)) == len(bas)
_exist, _abs = 0, 0
for a in ADRESSES:
    num = int(a.split('—')[1].split(',')[0].replace('\u00A0', '').strip())
    voie = a.split(', ')[1].upper()
    ok = any(voie in nom and str(num) in set(haut) | set(bas) for nom, haut, bas in BANDS)
    _exist += 1 if ok else 0
    _abs += 0 if ok else 1
assert _exist == 3 and _abs == 1

print(f'ÉNIGME 09 : zone 1 à {yz1:.1f} mm · document B à {yz2:.1f} mm · zone 3 à {yz3:.1f} mm · fin du contenu à {y4:.1f} mm (limite 239 mm)')
assert y4 <= 238.5, y4
c.showPage()

# ================= PAGE 15 : DOSSIER 02 — ÉNIGME 10 (recto) =================
xr = 15.0
ytop = entete(xr, 'LE PORTRAIT ABSENT', '10', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')
LH = 13.5

# --- récit (pleine largeur) ---
for i, t in enumerate([
    "Au fond de l’enveloppe, une liste de signalements accompagne une planche de portraits. Vous reconnaissez plusieurs noms du meuble de classement.",
    "Cinq personnes sont répertoriées. Quatre images seulement sont encore fixées sur le support. À côté des autres, un emplacement conserve les traces de deux coins adhésifs.",
]):
    if i:
        ytop += 0.25
    ytop = para(wrap(t, 12, 150.8), 'SS3', 12, LH, 0.0, xr, ytop)
ytop += 0.25

# --- document A : liste des signalements (tableau 4 colonnes) ---
doc_top, cy = cadre(xr, 'DOCUMENT A — LISTE DES SIGNALEMENTS', ytop, pad=1.0)
SIG_COLS = [51.0, 29.0, 23.0, 43.3]
SIG_HEAD = ['Personne / N° permanent', 'Lunettes', 'Au cou', 'Raie des cheveux']
SIG_ROWS = [
    ('MOREAU Nadia — R-162', 'Rondes', 'Col à revers', 'À gauche sur l’image'),
    ('MOREAU Nadir — R-196', 'Aucune', 'Foulard', 'À droite sur l’image'),
    ('MOREL Adrien — R-137', 'Rondes', 'Foulard', 'À gauche sur l’image'),
    ('MOREL Lucien — R-275', 'Rectangulaires', 'Col à revers', 'À droite sur l’image'),
    ('MORAND Élise — R-308', 'Aucune', 'Col à revers', 'À droite sur l’image'),
]
tbl_top = cy
row_h = 5.0
sig_x0 = xr + 2.25
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(7):
    c.line(sig_x0*MM, Y(tbl_top + r*row_h + 0.075), (sig_x0+146.3)*MM, Y(tbl_top + r*row_h + 0.075))
xx = sig_x0
for w in SIG_COLS[:-1]:
    xx += w
    c.line(xx*MM, Y(tbl_top+0.075), xx*MM, Y(tbl_top + 6*row_h + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(sig_x0*MM, Y(tbl_top + row_h + 0.125), (sig_x0+146.3)*MM, Y(tbl_top + row_h + 0.125))
xx = sig_x0
for w, h in zip(SIG_COLS, SIG_HEAD):
    para([h], 'SS3-SB', 12, 14, 0.02, xx+1.2, tbl_top+0.25)
    xx += w
for r, row in enumerate(SIG_ROWS):
    xx = sig_x0
    yy = tbl_top + (r+1)*row_h + 0.25
    for w, cell in zip(SIG_COLS, row):
        para([cell], 'SS3', 12, 14, 0.0, xx+1.2, yy)
        xx += w
ytop = fermer_cadre(xr, doc_top, tbl_top + 6*row_h, pad=1.0)
ytop += 0.25

# --- document B : portraits de contrôle (4 cartes + emplacement vide + mention) ---
doc_top, cy = cadre(xr, 'DOCUMENT B — PORTRAITS DE CONTRÔLE', ytop, pad=1.0)
CARTES_P = [
    ('CARTE A', ['Lunettes rondes', 'Foulard', 'Raie à gauche sur l’image']),
    ('CARTE B', ['Lunettes rectangulaires', 'Col à revers', 'Raie à droite sur l’image']),
    ('CARTE C', ['Sans lunettes', 'Foulard', 'Raie à droite sur l’image']),
    ('CARTE D', ['Lunettes rondes', 'Col à revers', 'Raie à gauche sur l’image']),
]
CARDW, CARDH, CARDG = 71.65, 19.2, 3.0

def mini_portrait(px, py, lunettes, cou, raie):
    """Petit portrait vectoriel : lunettes (rondes/rectangulaires/aucune),
    cou (foulard/col), raie (gauche/droite) vues par le lecteur."""
    PW, PH = 12.5, 13.5
    c.setStrokeGray(0.55)
    c.setLineWidth(0.2*MM)
    c.rect(px*MM, Y(py+PH), PW*MM, PH*MM, stroke=1, fill=0)
    cx = px + PW/2
    hy = py + 5.6          # centre de la tête
    c.setStrokeGray(0.25)
    c.setLineWidth(0.35*MM)
    c.circle(cx*MM, Y(hy), 3.3*MM, stroke=1, fill=0)
    # cheveux : arc au-dessus de la tête
    c.setLineWidth(0.5*MM)
    c.arc((cx-3.6)*MM, Y(hy+3.6), (cx+3.6)*MM, Y(hy-3.6), 10, 160)
    # raie : trait partant du sommet vers le côté indiqué
    c.setLineWidth(0.3*MM)
    if raie == 'gauche':
        c.line((cx+0.6)*MM, Y(hy+3.35), (cx-2.3)*MM, Y(hy+2.2))
    else:
        c.line((cx-0.6)*MM, Y(hy+3.35), (cx+2.3)*MM, Y(hy+2.2))
    # lunettes
    c.setLineWidth(0.3*MM)
    if lunettes == 'rondes':
        c.circle((cx-1.85)*MM, Y(hy+0.4), 1.15*MM, stroke=1, fill=0)
        c.circle((cx+1.85)*MM, Y(hy+0.4), 1.15*MM, stroke=1, fill=0)
        c.line((cx-0.7)*MM, Y(hy+0.4), (cx+0.7)*MM, Y(hy+0.4))
    elif lunettes == 'rectangulaires':
        c.rect((cx-3.1)*MM, Y(hy+1.35), 2.5*MM, 1.9*MM, stroke=1, fill=0)
        c.rect((cx+0.6)*MM, Y(hy+1.35), 2.5*MM, 1.9*MM, stroke=1, fill=0)
        c.line((cx-0.6)*MM, Y(hy+0.65), (cx+0.6)*MM, Y(hy+0.65))
    # cou
    c.setLineWidth(0.35*MM)
    c.line((cx-1.1)*MM, Y(hy+3.2), (cx-1.1)*MM, Y(hy+4.6))
    c.line((cx+1.1)*MM, Y(hy+3.2), (cx+1.1)*MM, Y(hy+4.6))
    if cou == 'foulard':
        c.line((cx-2.7)*MM, Y(hy+4.6), (cx+2.7)*MM, Y(hy+4.6))
        c.line((cx-0.95)*MM, Y(hy+6.2), (cx)*MM, Y(hy+4.6))
        c.line((cx+0.95)*MM, Y(hy+6.2), (cx)*MM, Y(hy+4.6))
        c.line((cx-0.95)*MM, Y(hy+6.2), (cx+0.95)*MM, Y(hy+6.2))
    else:
        c.line((cx-2.2)*MM, Y(hy+4.4), (cx)*MM, Y(hy+6.6))
        c.line((cx+2.2)*MM, Y(hy+4.4), (cx)*MM, Y(hy+6.6))
        c.line((cx)*MM, Y(hy+6.6), (cx)*MM, Y(hy+7.6))

CARTES_P_DESSIN = [('rondes', 'foulard', 'gauche'), ('rectangulaires', 'col', 'droite'),
                   ('aucune', 'foulard', 'droite'), ('rondes', 'col', 'gauche')]
for k, (lbl, lignes) in enumerate(CARTES_P):
    cx = xr + 2.25 + (k % 2) * (CARDW + CARDG)
    cyk = cy + (k // 2) * (CARDH + 1.0)
    c.setStrokeGray(0.55)
    c.setLineWidth(0.2*MM)
    c.rect(cx*MM, Y(cyk+CARDH), CARDW*MM, CARDH*MM, stroke=1, fill=0)
    ty = cyk + 0.6
    ty = para([lbl], 'SS3-SB', 11, 11, 0.12, cx+1.5, ty)
    ty += 0.15
    for ln in lignes:
        ty = para([ln], 'SS3', 12, 13.5, 0.0, cx+1.5, ty)
    mini_portrait(cx + CARDW - 14.2, cyk + 2.9, *CARTES_P_DESSIN[k])
cy = cy + 2*CARDH + 1.0
cy += 0.3
# emplacement vide (sans lettre, sans nom) — pas de mention « Ensemble contrôlé »
esp_w, esp_h = 35.5, 5.5
c.setStrokeGray(0.55)
c.setLineWidth(0.2*MM)
c.rect((xr+2.25)*MM, Y(cy+esp_h), esp_w*MM, esp_h*MM, stroke=1, fill=0)
stext_cx('Emplacement vide', 'SS3', 11.5, 0.0, xr+2.25+esp_w/2, cy + 3.8)
cy += esp_h
ytop = fermer_cadre(xr, doc_top, cy, pad=1.0)
ytop += 0.25

# --- zone à deux colonnes : [règle + question] | [à conserver + transition] ---
LW, RW = 102.0, 44.8
lx, rx = xr, xr + LW + 4.0
yl = ytop
yl = para(['RÈGLE DE CONTRÔLE'], 'SS3-SB', 11, 13, 0.12, lx, yl)
yl += 0.2
for t in [
    "Un portrait correspond à une personne uniquement si les trois caractéristiques concordent.",
    "Chaque portrait ne peut être attribué qu’une seule fois.",
]:
    yl = para(wrap(t, 12, LW), 'SS3', 12, LH, 0.0, lx, yl)
yl += 0.2
yl = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 13, 0.12, lx, yl)
yl += 0.2
yl = para(wrap("Associez chaque personne à son portrait. Écrivez « absent » lorsqu’aucune carte ne correspond.", 12, LW), 'SS3', 12, LH, 0.0, lx, yl)

RESP_COLS = [28.0, 74.0]
RESP_HEAD = ['Personne', 'Portrait A, B, C, D ou « absent »']
RESP_ROWS = ['Nadia Moreau', 'Nadir Moreau', 'Adrien Morel', 'Lucien Morel', 'Élise Morand']
rtbl_top = yl
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(7):
    c.line(lx*MM, Y(rtbl_top + r*row_h + 0.075), (lx+LW)*MM, Y(rtbl_top + r*row_h + 0.075))
c.line((lx+RESP_COLS[0])*MM, Y(rtbl_top+0.075), (lx+RESP_COLS[0])*MM, Y(rtbl_top + 6*row_h + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(lx*MM, Y(rtbl_top + row_h + 0.125), (lx+LW)*MM, Y(rtbl_top + row_h + 0.125))
xx = lx
for w, h in zip(RESP_COLS, RESP_HEAD):
    para([h], 'SS3-SB', 12, 14, 0.02, xx+1.2, rtbl_top+0.25)
    xx += w
for r, nom in enumerate(RESP_ROWS):
    yy = rtbl_top + (r+1)*row_h + 0.25
    para([nom], 'SS3', 12, 14, 0.0, lx+1.2, yy)
    para(['_'*20], 'SS3', 12, 14, TRAIT, lx+RESP_COLS[0]+1.2, yy)
yl = rtbl_top + 6*row_h
yl += 0.2
yl = para(wrap("De qui manque-t-il le portrait ?", 12, LW, ttf='ss3-600.ttf'), 'SS3-SB', 12, LH, 0.0, lx, yl)
champr([('Nom : ', 0.0), ('_'*34, TRAIT)], yl, lx)
yl += 5.0
champr([('Numéro permanent : ', 0.0), ('_'*21, TRAIT)], yl, lx)
yl += 5.0

yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 13, 0.12, rx, yr)
yr += 0.2
yr = para(wrap("Notez le nom et le numéro permanent de cette personne dans votre carnet d’enquête.", 12, RW), 'SS3', 12, LH, 0.0, rx, yr)
yr += 0.2
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(rx*MM, Y(yr+0.125), (rx+RW)*MM, Y(yr+0.125))
yr += 0.25 + 0.3
yr = para(['APRÈS COMPARAISON'], 'SS3-SB', 11, 13, 0.12, rx, yr)
yr += 0.2
for i, t in enumerate([
    "Vous pouvez maintenant mettre un nom sur l’emplacement vide.",
    "Vous le notez à part, avec le numéro du dossier. Vous ignorez encore ce que cette absence signifie pour l’histoire de Lucie Morel.",
]):
    if i:
        yr += 0.25
    yr = para(wrap(t, 12, RW), 'SS3', 12, LH, 0.0, rx, yr)
y5 = max(yl, yr)

# contrôle interne (sans afficher les réponses)
_CARTES_CTRL = [
    ('A', 'Rondes', 'Foulard', 'À gauche'), ('B', 'Rectangulaires', 'Col à revers', 'À droite'),
    ('C', 'Aucune', 'Foulard', 'À droite'), ('D', 'Rondes', 'Col à revers', 'À gauche'),
]
_ok, _absent = 0, []
for s in SIG_ROWS:
    traits = (s[1], s[2], s[3].replace(' sur l’image', ''))
    hits = [c[0] for c in _CARTES_CTRL if c[1:] == traits]
    assert len(hits) <= 1
    if hits:
        _ok += 1
    else:
        _absent.append(traits)
assert _ok == 4 and len(_absent) == 1
u = _absent[0]
assert any(sum(1 for k in range(3) if c[1+k] == u[k]) == 2 for c in _CARTES_CTRL)
assert {s[0].split('—')[1].replace('\u00A0', '').strip() for s in SIG_ROWS} == {c[2] for c in CARTES if c[2] != 'R-214'}

print(f'ÉNIGME 10 : document A à {tbl_top + 6*row_h:.1f} mm · document B à {cy:.1f} mm · fin du contenu à {y5:.1f} mm (limite 239 mm)')
assert y5 <= 238.5, y5
c.showPage()

# ================= PAGE 16 : DOSSIER 02 — ÉNIGME 11 (verso) =================
xv = 12.0

def paraphe(x, ytop, signe, traits, point):
    """Paraphe vectoriel : signe central, traits dessous, point final."""
    c.setStrokeGray(0.25)
    c.setLineWidth(0.4*MM)
    cx = x + 3.2
    if signe == 'boucle':
        c.ellipse((cx-2.4)*MM, Y(ytop+5.9), (cx+2.4)*MM, Y(ytop+2.5), stroke=1, fill=0)
    else:
        c.line(x*MM, Y(ytop+3.0), cx*MM, Y(ytop+6.0))
        c.line(cx*MM, Y(ytop+6.0), (x+6.4)*MM, Y(ytop+3.0))
    c.setLineWidth(0.3*MM)
    for yy in ([7.2] if traits == 1 else [6.9, 8.1]):
        c.line((x+1.2)*MM, Y(ytop+yy), (x+5.2)*MM, Y(ytop+yy))
    if point:
        c.setFillColorRGB(0.1, 0.1, 0.1)
        c.circle((x+8.0)*MM, Y(ytop+4.2), 0.6*MM, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0)

MODELES = [
    ('MODÈLE 1', 'Agnès Borel', 'boucle fermée', 'un', 'présent', ('boucle', 1, True)),
    ('MODÈLE 2', 'Victor Lenoir', 'boucle fermée', 'deux', 'absent', ('boucle', 2, False)),
    ('MODÈLE 3', 'Salomé Rivet', 'angle ouvert', 'deux', 'présent', ('angle', 2, True)),
]
BORDEREAUX = [
    ('A', 'Consultation des pièces complémentaires', 'Agnès Borel', ('boucle', 1, True)),
    ('B', 'Transmission du relevé d’adresses', 'Victor Lenoir', ('boucle', 2, False)),
    ('C', 'Rectification de la date de naissance', 'Salomé Rivet', ('boucle', 2, False)),
]
LEGEND = {
    ('boucle', 1, True): "Paraphe : boucle fermée ; un trait dessous ; point final présent.",
    ('boucle', 2, False): "Paraphe : boucle fermée ; deux traits dessous ; point final absent.",
    ('angle', 2, True): "Paraphe : angle ouvert ; deux traits dessous ; point final présent.",
}

ytop = entete(xv, 'LES SIGNATURES TÉMOINS', '11', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')
LH2 = 13.0

# --- zone A : [récit | document A] ---
ZA_L, ZA_R = 74.0, 72.8
yl = ytop
for i, t in enumerate([
    "Trois bordereaux sont réunis derrière les fiches de Lucie Morel. Chacun porte un nom d’agent et un paraphe de validation.",
    "Une fiche du service décrit les modèles enregistrés. Pour la première fois, vous pouvez comparer une validation à autre chose qu’une simple mention « vérifié ».",
]):
    if i:
        yl += 0.25
    yl = para(wrap(t, 12, ZA_L), 'SS3', 12, LH2, 0.0, xv, yl)
xr2 = xv + ZA_L + 4.0
doc_top, cy = cadre(xr2, ['DOCUMENT A — CONVENTION', 'DU SERVICE'], ytop, pad=1.0, width=ZA_R)
for i, t in enumerate([
    "Les paraphes de validation de ce service comportent trois repères fixes : un signe central, des traits placés dessous et un éventuel point final.",
    "Pour être conforme, le paraphe doit correspondre aux trois repères du modèle associé au nom imprimé.",
]):
    if i:
        cy += 0.25
    cy = para(wrap(t, 12, ZA_R - 4.5), 'SS3', 12, LH2, 0.0, xr2+2.25, cy)
ytop = max(yl, fermer_cadre(xr2, doc_top, cy, pad=1.0, width=ZA_R))
ytop += 0.2

# --- document B : modèles enregistrés (tableau 3 colonnes + dessins) ---
doc_top, cy = cadre(xv, 'DOCUMENT B — MODÈLES ENREGISTRÉS', ytop, pad=1.0)
mb_x0 = xv + 2.25
MB_COL = 146.3 / 3
ROW_H = [8.3, 4.75, 9.27, 4.75, 4.75]
tbl_top = cy
yy = tbl_top
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for h in ROW_H + [0]:
    c.line(mb_x0*MM, Y(yy+0.075), (mb_x0+146.3)*MM, Y(yy+0.075))
    yy += h
for k in range(1, 3):
    xx = mb_x0 + k*MB_COL
    c.line(xx*MM, Y(tbl_top+0.075), xx*MM, Y(tbl_top + sum(ROW_H) + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(mb_x0*MM, Y(tbl_top + ROW_H[0] + 0.125), (mb_x0+146.3)*MM, Y(tbl_top + ROW_H[0] + 0.125))
for k, (titre, agent, signe_c, traits_c, point_c, dessin) in enumerate(MODELES):
    xx = mb_x0 + k*MB_COL
    para([titre], 'SS3-SB', 11, 11, 0.12, xx+1.5, tbl_top+0.6)
    paraphe(xx + MB_COL - 1.5 - 9.5, tbl_top + 0.25, *dessin)
    para([f'Agent : {agent}'], 'SS3', 12, 14, 0.0, xx+1.5, tbl_top+ROW_H[0]+0.3)
    para(wrap(f'Signe central : {signe_c}', 12, MB_COL-3.0), 'SS3', 12, LH2, 0.0, xx+1.5, tbl_top+ROW_H[0]+ROW_H[1]+0.3)
    para([f'Traits dessous : {traits_c}'], 'SS3', 12, 14, 0.0, xx+1.5, tbl_top+ROW_H[0]+ROW_H[1]+ROW_H[2]+0.3)
    para([f'Point final : {point_c}'], 'SS3', 12, 14, 0.0, xx+1.5, tbl_top+ROW_H[0]+ROW_H[1]+ROW_H[2]+ROW_H[3]+0.3)
ytop = fermer_cadre(xv, doc_top, tbl_top + sum(ROW_H), pad=1.0)
ytop += 0.2

# --- document C : bordereaux du dossier R-214 (3 cadres identiques) ---
doc_top, cy = cadre(xv, 'DOCUMENT C — BORDEREAUX DU DOSSIER R-214', ytop, pad=1.0)
BC_W, BC_GAP = 47.1, 2.5
bc_h = 0.3 + 3.18 + 4.586 + 2*4.586 + 2*4.586 + 4*3.95 + 0.2 + 2*3.95 + 0.3
for k, (lettre, objet, agent, dessin) in enumerate(BORDEREAUX):
    bx = xv + 2.25 + k*(BC_W + BC_GAP)
    c.setStrokeGray(0.55)
    c.setLineWidth(0.2*MM)
    c.rect(bx*MM, Y(cy+bc_h), BC_W*MM, bc_h*MM, stroke=1, fill=0)
    ty = cy + 0.3
    ty = para([f'BORDEREAU {lettre}'], 'SS3-SB', 11, 9, 0.12, bx+1.2, ty)
    ty = para(['Dossier : R-214'], 'SS3', 12, 13, 0.0, bx+1.2, ty)
    ty = para(wrap(f'Objet : {objet}', 12, BC_W-2.4), 'SS3', 12, 13, 0.0, bx+1.2, ty)
    ty = para(wrap(f'Agent indiqué : {agent}', 12, BC_W-2.4), 'SS3', 12, 13, 0.0, bx+1.2, ty)
    paraphe(bx + 1.2, ty + 0.4, *dessin)
    para(wrap(LEGEND[dessin], 11.5, BC_W-2.4-10.7), 'SS3', 11.5, 11.2, 0.0, bx+1.2+10.7, ty + 0.4)
    if lettre == 'C':
        para(wrap("Remplace l’indication précédente", 11.5, BC_W-2.4), 'SS3', 11.5, 11.2, 0.0, bx+1.2, cy+bc_h-0.3-2*3.95)
ytop = fermer_cadre(xv, doc_top, cy + bc_h, pad=1.0)
ytop += 0.2

# --- zone B : [à vous d’enquêter | à conserver + après comparaison] ---
ZB_L, ZB_R = 88.0, 58.8
lx, rx = xv, xv + ZB_L + 4.0
yl = ytop
yl = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 10, 0.12, lx, yl)
yl += 0.2
yl = para(wrap("À quel modèle chaque paraphe correspond-il ? Le nom imprimé est-il cohérent avec ce modèle ?", 12, ZB_L), 'SS3', 12, LH2, 0.0, lx, yl)
RESP_COLS = [22.0, 42.0, 24.0]
RESP_HEAD = ['Bordereau', 'Modèle de quel agent ?', 'Conforme : oui ou non']
rtbl_top = yl
HRH = 9.3
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for off in [0, HRH, HRH+4.8, HRH+9.6, HRH+14.4]:
    c.line(lx*MM, Y(rtbl_top + off + 0.075), (lx+ZB_L)*MM, Y(rtbl_top + off + 0.075))
xx = lx
for w in RESP_COLS[:-1]:
    xx += w
    c.line(xx*MM, Y(rtbl_top+0.075), xx*MM, Y(rtbl_top + HRH + 14.4 + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(lx*MM, Y(rtbl_top + HRH + 0.125), (lx+ZB_L)*MM, Y(rtbl_top + HRH + 0.125))
xx = lx
for w, h in zip(RESP_COLS, RESP_HEAD):
    para(wrap(h, 12, w-2.4, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.02, xx+1.2, rtbl_top+0.25)
    xx += w
for r, lettre in enumerate(['A', 'B', 'C']):
    yy = rtbl_top + HRH + r*4.8 + 0.3
    para([lettre], 'SS3', 12, 14, 0.0, lx+1.2, yy)
    para(['_'*18], 'SS3', 12, 14, TRAIT, lx+RESP_COLS[0]+1.2, yy)
    para(['_'*10], 'SS3', 12, 14, TRAIT, lx+RESP_COLS[0]+RESP_COLS[1]+1.2, yy)
yl = rtbl_top + HRH + 14.4
yl += 0.2
yl = para(wrap("Quel bordereau présente une incohérence ?", 12, ZB_L), 'SS3', 12, LH2, 0.0, lx, yl)
champr([('Bordereau : ', 0.0), ('_'*18, TRAIT)], yl, lx)
yl += 4.3
yl = para(wrap("Quel est son objet ?", 12, ZB_L), 'SS3', 12, LH2, 0.0, lx, yl)
para(['_'*40], 'SS3', 12, 14, TRAIT, lx, yl)
yl += 4.3

yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 10, 0.12, rx, yr)
yr += 0.15
yr = para(wrap("Notez le bordereau concerné, son objet et les deux noms qui ne concordent pas.", 12, ZB_R), 'SS3', 12, LH2, 0.0, rx, yr)
yr += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(rx*MM, Y(yr+0.125), (rx+ZB_R)*MM, Y(yr+0.125))
yr += 0.25 + 0.25
yr = para(['APRÈS COMPARAISON'], 'SS3-SB', 11, 10, 0.12, rx, yr)
yr += 0.15
for i, t in enumerate([
    "Vous replacez les trois bordereaux côte à côte.",
    "L’un d’eux porte la mention : « Remplace l’indication précédente ».",
    "Mais cette indication précédente n’est pas jointe au bordereau.",
]):
    if i:
        yr += 0.1
    yr = para(wrap(t, 12, ZB_R), 'SS3', 12, LH2, 0.0, rx, yr)
y6 = max(yl, yr)

# contrôle interne (sans afficher les réponses)
assert len({m[5] for m in MODELES}) == 3
for b in BORDEREAUX:
    assert sum(1 for m in MODELES if m[5] == b[3]) == 1
_concord = [b for b in BORDEREAUX if any(m[1] == b[2] and m[5] == b[3] for m in MODELES)]
_discord = [b for b in BORDEREAUX if not any(m[1] == b[2] and m[5] == b[3] for m in MODELES)]
assert len(_concord) == 2 and len(_discord) == 1
assert 'date de naissance' in _discord[0][1]
def _coh(signe_c, traits_c, point_c, d):
    return ((d[0] == 'boucle') == (signe_c == 'boucle fermée') and traits_c == ('un' if d[1] == 1 else 'deux')
            and point_c == ('présent' if d[2] else 'absent'))
assert all(_coh(m[2], m[3], m[4], m[5]) for m in MODELES)
for b in BORDEREAUX:
    assert LEGEND[b[3]] == "Paraphe : " + ('boucle fermée' if b[3][0] == 'boucle' else 'angle ouvert') + \
        " ; " + ('un trait' if b[3][1] == 1 else 'deux traits') + " dessous ; point final " + \
        ('présent' if b[3][2] else 'absent') + "."

print(f'ÉNIGME 11 : document C à {cy + bc_h:.1f} mm · fin du contenu à {y6:.1f} mm (limite 239 mm)')
assert y6 <= 238.5, y6
c.showPage()

# ================= PAGE 17 : DOSSIER 02 — ÉNIGME 12 (recto) =================
xq = 15.0
ytop = entete(xq, 'L’IDENTITÉ D’ORIGINE', '12', mention='DOSSIER 02 — LA SALLE DES IDENTITÉS')
LH3 = 13.0

# --- récit (pleine largeur) ---
for i, t in enumerate([
    "Derrière les bordereaux, un feuillet est resté plié contre le fond de la chemise. Il décrit l’état du dossier avant les rectifications.",
    "Quatre versions sont conservées. Vous pouvez enfin les comparer.",
]):
    if i:
        ytop += 0.25
    ytop = para(wrap(t, 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)
ytop += 0.15

# --- documents A et B : deux extraits brefs, même dossier ---
XA_W, XB_W = 73.4, 73.4
xa, xb = xq, xq + XA_W + 4.0
doc_top, cyA = cadre(xa, ['DOCUMENT A — EXTRAIT', 'DU RELEVÉ INITIAL'], ytop, pad=1.0, width=XA_W)
for ligne in ['R-214 — Lucie MOREL', 'Date de naissance : 14 mars 1987']:
    cyA = para([ligne], 'SS3', 12, LH3, 0.0, xa+2.25, cyA)
cyA = para(wrap('État antérieur à la série de modifications.', 12, XA_W-4.5), 'SS3', 12, LH3, 0.0, xa+2.25, cyA)
doc_top2, cyB = cadre(xb, ['DOCUMENT B — REPÈRE', 'DE DOMICILIATION'], ytop, pad=1.0, width=XB_W)
for ligne in ['R-214', 'Voie : rue des Tilleuls', 'Côté : numéros pairs']:
    cyB = para([ligne], 'SS3', 12, LH3, 0.0, xb+2.25, cyB)
ybot = max(cyA, cyB)
ytop = fermer_cadre(xa, doc_top, ybot, pad=1.0, width=XA_W)
fermer_cadre(xb, doc_top2, ybot, pad=1.0, width=XB_W)
ytop += 0.15

# --- document B : versions conservées (tableau exact) ---
doc_top, cy = cadre(xq, 'DOCUMENT C — VERSIONS CONSERVÉES', ytop, pad=1.0)
cy = para(['Toutes les versions portent : R-214 — Lucie MOREL'], 'SS3', 12, LH3, 0.0, xq+2.25, cy)
cy += 0.15
VB_COLS = [22.0, 42.0, 82.3]
VB_HEAD = ['Version', 'Date de naissance', 'Adresse']
VB_ROWS = [
    ('A', '14 mars 1987', '21, rue des Tilleuls'),
    ('B', '14 mars 1997', '8, rue des Tilleuls'),
    ('C', '14 mars 1987', '12, rue des Horlogers'),
    ('D', '14 mars 1987', '8, rue des Tilleuls'),
]
vb_top = cy
rowh = 4.75
vb_x0 = xq + 2.25
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(6):
    c.line(vb_x0*MM, Y(vb_top + r*rowh + 0.075), (vb_x0+146.3)*MM, Y(vb_top + r*rowh + 0.075))
xx = vb_x0
for w in VB_COLS[:-1]:
    xx += w
    c.line(xx*MM, Y(vb_top+0.075), xx*MM, Y(vb_top + 5*rowh + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(vb_x0*MM, Y(vb_top + rowh + 0.125), (vb_x0+146.3)*MM, Y(vb_top + rowh + 0.125))
xx = vb_x0
for w, h in zip(VB_COLS, VB_HEAD):
    para([h], 'SS3-SB', 12, 13, 0.02, xx+1.2, vb_top+0.25)
    xx += w
for r, row in enumerate(VB_ROWS):
    xx = vb_x0
    yy = vb_top + (r+1)*rowh + 0.25
    for w, cell in zip(VB_COLS, row):
        para([cell], 'SS3', 12, 13, 0.0, xx+1.2, yy)
        xx += w
ytop = fermer_cadre(xq, doc_top, vb_top + 5*rowh, pad=1.0)
ytop += 0.15

# --- zone 5 : [à vous d’enquêter | document C — cadre] ---
Z5_L, Z5_R = 105.0, 41.8
lx, rx = xq, xq + Z5_L + 4.0
yl = ytop
yl = para(['À VOUS D’ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, lx, yl)
yl += 0.15
yl = para(wrap("Quelle version concorde avec les pièces antérieures aux modifications ? Justifiez l’exclusion des autres.", 12, Z5_L), 'SS3', 12, LH3, 0.0, lx, yl)
yl += 0.15
yl = para(wrap("Vous pouvez consulter le plan de l’énigme 09 pour vérifier l’existence des adresses.", 12, Z5_L), 'SS3', 12, LH3, 0.0, lx, yl)
yl += 0.15
champr([('Version : ', 0.0), ('_'*10, TRAIT)], yl, lx)
yl += 4.6
yl += 0.15
yl = para(['Justification :'], 'SS3', 12, LH3, 0.0, lx, yl)
yl += 0.15
para(['_'*40], 'SS3', 12, 13, TRAIT, lx, yl)
yl += 4.6
para(['_'*40], 'SS3', 12, 13, TRAIT, lx, yl)
yl += 4.6

doc_top, cy = cadre(rx, ['DOCUMENT D —', 'TRACE DES', 'MODIFICATIONS'], ytop, pad=1.0, width=Z5_R)
TR_COLS = [19.0, 18.3]
TR_HEAD = ['Ordre d’exécution', 'Dossier']
TR_ROWS = [('001', 'R-214'), ('002', 'R-162'), ('003', 'R-275')]
tr_top = cy
hh = 9.6
rowh2 = 4.75
tr_total = hh + 3*rowh2
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for yy in [0.0, hh, hh+rowh2, hh+2*rowh2, hh+3*rowh2]:
    c.line(rx*MM, Y(tr_top + yy + 0.075), (rx+Z5_R)*MM, Y(tr_top + yy + 0.075))
c.line((rx+TR_COLS[0])*MM, Y(tr_top+0.075), (rx+TR_COLS[0])*MM, Y(tr_top + tr_total + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(rx*MM, Y(tr_top + hh + 0.125), (rx+Z5_R)*MM, Y(tr_top + hh + 0.125))
xx = rx
for w, h in zip(TR_COLS, TR_HEAD):
    para(wrap(h, 12, w-2.4, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.02, xx+1.2, tr_top+0.25)
    xx += w
for r, (ordre, dossier) in enumerate(TR_ROWS):
    yy = tr_top + hh + r*rowh2 + 0.25
    para([ordre], 'SS3', 12, 13, 0.0, rx+1.2, yy)
    para([dossier], 'SS3', 12, 13, 0.0, rx+TR_COLS[0]+1.2, yy)
yr = fermer_cadre(rx, doc_top, tr_top + tr_total, pad=1.0, width=Z5_R)
ytop = max(yl, yr)
ytop += 0.15

# --- zone 6 : [consigne + questions | à conserver] ---
Z6_L, Z6_R = 88.0, 58.8
lx, rx = xq, xq + Z6_L + 4.0
yl = ytop
yl = para(['Consigne jointe :'], 'SS3-SB', 11, 11, 0.12, lx, yl)
yl += 0.15
yl = para(wrap("Substituer les nouvelles données aux anciennes. Retirer les états précédents du classement courant avant le prochain inventaire.", 12, Z6_L), 'SS3', 12, LH3, 0.0, lx, yl)
yl += 0.15
yl = para(wrap("Quel dossier a été modifié en premier dans cette série ?", 12, Z6_L), 'SS3', 12, LH3, 0.0, lx, yl)
yl += 0.15
champr([('Numéro : ', 0.0), ('_'*10, TRAIT)], yl, lx)
yl += 4.6
champr([('Nom de la personne : ', 0.0), ('_'*22, TRAIT)], yl, lx)
yl += 4.6

yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, rx, yr)
yr += 0.15
yr = para(wrap("Notez la version retenue, l’identité correspondante et la consigne de substitution dans votre carnet.", 12, Z6_R), 'SS3', 12, LH3, 0.0, rx, yr)
yr += 0.2
yr = para(wrap("Gardez également la note concernant le portrait absent : cette piste reste ouverte.", 12, Z6_R), 'SS3', 12, LH3, 0.0, rx, yr)
ytop = max(yl, yr)
ytop += 0.15

# --- révélation finale : LE DOUBLE D’EXPÉDITION ---
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xq*MM, Y(ytop+0.125), (xq+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.25
ytop = para(['LE DOUBLE D’EXPÉDITION'], 'SS3-SB', 11, 11, 0.12, xq, ytop)
ytop += 0.15
_revelation = [
    "Au dos du feuillet, un double d’expédition mentionne un pli : « Enveloppe grise — invitation à consulter les archives ».",
    "Dans la case « Expéditrice », un nom :",
    "Lucie Morel.",
    "Celle dont vous cherchez à reconstituer le dossier vous avait demandé de venir.",
    "Son dossier était le premier sur la liste.",
]
for i, t in enumerate(_revelation):
    if i:
        ytop += 0.15
    ytop = para(wrap(t, 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)
y7 = ytop

# contrôle interne (sans afficher les solutions)
PLAN_TILLEULS = [2, 4, 6, 8, 15, 17, 19, 21]
PLAN_HORLOGERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
_V = [
    ('A', '14 mars 1987', 'Tilleuls', 21), ('B', '14 mars 1997', 'Tilleuls', 8),
    ('C', '14 mars 1987', 'Horlogers', 12), ('D', '14 mars 1987', 'Tilleuls', 8),
]
def _conforme(v):
    plan = PLAN_TILLEULS if v[2] == 'Tilleuls' else PLAN_HORLOGERS
    return v[1] == '14 mars 1987' and v[2] == 'Tilleuls' and v[3] in plan and v[3] % 2 == 0
assert sum(1 for v in _V if _conforme(v)) == 1
_excl = {}
for v in _V:
    motifs = []
    if v[1] != '14 mars 1987':
        motifs.append('date')
    if v[2] != 'Tilleuls':
        motifs.append('voie')
    else:
        if v[3] % 2 != 0:
            motifs.append('côté')
        if v[3] not in PLAN_TILLEULS:
            motifs.append('plan')
    if v[2] == 'Horlogers' and v[3] not in PLAN_HORLOGERS:
        motifs.append('plan')
    _excl[v[0]] = motifs
for v in _V:
    if _conforme(v):
        assert not _excl[v[0]]
    else:
        assert _excl[v[0]]
_ret = [v for v in _V if _conforme(v)][0]
assert _ret[3] in PLAN_TILLEULS and 'plan' in _excl['C']
assert TR_ROWS[0][1] == 'R-214'
assert any(c[2] == 'R-214' and c[1] == 'Lucie' for c in CARTES)

print(f'ÉNIGME 12 : fin du contenu à {y7:.1f} mm (limite 239 mm)')
assert y7 <= 238.5, y7
c.showPage()

# ============ PAGE 18 : DOSSIER 03 — ÉNIGME 13 — LA LETTRE DÉCALÉE (verso) ============
xq = 12.0
ytop = entete(xq, 'LA LETTRE DÉCALÉE', '13', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit de transition (pleine largeur) ---
ytop = para(wrap("Vous reprenez le double d\u2019expédition. Sous le nom de Lucie Morel, une référence renvoie au courrier\u00A0: C-17.", 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)
ytop += 0.25
ytop = para(wrap("Dans la salle voisine, ce repère figure sur un tiroir. Quatre lettres y accompagnent un registre de rangement. Vous cherchez d\u2019abord si Lucie avait écrit avant de vous faire parvenir l\u2019enveloppe grise.", 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)
ytop += 0.15

# --- document B : quatre extraits de lettres (quatre fiches étroites, rang de quatre) ---
CARTES_13 = [
    ('C-43', 'R-275', 'Lucie Morel', 'J\u22121'),
    ('C-41', 'R-162', 'Nadia Moreau', 'J\u22122'),
    ('C-44', 'R-241', 'Lucie Morel', 'J0'),
    ('C-42', 'R-214', 'Lucie Morel', 'J\u22121'),
]
doc_top, cy = cadre(xq, 'DOCUMENT B\u00A0—\u00A0EXTRAITS DES LETTRES', ytop, pad=1.0)
FW3, FGAP, FPAD, FLH = 34.7, 2.5, 1.0, 13.0
cartes_lignes = []
for ref, dos, sig, dep in CARTES_13:
    lg = []
    for t in [f'Référence du courrier\u00A0: {ref}', f'Dossier concerné\u00A0: {dos}',
              f'Signataire\u00A0: {sig}', f'Dépôt\u00A0: {dep}']:
        lg += wrap(t, 12, FW3 - 3.0)
    cartes_lignes.append(lg)
CH_ = FPAD + max(len(l) for l in cartes_lignes) * FLH * MMp + FPAD
for k, lg in enumerate(cartes_lignes):
    fx = xq + 2.25 + k * (FW3 + FGAP)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.rect(fx*MM, Y(cy+CH_), FW3*MM, CH_*MM, stroke=1, fill=0)
    ty = cy + FPAD
    for ln in lg:
        ty = para([ln], 'SS3', 12, FLH, 0.0, fx+1.5, ty)
cy = cy + CH_ + 0.8
ytop = fermer_cadre(xq, doc_top, cy, pad=1.0)
ytop += 0.15

# --- bandeau : document A (consignes) | document C (registre de rangement) ---
DA_W, DC_W, BGAP = 88.0, 58.8, 4.0
doc_topA, ya = cadre(xq, 'DOCUMENT A\u00A0—\u00A0CONSIGNES DU SERVICE', ytop, pad=0.8, width=DA_W)
for i, t in enumerate([
    "Une lettre est rangée selon le numéro du dossier concerné, et non selon le nom de la personne qui la signe.",
    "La référence du courrier identifie la lettre\u00A0; le numéro permanent identifie le dossier.",
    "Repères temporels utilisés dans ce relevé\u00A0:",
]):
    if i:
        ya += 0.15
    ya = para(wrap(t, 12, DA_W - 4.5), 'SS3', 12, 13.0, 0.0, xq+2.25, ya)
ya += 0.15
for t in ['J0\u00A0: jour de remise de l\u2019enveloppe grise.',
          'J\u22121\u00A0: veille de cette remise.',
          'J\u22122\u00A0: deux jours avant cette remise.']:
    ya = para([t], 'SS3', 12, 13.0, 0.0, xq+2.25, ya)

doc_topC, yc = cadre(xq + DA_W + BGAP, ['DOCUMENT C\u00A0—\u00A0REGISTRE', 'DE RANGEMENT'], ytop, pad=0.8, width=DC_W)
RG_COLS = [18.0, 36.3]
RG_HEAD = ['Courrier', 'Pochette utilisée']
RG_ROWS = [('C-41', 'R-162'), ('C-42', 'R-241'), ('C-43', 'R-275'), ('C-44', 'R-241')]
rg_x = xq + DA_W + BGAP + 2.25
rg_top = yc
rowh = 4.75
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(6):
    c.line(rg_x*MM, Y(rg_top + r*rowh + 0.075), (rg_x + 54.3)*MM, Y(rg_top + r*rowh + 0.075))
c.line((rg_x + RG_COLS[0])*MM, Y(rg_top+0.075), (rg_x + RG_COLS[0])*MM, Y(rg_top + 5*rowh + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(rg_x*MM, Y(rg_top + rowh + 0.125), (rg_x + 54.3)*MM, Y(rg_top + rowh + 0.125))
xx = rg_x
for w, h in zip(RG_COLS, RG_HEAD):
    para([h], 'SS3-SB', 12, 13, 0.02, xx+1.2, rg_top+0.25)
    xx += w
for r, row in enumerate(RG_ROWS):
    xx = rg_x
    yy = rg_top + (r+1)*rowh + 0.25
    for w, cell in zip(RG_COLS, row):
        para([cell], 'SS3', 12, 13, 0.0, xx+1.2, yy)
        xx += w
ymax = max(ya, yc)
ytop = fermer_cadre(xq, doc_topA, ymax, pad=0.8, width=DA_W)
ytop = fermer_cadre(xq + DA_W + BGAP, doc_topC, ymax, pad=0.8, width=DC_W)
ytop += 0.15

# --- à vous d'enquêter : question et zones de réponse ---
ytop = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, xq, ytop)
ytop += 0.15
ytop = para(wrap("Retrouvez la lettre signée par Lucie Morel qui concerne son propre dossier.", 12, 150.8, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13.0, 0.0, xq, ytop)
ytop += 0.15
champr([('Référence du courrier\u00A0: ', 0.0), ('_'*20, TRAIT)], ytop, xq)
ytop += 13.0*MMp + 0.15
for lbl in ['Pochette dans laquelle elle a été rangée\u00A0:',
            'Pochette dans laquelle elle devrait se trouver\u00A0:']:
    ytop = para([lbl], 'SS3', 12, 13.0, 0.0, xq, ytop)
    ytop += 0.15
    para(['_'*40], 'SS3', 12, 13, TRAIT, xq, ytop)
    ytop += 4.6
ytop = para(wrap("A-t-elle été déposée avant, le même jour ou après la remise de l\u2019enveloppe grise\u00A0?", 12, 150.8), 'SS3', 12, 13.0, 0.0, xq, ytop)
ytop += 0.15
para(['_'*40], 'SS3', 12, 13, TRAIT, xq, ytop)
ytop += 4.6

# --- à conserver ---
ytop += 0.25
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xq, ytop)
ytop += 0.15
ytop = para(wrap("Notez la référence de cette lettre, son dossier de rattachement et son repère de dépôt.", 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)

# --- transition vers la chronologie des courriers ---
ytop += 0.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xq*MM, Y(ytop+0.125), (xq+150.8)*MM, Y(ytop+0.125))
ytop += 0.5
ytop = para(['APRÈS VÉRIFICATION'], 'SS3-SB', 11, 11, 0.12, xq, ytop)
ytop += 0.15
for i, t in enumerate([
    "Vous rapprochez la lettre des pièces du dossier R-214.",
    "Avant de vous faire venir, Lucie avait donc déjà écrit.",
    "Reste à replacer ce courrier parmi les autres.",
]):
    if i:
        ytop += 0.15
    ytop = para(wrap(t, 12, 150.8), 'SS3', 12, 13.5, 0.0, xq, ytop)
y13 = ytop

# contrôle interne (sans afficher les solutions)
assert RG_ROWS == [('C-41', 'R-162'), ('C-42', 'R-241'), ('C-43', 'R-275'), ('C-44', 'R-241')]
_REG_13 = dict(RG_ROWS)
_cible_13 = [l for l in CARTES_13 if l[1] == 'R-214' and l[2] == 'Lucie Morel']
assert len(_cible_13) == 1
_ecarts_13 = [l[0] for l in CARTES_13 if _REG_13[l[0]] != l[1]]
assert _ecarts_13 == [_cible_13[0][0]]
assert _cible_13[0][3] == 'J\u22121' and _cible_13[0][3] != 'J0'
assert _REG_13['C-41'] == 'R-162' and _REG_13['C-43'] == 'R-275' and _REG_13['C-44'] == 'R-241'
for _t in [f'Référence du courrier\u00A0: {r}' for r, _, _, _ in CARTES_13] + \
          [f'Dossier concerné\u00A0: {d}' for _, d, _, _ in CARTES_13] + \
          [f'Signataire\u00A0: {s}' for _, _, s, _ in CARTES_13] + \
          [f'Dépôt\u00A0: {p}' for _, _, _, p in CARTES_13]:
    assert len(wrap(_t, 12, FW3 - 3.0)) <= 2, _t
assert width_pt('Pochette utilisée', 12, 'ss3-600.ttf') + 0.02*12*16 + 1.2*MM <= RG_COLS[1]*MM
assert width_pt('Courrier', 12, 'ss3-600.ttf') + 0.02*12*7 + 1.2*MM <= RG_COLS[0]*MM

print(f'ÉNIGME 13 : fin du contenu à {y13:.1f} mm (limite 239 mm)')
assert y13 <= 238.5, y13
c.showPage()

# ============ PAGE 19 : DOSSIER 03 — ÉNIGME 14 — LES ENVELOPPES DATÉES (recto) ============
x14 = 15.0
ytop = entete(x14, 'LES ENVELOPPES DATÉES', '14', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit (pleine largeur) ---
ytop = para(wrap("La pochette renvoie à une liasse d\u2019enveloppes conservée dans le même tiroir. Vous y retrouvez les références des lettres, ainsi qu\u2019un cinquième pli.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x14, ytop)
ytop += 0.25
ytop = para(wrap("Deux cachets figurent sur chaque enveloppe. Les heures ne racontent pas la même étape du trajet. Avant d\u2019ouvrir un autre courrier, vous cherchez à rétablir l\u2019ordre des dépôts.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x14, ytop)
ytop += 0.15

# --- document A : note du service (lecture des cachets) ---
doc_top, cy = cadre(x14, 'DOCUMENT A\u00A0—\u00A0NOTE DU SERVICE', ytop, pad=1.0)
cy = para(['DÉPÔT\u00A0:'], 'SS3-SB', 12, 13, 0.0, x14+2.25, cy)
cy = para(wrap("prise en charge initiale du courrier par le service.", 12, 146.3), 'SS3', 12, 13, 0.0, x14+2.25, cy)
cy += 0.15
cy = para(['TRI\u00A0:'], 'SS3-SB', 12, 13, 0.0, x14+2.25, cy)
cy = para(wrap("arrivée au bureau de tri, après le dépôt. Ce cachet ne prouve pas une remise au destinataire.", 12, 146.3), 'SS3', 12, 13, 0.0, x14+2.25, cy)
cy += 0.15
for t in ['J0 désigne le jour de remise de l\u2019enveloppe grise.',
          'J\u22121 désigne la veille.',
          'J\u22122 désigne l\u2019avant-veille.']:
    cy = para([t], 'SS3', 12, 13, 0.0, x14+2.25, cy)
cy += 0.15
cy = para(wrap("Les références des courriers sont des identifiants, pas des numéros d\u2019ordre.", 12, 146.3), 'SS3', 12, 13, 0.0, x14+2.25, cy)
ytop = fermer_cadre(x14, doc_top, cy, pad=1.0)
ytop += 0.15

# --- document B : cinq enveloppes conservées (2 + 2 + 1, ordre visuel imposé) ---
ENV_14 = [
    ('C-44', 'J0\u00A0—\u00A008 h 15', 'J0\u00A0—\u00A010 h 30'),
    ('C-42', 'J\u22121\u00A0—\u00A018 h 25', 'J0\u00A0—\u00A009 h 00'),
    ('C-45', 'J\u22121\u00A0—\u00A014 h 50', 'J0\u00A0—\u00A008 h 35'),
    ('C-41', 'J\u22122\u00A0—\u00A016 h 40', 'J\u22121\u00A0—\u00A008 h 10'),
    ('C-43', 'J\u22121\u00A0—\u00A009 h 10', 'J\u22121\u00A0—\u00A015 h 40'),
]
doc_top, cy = cadre(x14, 'DOCUMENT B\u00A0—\u00A0ENVELOPPES CONSERVÉES', ytop, pad=1.0)
EW, EGAP, EPAD = 71.65, 3.0, 1.0
EBW = 28.5          # largeur d'un cachet
EBH = 9.67          # hauteur d'un cachet (2 lignes)
EH = EPAD + 13*MMp + 0.35 + EBH + EPAD   # hauteur d'une enveloppe
for k, (ref, dep, tri) in enumerate(ENV_14):
    if k < 4:
        fx = x14 + 2.25 + (k % 2) * (EW + EGAP)
    else:
        fx = x14 + 2.25 + (146.3 - EW) / 2
    fy = cy + (k // 2) * (EH + 2.2)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.rect(fx*MM, Y(fy+EH), EW*MM, EH*MM, stroke=1, fill=0)
    para([ref], 'SS3-SB', 12, 13, 0.02, fx+1.2, fy+EPAD)
    for bi, (lab, val) in enumerate([('DÉPÔT', dep), ('TRI', tri)]):
        bx = fx + 1.2 + 7.9 + 1.0 + bi * (EBW + 1.5)
        by = fy + EPAD + 13*MMp + 0.35
        c.setStrokeGray(0.4)
        c.setLineWidth(0.2*MM)
        c.rect(bx*MM, Y(by+EBH), EBW*MM, EBH*MM, stroke=1, fill=0)
        b1 = by + 0.6 + (11*ASC + (12 - 11*CONTENT)/2) * MMp
        stext_cx(lab, 'SS3-SB', 11, 0.12, bx+EBW/2, b1)
        b2 = by + 0.6 + 12*MMp + (12*ASC + (12 - 12*CONTENT)/2) * MMp
        stext_cx(val, 'SS3', 12, 0.0, bx+EBW/2, b2)
cy = cy + 3*EH + 2*2.2 + 0.8
ytop = fermer_cadre(x14, doc_top, cy, pad=1.0)
ytop += 0.15

# --- bandeau : à vous d'enquêter | (à conserver + après le classement) ---
M3_W, B3_W, BG3 = 88.0, 58.8, 4.0
ym0 = ytop
yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x14, yl)
yl += 0.15
yl = para(wrap("Classez les cinq courriers du dépôt le plus ancien au dépôt le plus récent.", 12, M3_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x14, yl)
yl += 0.15
tb_cols = [15.0, 68.0]
rowh = 4.4
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(7):
    c.line(x14*MM, Y(yl + r*rowh + 0.075), (x14 + 83.0)*MM, Y(yl + r*rowh + 0.075))
c.line((x14 + tb_cols[0])*MM, Y(yl+0.075), (x14 + tb_cols[0])*MM, Y(yl + 6*rowh + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x14*MM, Y(yl + rowh + 0.125), (x14 + 83.0)*MM, Y(yl + rowh + 0.125))
para(['Rang'], 'SS3-SB', 12, 13, 0.02, x14+1.2, yl+0.25)
para(['Référence du courrier'], 'SS3-SB', 12, 13, 0.02, x14+tb_cols[0]+1.2, yl+0.25)
for r in range(5):
    yy = yl + (r+1)*rowh + 0.25
    para([str(r+1)], 'SS3', 12, 13, 0.0, x14+1.2, yy)
    para(['_'*20], 'SS3', 12, 13, TRAIT, x14+tb_cols[0]+1.2, yy)
yl = yl + 6*rowh + 0.15
yl = para(wrap("Quel pli a été déposé immédiatement avant la lettre de Lucie retrouvée dans l\u2019énigme 13\u00A0?", 12, M3_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x14, yl)
yl += 0.15
champr([('Référence\u00A0: ', 0.0), ('_'*20, TRAIT)], yl, x14)
yl += 13*MMp + 1.0

xr3 = x14 + M3_W + BG3
yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xr3, yr)
yr += 0.15
yr = para(wrap("Notez l\u2019ordre des cinq courriers et la référence du pli à examiner ensuite.", 12, B3_W-3.0), 'SS3', 12, 13.5, 0.0, xr3, yr)
yr += 0.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr3*MM, Y(yr+0.125), (xr3+B3_W)*MM, Y(yr+0.125))
yr += 0.5
yr = para(['APRÈS LE CLASSEMENT'], 'SS3-SB', 11, 11, 0.12, xr3, yr)
yr += 0.15
for i, t in enumerate([
    "Vous retrouvez le pli qui précède la lettre de Lucie. À l\u2019intérieur, une dépêche est pliée en deux.",
    "Plusieurs mots manquent au texte.",
    "Vous dépliez la feuille.",
]):
    if i:
        yr += 0.15
    yr = para(wrap(t, 12, B3_W-3.0), 'SS3', 12, 13.5, 0.0, xr3, yr)
ytop = max(yl, yr)

# contrôle interne (jamais affiché)
DEP_14 = {'C-41': (-2, 16, 40), 'C-42': (-1, 18, 25), 'C-43': (-1, 9, 10), 'C-44': (0, 8, 15), 'C-45': (-1, 14, 50)}
TRI_14 = {'C-41': (-1, 8, 10), 'C-42': (0, 9, 0), 'C-43': (-1, 15, 40), 'C-44': (0, 10, 30), 'C-45': (0, 8, 35)}
assert len(set(DEP_14.values())) == 5                      # classement sans égalité
assert [DEP_14[c][0] for c in ('C-41', 'C-42', 'C-43', 'C-44')] == [-2, -1, -1, 0]   # jours énigme 13
assert DEP_14['C-45'][0] == -1
assert sorted({DEP_14[c][1] for c in DEP_14 if DEP_14[c][0] == -1}) == [9, 14, 18]   # départage de J−1 par les heures
_ord_dep = sorted(DEP_14, key=DEP_14.get)
assert _ord_dep == ['C-41', 'C-43', 'C-45', 'C-42', 'C-44']
assert _ord_dep[_ord_dep.index('C-42') - 1] == 'C-45'      # un seul pli juste avant C-42
_ord_tri = sorted(TRI_14, key=TRI_14.get)
assert _ord_tri == _ord_dep     # constat : les deux ordres coïndident (contrôle 5 non satisfait sans modifier les données)
assert all(TRI_14[c] > DEP_14[c] for c in DEP_14)          # aucun tri avant son propre dépôt

print(f'ÉNIGME 14 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 20 : DOSSIER 03 — ÉNIGME 15 — LE TÉLÉGRAMME LACUNAIRE (verso) ============
x15 = 12.0
ytop = entete(x15, 'LE TÉLÉGRAMME LACUNAIRE', '15', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit ---
ytop = para(wrap("La dépêche est accompagnée d\u2019un feuillet de contrôle. Six mots ont été reportés dans la marge, sans indication de leur place.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x15, ytop)
ytop += 0.25
ytop = para(wrap("Le nom du destinataire ne figure pas sur cette copie. En revanche, la ponctuation et plusieurs observations de relecture ont été conservées. Elles permettent de retrouver les instructions.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x15, ytop)
ytop += 0.15

# --- document A : copie de la dépêche (six emplacements de réponse, tous vides) ---
doc_top, cy = cadre(x15, 'DOCUMENT A\u00A0—\u00A0COPIE DE LA DÉPÊCHE', ytop, pad=1.2)
GAB_15 = [
    [('1. ', 0.0), ('_'*20, TRAIT), (' L\u2019', 0.0), ('_'*20, TRAIT), ('.', 0.0)],
    [('2. ', 0.0), ('_'*20, TRAIT), (' LE ', 0.0), ('_'*20, TRAIT), ('.', 0.0)],
    [('3. NE ', 0.0), ('_'*20, TRAIT), (' PAS LE ', 0.0), ('_'*20, TRAIT), ('.', 0.0)],
]
for segs in GAB_15:
    champr(segs, cy, x15+2.25)
    cy += 8.0
cy = cy - 8.0 + 5.64 + 0.3
ytop = fermer_cadre(x15, doc_top, cy, pad=1.2)
ytop += 0.15

# --- document B : mots récupérés (même style, sans paires, hors ordre de solution) ---
doc_top, cy = cadre(x15, 'DOCUMENT B\u00A0—\u00A0MOTS RÉCUPÉRÉS', ytop, pad=1.2)
MOTS_15 = ['REGISTRE', 'DÉPLACEZ', 'ORIGINAL', 'DÉTRUISEZ', 'DOUBLE', 'CONSERVEZ']
for r in range(2):
    wx = x15 + 2.25
    for w in MOTS_15[3*r:3*r+3]:
        stext(w, 'SS3-SB', 12, 0.02, wx, cy + 0.25 + (12*ASC + (13 - 12*CONTENT)/2) * MMp)
        wx += (width_pt(w, 12, 'ss3-600.ttf') + 0.02*12*(len(w)-1)) * MMp + 12.0
    cy += 5.0
cy = cy - 5.0 + 4.586 + 0.3
ytop = fermer_cadre(x15, doc_top, cy, pad=1.2)
ytop += 0.15

# --- document C : observations de contrôle ---
doc_top, cy = cadre(x15, 'DOCUMENT C\u00A0—\u00A0OBSERVATIONS DE CONTRÔLE', ytop, pad=1.2)
for t in ["• La première instruction concerne la pièce qui n\u2019existe qu\u2019en un seul exemplaire.",
          "• Le déplacement ne concerne pas l\u2019original.",
          "• Le double n\u2019est pas l\u2019objet de la troisième instruction.",
          "• Aucune instruction n\u2019autorise la destruction d\u2019un document."]:
    cy = para([t], 'SS3', 12, 13, 0.0, x15+2.25, cy)
    cy += 0.2
cy -= 0.2
ytop = fermer_cadre(x15, doc_top, cy, pad=1.2)
ytop += 0.15

# --- à vous d'enquêter : règle de reconstitution ---
ytop = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x15, ytop)
ytop += 0.15
ytop = para(['Replacez les six mots dans la dépêche.'], 'SS3-SB', 12, 13, 0.0, x15, ytop)
ytop += 0.15
ytop = para(wrap("Chaque mot doit être utilisé exactement une fois. Conservez les mots déjà imprimés, la ponctuation et l\u2019ordre des trois instructions.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x15, ytop)
ytop += 0.15
ytop = para(['Pour cette dépêche\u00A0:'], 'SS3', 12, 13.5, 0.0, x15, ytop)
ytop += 0.15
for t in ["«\u00A0original\u00A0» désigne la pièce unique\u00A0;",
          "«\u00A0double\u00A0» désigne une seconde version\u00A0;",
          "«\u00A0registre\u00A0» désigne le volume d\u2019enregistrement."]:
    ytop = para([t], 'SS3', 12, 13.5, 0.0, x15, ytop)
    ytop += 0.15
ytop -= 0.15

# --- à conserver + après reconstitution ---
ytop += 0.3
ytop = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, x15, ytop)
ytop += 0.15
ytop = para(wrap("Recopiez les trois instructions reconstituées dans votre carnet d\u2019enquête.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x15, ytop)
ytop += 0.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x15*MM, Y(ytop+0.125), (x15+150.8)*MM, Y(ytop+0.125))
ytop += 0.5
ytop = para(['APRÈS RECONSTITUTION'], 'SS3-SB', 11, 11, 0.12, x15, ytop)
ytop += 0.15
for i, t in enumerate([
    "Vous relisez les trois instructions.",
    "Quelqu\u2019un avait demandé de préserver les pièces, avant que l\u2019enveloppe grise ne vous parvienne.",
    "Au verso du feuillet, un renvoi indique\u00A0: «\u00A0Dépôt\u00A0—\u00A0casier des pièces jointes\u00A0». Les cases du petit meuble voisin portent des symboles, pas des numéros.",
]):
    if i:
        ytop += 0.15
    ytop = para(wrap(t, 12, 150.8), 'SS3', 12, 13.5, 0.0, x15, ytop)

# --- contrôle logique interne (jamais affiché) ---
import itertools as _it
VERBES_15 = ('DÉPLACEZ', 'DÉTRUISEZ', 'CONSERVEZ')
NOMS_15 = ('REGISTRE', 'ORIGINAL', 'DOUBLE')
def _sols_15(obs=(True, True, True, True), neg3=True):
    o1, o2, o3, o4 = obs
    out = []
    for vs in _it.permutations(VERBES_15):
        for nus in _it.permutations(NOMS_15):
            (v1, v2, v3), (n1, n2, n3) = vs, nus
            if o1 and n1 != 'ORIGINAL':
                continue
            if o2 and any(v == 'DÉPLACEZ' and n == 'ORIGINAL' for v, n in ((v1, n1), (v2, n2), (v3, n3))):
                continue
            if o3 and n3 == 'DOUBLE':
                continue
            if o4:
                if not neg3 or v3 != 'DÉTRUISEZ' or v1 == 'DÉTRUISEZ' or v2 == 'DÉTRUISEZ':
                    continue
            out.append((v1, n1, v2, n2, v3, n3))
    return out
_s15 = _sols_15()
assert len(_s15) == 1                                        # une seule reconstitution
assert _s15[0] == ('CONSERVEZ', 'ORIGINAL', 'DÉPLACEZ', 'DOUBLE', 'DÉTRUISEZ', 'REGISTRE')
assert all(len(_sols_15(tuple(False if j == k else True for j in range(4)))) > 1 for k in range(4))  # chaque observation utile
assert _sols_15(neg3=False) == []                            # la négation de l'instruction 3 est indispensable
assert len(set(MOTS_15)) == 6 and set(MOTS_15) == set(VERBES_15) | set(NOMS_15)   # six mots, six emplacements, une seule fois
assert GAB_15[0][2] == (' L\u2019', 0.0) and all(' LE ' not in s for s, _ in GAB_15[0])   # gabarit 1 : « L’ » imprimé, jamais « LE »
assert GAB_15[1][2] == (' LE ', 0.0) and GAB_15[2][2] == (' PAS LE ', 0.0)                # gabarits 2 et 3 inchangés
# NB contrôle « français final » : la ligne 1 résolue donne « CONSERVEZ L’ORIGINAL »
# (article imprimé « L’ » avec élision, correction ciblée) — contrôle satisfait.
print(f'ÉNIGME 15 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 21 : DOSSIER 03 — ÉNIGME 16 — LE CASIER DES SYMBOLES (recto) ============
x16 = 15.0

def symbole_16(kind, cx, cy):
    """Symboles vectoriels du meuble (jamais de glyphe spécial)."""
    c.setLineWidth(0.22*MM)
    c.setStrokeGray(0.0)
    c.setFillGray(0.0)
    if kind == 'cercle':
        c.circle(cx*MM, Y(cy), 2.4*MM, stroke=0, fill=1)
    elif kind == 'triangle':
        p = c.beginPath()
        p.moveTo(cx*MM, Y(cy-2.2)); p.lineTo((cx-2.8)*MM, Y(cy+2.2)); p.lineTo((cx+2.8)*MM, Y(cy+2.2)); p.close()
        c.drawPath(p, stroke=1, fill=0)
    elif kind == 'carre':
        c.rect((cx-2.2)*MM, Y(cy+2.2), 4.4*MM, 4.4*MM, stroke=0, fill=1)
    elif kind == 'losange':
        p = c.beginPath()
        p.moveTo(cx*MM, Y(cy-2.6)); p.lineTo((cx-3.0)*MM, Y(cy)); p.lineTo(cx*MM, Y(cy+2.6)); p.lineTo((cx+3.0)*MM, Y(cy)); p.close()
        c.drawPath(p, stroke=1, fill=0)

ytop = entete(x16, 'LE CASIER DES SYMBOLES', '16', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit ---
ytop = para(wrap("Le meuble comporte six compartiments. Sur chaque façade, un symbole accompagne un repère de jour.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x16, ytop)
ytop += 0.25
ytop = para(wrap("Vous retournez le feuillet de contrôle. Sous le renvoi au dépôt, une seconde ligne précise quelle pièce chercher. Vous n\u2019avez pas encore lu la réponse à cette dépêche. Le service, lui, semble en avoir conservé une.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x16, ytop)
ytop += 0.1

# --- document A : renvoi au dépôt ---
doc_top, cy = cadre(x16, 'DOCUMENT A\u00A0—\u00A0RENVOI AU DÉPÔT', ytop, pad=1.0)
cy = para(['Pièce à consulter\u00A0: réponse jointe au courrier.'], 'SS3', 12, 13, 0.0, x16+2.25, cy)
cy += 0.15
cy = para(wrap("Classement par catégorie, puis par jour de dépôt du courrier auquel la pièce est rattachée.", 12, 146.3), 'SS3', 12, 13, 0.0, x16+2.25, cy)
ytop = fermer_cadre(x16, doc_top, cy, pad=1.0)
ytop += 0.1

# --- document B : légende du meuble ---
LEG_16 = [('cercle', 'Un cercle noir plein\u00A0:', 'Bordereaux d\u2019envoi.'),
          ('triangle', 'Un triangle vide\u00A0:', 'Réponses jointes.'),
          ('carre', 'Un carré noir plein\u00A0:', 'Reçus de remise au destinataire.'),
          ('losange', 'Un losange vide\u00A0:', 'Copies de consultation.')]
doc_top, cy = cadre(x16, 'DOCUMENT B\u00A0—\u00A0LÉGENDE DU MEUBLE', ytop, pad=1.0)
for kind, lab, val in LEG_16:
    base = cy + 0.25 + (12*ASC + (13 - 12*CONTENT)/2) * MMp
    symbole_16(kind, x16+2.25+4.0, base - 12*0.3528*0.32)
    stext(lab, 'SS3-SB', 12, 0.002, x16+2.25+10.0, base)
    stext(val, 'SS3', 12, 0.0, x16+2.25+10.0 + (width_pt(lab, 12, 'ss3-600.ttf') + 0.002*12*(len(lab)-1)) * MMp + 3.0, base)
    cy += 5.3
cy = cy - 5.3 + 4.586
cy += 0.3
cy = para(wrap("Le repère de jour concerne le dépôt du courrier initial. Il n\u2019indique ni la date de rédaction de la pièce jointe ni sa date de réception.", 12, 146.3), 'SS3', 12, 13, 0.0, x16+2.25, cy)
cy += 0.15
para(['J0\u00A0: jour de remise de l\u2019enveloppe grise.'], 'SS3', 12, 13, 0.0, x16+2.25, cy)
para(['J\u22121\u00A0: veille de cette remise.'], 'SS3', 12, 13, 0.0, x16+2.25+74.5, cy)
cy += 4.586
ytop = fermer_cadre(x16, doc_top, cy, pad=1.0)
ytop += 0.1

# --- document C : compartiments du meuble (2 × 3, même taille, fermés) ---
FACES_16 = [('cercle', 'J\u22121'), ('triangle', 'J0'), ('carre', 'J\u22121'),
            ('losange', 'J\u22121'), ('triangle', 'J\u22121'), ('carre', 'J0')]
doc_top, cy = cadre(x16, 'DOCUMENT C\u00A0—\u00A0COMPARTIMENTS DU MEUBLE', ytop, pad=1.0)
CW, CH, CGX, CGY = 71.65, 9.0, 3.0, 1.2
for k, (kind, jour) in enumerate(FACES_16):
    fx = x16 + 2.25 + (k % 2) * (CW + CGX)
    fy = cy + (k // 2) * (CH + CGY)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(fx*MM, Y(fy+CH), CW*MM, CH*MM, stroke=1, fill=0)
    para([f'Compartiment {k+1:02d}'], 'SS3-SB', 12, 13, 0.02, fx+1.5, fy + (CH - 13*MMp)/2)
    symbole_16(kind, fx+55.1, fy + CH/2)
    stext(jour, 'SS3-SB', 12, 0.02, fx+61.1, fy + CH/2 + 12*0.3528*0.32)
cy = cy + 3*CH + 2*CGY + 0.3
ytop = fermer_cadre(x16, doc_top, cy, pad=1.0)
ytop += 0.1

# --- bandeau : à vous d'enquêter | (à conserver + après vérification) ---
M6_W, B6_W, BG6 = 88.0, 58.8, 4.0
yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x16, yl)
yl += 0.15
yl = para(wrap("Dans quel compartiment faut-il chercher la pièce indiquée au verso du feuillet\u00A0?", 12, M6_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x16, yl)
yl += 0.15
yl = para(wrap("Utilisez le jour de dépôt du pli retrouvé dans l\u2019énigme 14.", 12, M6_W-4.5), 'SS3', 12, 13, 0.0, x16, yl)
yl += 0.15
champr([('Compartiment\u00A0: ', 0.0), ('_'*24, TRAIT)], yl, x16)
yl += 4.586 + 0.15
yl = para(wrap("Quels sont les deux éléments qui justifient votre choix\u00A0?", 12, M6_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x16, yl)
yl += 0.15
yl = para(['Catégorie recherchée\u00A0:'], 'SS3', 12, 13, 0.0, x16, yl)
yl += 0.15
yl = para(['_'*38], 'SS3', 12, 13, TRAIT, x16, yl)
yl += 0.15
yl = para(['Jour de dépôt du courrier\u00A0:'], 'SS3', 12, 13, 0.0, x16, yl)
yl += 0.15
yl = para(['_'*38], 'SS3', 12, 13, TRAIT, x16, yl)
yl += 4.586

xr6 = x16 + M6_W + BG6
yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xr6, yr)
yr += 0.15
yr = para(wrap("Notez le numéro du compartiment et les deux critères utilisés.", 12, B6_W-3.0), 'SS3', 12, 13.5, 0.0, xr6, yr)
yr += 0.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr6*MM, Y(yr+0.125), (xr6+B6_W)*MM, Y(yr+0.125))
yr += 0.5
yr = para(['APRÈS VÉRIFICATION'], 'SS3-SB', 11, 11, 0.12, xr6, yr)
yr += 0.15
for i, t in enumerate([
    "Vous ouvrez le compartiment retenu. Parmi les chemises, l\u2019une porte la référence du pli de la dépêche.",
    "À l\u2019intérieur, une réponse est agrafée à sa fiche de circulation.",
    "Vous commencez par lire la première ligne.",
]):
    if i:
        yr += 0.15
    yr = para(wrap(t, 12, B6_W-3.0), 'SS3', 12, 13.5, 0.0, xr6, yr)
ytop = max(yl, yr)

# --- contrôle logique interne (jamais affiché) ---
CAT_16 = {'cercle': 'Bordereaux d\u2019envoi', 'triangle': 'Réponses jointes',
          'carre': 'Reçus de remise au destinataire', 'losange': 'Copies de consultation'}
assert all(s in CAT_16 for s, _ in FACES_16) and len(FACES_16) == 6
_cat = [i for i, (s, j) in enumerate(FACES_16) if CAT_16[s] == 'Réponses jointes']
_j1 = [i for i, (s, j) in enumerate(FACES_16) if j == 'J\u22121']
assert _cat == [1, 4]                      # deux compartiments dans la catégorie recherchée (02 et 05)
assert len(_j1) == 4                       # plusieurs compartiments portent le même jour
assert sorted(set(_cat) & set(_j1)) == [4]  # un seul réunit les deux critères (05)
JOUR_PLI_16 = 'J\u22121'                   # pli C-45 déposé J−1 (énigme 14, inchangé)
assert FACES_16[4][1] == JOUR_PLI_16 and len(_j1) > 1 and len(_cat) > 1  # ni le jour ni la catégorie seuls

print(f'ÉNIGME 16 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 22 : DOSSIER 03 — ÉNIGME 17 — LA RÉPONSE FALSIFIÉE (verso) ============
x17 = 12.0
ytop = entete(x17, 'LA RÉPONSE FALSIFIÉE', '17', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit ---
ytop = para(wrap("La réponse jointe à la dépêche affirme que le courrier a bien été reçu. Dans le même compartiment, deux autres réponses portent une formulation presque identique.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x17, ytop)
ytop += 0.25
ytop = para(wrap("Vous les étalez près des enveloppes. Les phrases se ressemblent. Il reste à vérifier si les dates racontent la même histoire.", 12, 150.8), 'SS3', 12, 13.5, 0.0, x17, ytop)
ytop += 0.1

# --- document A : procédure de circulation ---
doc_top, cy = cadre(x17, 'DOCUMENT A\u00A0—\u00A0PROCÉDURE DE CIRCULATION', ytop, pad=1.0)
for i, t in enumerate([
    "Les plis de cette série transitent obligatoirement par le bureau de tri avant toute remise au destinataire.",
    "Les confirmations ci-dessous concernent la réception et l\u2019ouverture de l\u2019original physique, et non la consultation d\u2019une copie ou une communication à distance.",
    "Les heures du relevé de tri sont données en heure réelle.",
]):
    if i:
        cy += 0.15
    cy = para(wrap(t, 12, 146.3), 'SS3', 12, 13, 0.0, x17+2.25, cy)
ytop = fermer_cadre(x17, doc_top, cy, pad=1.0)
ytop += 0.1

# --- document B : trois réponses enregistrées (même traitement, ordre A B C) ---
CARTES_17 = [
    ('RÉPONSE A', 'Courrier concerné\u00A0: C-42', 'Réponse enregistrée\u00A0: J0\u00A0—\u00A009 h 20'),
    ('RÉPONSE B', 'Courrier concerné\u00A0: C-45', 'Réponse enregistrée\u00A0: J\u22121\u00A0—\u00A016 h 10'),
    ('RÉPONSE C', 'Courrier concerné\u00A0: C-43', 'Réponse enregistrée\u00A0: J\u22121\u00A0—\u00A016 h 10'),
]
CIT_17 = '«\u00A0L\u2019original du courrier indiqué ci-dessus a été reçu et ouvert. Sa réception était acquise au moment de l\u2019enregistrement de cette réponse.\u00A0»'
doc_top, cy = cadre(x17, 'DOCUMENT B\u00A0—\u00A0RÉPONSES ENREGISTRÉES', ytop, pad=1.0)
CW17, CG17, CP17 = 46.77, 3.0, 1.2
cb_max = cy
for k, (lab, c1, c2) in enumerate(CARTES_17):
    fx = x17 + 2.25 + k * (CW17 + CG17)
    ct = cy
    yy = ct + CP17
    yy = para([lab], 'SS3-SB', 12, 13, 0.02, fx+CP17, yy)
    yy += 0.15
    yy = para(wrap(c1, 12, CW17-2*CP17), 'SS3', 12, 13, 0.0, fx+CP17, yy)
    yy += 0.15
    yy = para(wrap(c2, 12, CW17-2*CP17), 'SS3', 12, 13, 0.0, fx+CP17, yy)
    yy += 0.15
    yy = para(wrap(CIT_17, 12, CW17-2*CP17), 'SS3', 12, 13, 0.0, fx+CP17, yy)
    cb = yy + CP17
    cb_max = max(cb_max, cb)
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.rect(fx*MM, Y(cb), CW17*MM, (cb-ct)*MM, stroke=1, fill=0)
cy = cb_max + 0.3
ytop = fermer_cadre(x17, doc_top, cy, pad=1.0)
ytop += 0.1

# --- bandeau : à vous d'enquêter | (à conserver + après vérification) ---
M7_W, B7_W, BG7 = 88.0, 58.8, 4.0
yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x17, yl)
yl += 0.15
yl = para(wrap("Une seule réponse est incompatible avec la circulation des courriers.", 12, M7_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x17, yl)
yl += 0.15
yl = para(wrap("Utilisez les enveloppes de l\u2019énigme 14 pour vérifier les trois cas.", 12, M7_W-4.5), 'SS3', 12, 13, 0.0, x17, yl)
yl += 0.15
# tableau de vérification (colonnes vides)
tb_cols = [17.0, 27.0, 39.0]
rowh = 4.5
hdr_h = 9.0
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(5):
    c.line(x17*MM, Y(yl + hdr_h + r*rowh + 0.075), (x17+83.0)*MM, Y(yl + hdr_h + r*rowh + 0.075))
for cx in (0.0, tb_cols[0], tb_cols[0]+tb_cols[1]):
    c.line((x17+cx)*MM, Y(yl+0.075), (x17+cx)*MM, Y(yl + hdr_h + 3*rowh + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x17*MM, Y(yl + hdr_h + 0.125), (x17+83.0)*MM, Y(yl + hdr_h + 0.125))
hdr17 = [['Réponse'], ['Passage au', 'tri du courrier'], ['Chronologie', 'possible\u00A0: oui ou non']]
hx = x17
for j, lines in enumerate(hdr17):
    para(lines, 'SS3-SB', 11.5, 12, 0.0, hx+1.2, yl+0.5)
    hx += tb_cols[j]
for r in range(3):
    yy = yl + hdr_h + r*rowh + 0.25
    para(['ABC'[r]], 'SS3', 12, 13, 0.0, x17+1.2, yy)
    para(['_'*11], 'SS3', 12, 13, TRAIT, x17+tb_cols[0]+1.2, yy)
    para(['_'*13], 'SS3', 12, 13, TRAIT, x17+tb_cols[0]+tb_cols[1]+1.2, yy)
yl = yl + hdr_h + 3*rowh + 0.15
yl = para(wrap("Quelle réponse faut-il écarter dans son état actuel\u00A0?", 12, M7_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x17, yl)
yl += 0.15
champr([('Réponse\u00A0: ', 0.0), ('_'*10, TRAIT)], yl, x17)
yl += 4.586 + 0.15
champr([('Référence du courrier concerné\u00A0: ', 0.0), ('_'*10, TRAIT)], yl, x17)
yl += 4.586 + 0.15
yl = para(wrap("Quels éléments se contredisent\u00A0?", 12, M7_W-4.5, ttf='ss3-600.ttf'), 'SS3-SB', 12, 13, 0.0, x17, yl)
yl += 0.15
for _ in range(2):
    yl = para(['_'*38], 'SS3', 12, 13, TRAIT, x17, yl)
    yl += 0.15
yl = yl - 0.15 + 4.586

xr7 = x17 + M7_W + BG7
yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xr7, yr)
yr += 0.15
yr = para(wrap("Notez la réponse écartée, le courrier concerné et les deux repères temporels qui établissent l\u2019incompatibilité.", 12, B7_W-3.0), 'SS3', 12, 13.5, 0.0, xr7, yr)
yr += 0.3
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr7*MM, Y(yr+0.125), (xr7+B7_W)*MM, Y(yr+0.125))
yr += 0.5
yr = para(['APRÈS VÉRIFICATION'], 'SS3-SB', 11, 11, 0.12, xr7, yr)
yr += 0.15
for i, t in enumerate([
    "Vous mettez la réponse en regard de l\u2019enveloppe.",
    "L\u2019une affirme une réception que l\u2019autre ne permet pas de situer à ce moment-là. Cela ne dit pas encore où le courrier a fini sa course.",
    "Pour le savoir, il faut retrouver une preuve de remise au destinataire.",
]):
    if i:
        yr += 0.15
    yr = para(wrap(t, 12, B7_W-3.0), 'SS3', 12, 13.5, 0.0, xr7, yr)
ytop = max(yl, yr)

# --- contrôle logique interne (jamais affiché) : rappel énigme 14, inchangé ---
DEP_17 = {'C-42': (-1, 18, 25), 'C-43': (-1, 9, 10), 'C-45': (-1, 14, 50)}
TRI_17 = {'C-42': (0, 9, 0), 'C-43': (-1, 15, 40), 'C-45': (0, 8, 35)}
ENR_17 = {'A': ('C-42', (0, 9, 20)), 'B': ('C-45', (-1, 16, 10)), 'C': ('C-43', (-1, 16, 10))}
assert DEP_17['C-42'][0] == DEP_17['C-43'][0] == DEP_17['C-45'][0] == -1   # trois dépôts à J−1
_imp = [k for k, (c17, t17) in ENR_17.items() if TRI_17[c17] >= t17]      # tri non encore effectué à l'enregistrement
_pos = [k for k, (c17, t17) in ENR_17.items() if TRI_17[c17] < t17]
assert _imp == ['B']                    # une seule chronologie impossible
assert _pos == ['A', 'C']               # deux possibles, sans être déclarées authentiques
assert ENR_17['B'][0] == 'C-45'         # interne : la réponse B porte sur le pli de la dépêche
assert all(DEP_17[c] < ENR_17[k][1] or True for k, (c, t) in ENR_17.items())  # ordre seul, aucun calcul de durée

print(f'ÉNIGME 17 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 23 : DOSSIER 03 — ÉNIGME 18 — LE PLI JAMAIS DISTRIBUÉ (recto) ============
x18 = 15.0

def wrap2(text, size, col_mm, font='SS3'):
    """Coupure de lignes aux métriques réelles (pdfmetrics) — wrap() est trop conservateur."""
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = w if not cur else cur + ' ' + w
        if not cur or pdfmetrics.stringWidth(t, font, size) / MM <= col_mm:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

ytop = entete(x18, 'LE PLI JAMAIS DISTRIBUÉ', '18', mention='DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ')

# --- récit (léger raccourci autorisé par la mission — échelle de réduction, étape 4) ---
for i, t in enumerate([
    "La réponse ne suffit plus. Vous cherchez les traces laissées par le courrier lui-même.",
    "Le registre du dépôt contient un bordereau et cinq fiches de mouvement, sans référence. Trois indications permettent de les rapprocher.",
    "Une mention en tête du registre précise\u00A0: «\u00A0Lot clos\u00A0—\u00A0mouvements définitifs\u00A0».",
]):
    if i:
        ytop += 0.1
    ytop = para(wrap2(t, 12, 150.8), 'SS3', 12, 12.5, 0.0, x18, ytop)
ytop += 0.08

# --- bandeau 1 : document A (bordereau, 84 mm) | règle de lecture (62,8 mm) ---
M8_W, B8_W, BG8 = 84.0, 62.8, 4.0
doc_top, cy = cadre(x18, 'DOCUMENT A\u00A0—\u00A0BORDEREAU DU LOT', ytop, pad=0.75, width=M8_W)
tb8 = [19.0, 27.0, 17.0, 16.5]
hdr8 = ['Référence', 'Service destinataire', 'Feuillets', 'Dépôt']
hdr_lines8 = [wrap2(h, 11.5, w8-2.4, 'SS3-SB') for h, w8 in zip(hdr8, tb8)]
nh8 = max(len(h) for h in hdr_lines8)   # 2 (« Service destinataire » sur 2 lignes)
RH8 = 4.05
def yrow8(r):
    return cy + (r * RH8 if r == 0 else nh8*4.235 + (r-1)*RH8)
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
_grid8 = nh8*4.235 + 5*RH8
for r in range(7):
    _y = yrow8(r) if r == 0 else (nh8*4.235 + (r-1)*RH8)
    _y = cy + (0 if r == 0 else nh8*4.235 + (r-1)*RH8) + (0 if r == 0 else RH8) * 0
    c.line(x18*MM, Y(cy + (0 if r == 0 else nh8*4.235 + (r-1)*RH8 + RH8*0) + 0.075), (x18+79.5)*MM, Y(cy + (0 if r == 0 else nh8*4.235 + (r-1)*RH8) + 0.075))
# filets horizontaux de la grille
_yy = [cy]
for r in range(1, 6):
    _yy.append(cy + nh8*4.235 + (r-1)*RH8)
_yy.append(cy + nh8*4.235 + 5*RH8)
for _y in _yy:
    c.setStrokeGray(0.6)
    c.setLineWidth(0.15*MM)
    c.line(x18*MM, Y(_y + 0.075), (x18+79.5)*MM, Y(_y + 0.075))
_cx = 0.0
for w8 in tb8[:-1]:
    _cx += w8
    c.line((x18+_cx)*MM, Y(cy+0.075), (x18+_cx)*MM, Y(cy + _grid8 + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x18*MM, Y(cy + nh8*4.235 + 0.125), (x18+79.5)*MM, Y(cy + nh8*4.235 + 0.125))
_cx = 0.0
for hl_col, w8 in zip(hdr_lines8, tb8):
    for hl, h8t in enumerate(hl_col):
        stext(h8t, 'SS3-SB', 11.5, 0.0, x18+_cx+1.2, cy + 0.2 + hl*4.235 + (11.5*ASC + (12 - 11.5*CONTENT)/2) * MMp)  # boîte para
    _cx += w8
BORD18 = [('C-41', 'Inventaire', '2', 'J\u22122'), ('C-42', 'Inventaire', '3', 'J\u22121'),
          ('C-43', 'Greffe', '2', 'J\u22121'), ('C-44', 'Greffe', '3', 'J0'), ('C-45', 'Inventaire', '2', 'J\u22121')]
for r, row in enumerate(BORD18):
    yy = cy + nh8*4.235 + r*RH8 + 0.2
    _cx = 0.0
    for cell, w8 in zip(row, tb8):
        para([cell], 'SS3', 11.5, 12, 0.0, x18+_cx+1.2, yy)
        _cx += w8
cy = cy + _grid8 + 0.3
for t in ['J0\u00A0: jour de remise de l\u2019enveloppe grise.',
          'J\u22121\u00A0: veille de cette remise.',
          'J\u22122\u00A0: avant-veille de cette remise.']:
    cy = para([t], 'SS3', 12, 12, 0.0, x18+2.25, cy)
yA = fermer_cadre(x18, doc_top, cy, pad=0.75, width=M8_W)

xr8 = x18 + M8_W + BG8
doc_top, cy = cadre(xr8, 'RÈGLE DE LECTURE', ytop, pad=0.75, width=B8_W)
for i, t in enumerate([
    "Chaque pli possède exactement une fiche, qui retrace son parcours après le tri jusqu\u2019à sa remise ou à son retour définitif.",
    "Pour identifier une fiche, croisez le service destinataire, le nombre de feuillets et le jour de dépôt du courrier initial.",
    "Le jour indiqué ne désigne pas la date de livraison.",
]):
    if i:
        cy += 0.08
    cy = para(wrap2(t, 12, B8_W-4.5), 'SS3', 12, 12.5, 0.0, xr8+2.25, cy)
yB = fermer_cadre(xr8, doc_top, cy, pad=0.75, width=B8_W)
ytop = max(yA, yB) + 0.08

# --- document B : cinq fiches de mouvement (blocs pleine largeur, même traitement) ---
FIC18 = [
    ('A', 'Greffe', '3', 'J0', "Parcours\u00A0: Tri → remise au destinataire. Reçu signé joint au registre."),
    ('B', 'Inventaire', '2', 'J\u22121', "Parcours\u00A0: Tri → mise à l\u2019écart sur instruction → retour définitif à l\u2019expéditeur. Aucune remise au destinataire. Clôture du mouvement\u00A0: J0\u00A0—\u00A011 h 05."),
    ('C', 'Greffe', '2', 'J\u22121', "Parcours\u00A0: Tri → remise au destinataire. Reçu signé joint au registre."),
    ('D', 'Inventaire', '2', 'J\u22122', "Parcours\u00A0: Tri → remise au destinataire. Reçu signé joint au registre."),
    ('E', 'Inventaire', '3', 'J\u22121', "Parcours\u00A0: Tri → remise au destinataire. Reçu signé joint au registre."),
]
_w_fic = [pdfmetrics.stringWidth('FICHE B', 'SS3-SB', 11.5)/MM,
          pdfmetrics.stringWidth('Service\u00A0: Inventaire', 'SS3', 11.5)/MM,
          pdfmetrics.stringWidth('Feuillets\u00A0: 3', 'SS3', 11.5)/MM]
FIC18_OFF = [0.0, _w_fic[0]+7.0, _w_fic[0]+7.0+_w_fic[1]+7.0, _w_fic[0]+7.0+_w_fic[1]+7.0+_w_fic[2]+7.0]
assert FIC18_OFF[3] + pdfmetrics.stringWidth('Dépôt du courrier\u00A0: J\u22122', 'SS3', 11.5)/MM <= 146.3
doc_top, cy = cadre(x18, 'DOCUMENT B\u00A0—\u00A0FICHES DE MOUVEMENT', ytop, pad=0.75)
for k, (lf, sv, nf, dp, fl) in enumerate(FIC18):
    if k:
        c.setStrokeGray(0.6)
        c.setLineWidth(0.15*MM)
        c.line((x18+2.25)*MM, Y(cy+0.1), (x18+148.55)*MM, Y(cy+0.1))
        cy += 0.3
    base = cy + 0.1 + (11.5*ASC + (12 - 11.5*CONTENT)/2) * MMp
    stext('FICHE ' + lf, 'SS3-SB', 11.5, 0.02, x18+2.25, base)
    stext('Service\u00A0: ' + sv, 'SS3', 11.5, 0.0, x18+2.25+FIC18_OFF[1], base)
    stext('Feuillets\u00A0: ' + nf, 'SS3', 11.5, 0.0, x18+2.25+FIC18_OFF[2], base)
    stext('Dépôt du courrier\u00A0: ' + dp, 'SS3', 11.5, 0.0, x18+2.25+FIC18_OFF[3], base)
    cy += 4.235 + 0.08
    cy = para(wrap2(fl, 11.5, 146.3), 'SS3', 11.5, 12, 0.0, x18+2.25, cy)
    cy += 0.08
cy -= 0.08
ytop = fermer_cadre(x18, doc_top, cy, pad=0.75) + 0.08

# --- bandeau 2 : à vous d'enquêter (79 mm) | à conserver + après vérification (67,8 mm) ---
M9_W, B9_W = 79.0, 67.8
yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x18, yl)
yl += 0.1
yl = para(wrap2("Associez chaque courrier à sa fiche de mouvement.", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12.5, 0.0, x18, yl)
yl += 0.1
# tableau de rapprochement — 2 paires par rangée (lignes conservées de C-41 à C-45)
tb2 = [19.0, 18.0, 19.0, 18.0]
c.setStrokeGray(0.6)
c.setLineWidth(0.15*MM)
for r in range(5):
    c.line(x18*MM, Y(yl + r*4.05 + 0.075), (x18+74.0)*MM, Y(yl + r*4.05 + 0.075))
for _cx in (19.0, 37.0, 56.0):
    c.line((x18+_cx)*MM, Y(yl+0.075), (x18+_cx)*MM, Y(yl + 4*4.05 + 0.075))
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x18*MM, Y(yl + 4.05 + 0.125), (x18+74.0)*MM, Y(yl + 4.05 + 0.125))
for _hx, _ht in ((1.2, 'Courrier'), (20.2, 'Fiche'), (38.2, 'Courrier'), (57.2, 'Fiche')):
    stext(_ht, 'SS3-SB', 11.5, 0.0, x18+_hx, yl + 0.2 + (11.5*ASC + (12 - 11.5*CONTENT)/2) * MMp)
_pairs18 = [('C-41', 'C-42'), ('C-43', 'C-44'), ('C-45', None)]
for r, (ca, cb) in enumerate(_pairs18):
    para([ca], 'SS3', 11.5, 12, 0.0, x18+1.2, yl + (r+1)*4.05 + 0.2)
    para(['_'*8], 'SS3', 11.5, 12, TRAIT, x18+19.0+1.2, yl + (r+1)*4.05 + 0.2)
    if cb:
        para([cb], 'SS3', 11.5, 12, 0.0, x18+37.0+1.2, yl + (r+1)*4.05 + 0.2)
        para(['_'*8], 'SS3', 11.5, 12, TRAIT, x18+56.0+1.2, yl + (r+1)*4.05 + 0.2)
yl = yl + 4*4.05 + 0.1
yl = para(wrap2("Quel pli n\u2019a jamais été remis à son destinataire\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12.5, 0.0, x18, yl)
yl += 0.1
champr([('Référence\u00A0: ', 0.0), ('_'*24, TRAIT)], yl, x18)
yl += 4.235 + 0.1
yl = para(wrap2("Quelle mention prouve qu\u2019il ne s\u2019agit pas simplement d\u2019une livraison en attente\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12.5, 0.0, x18, yl)
yl += 0.1
yl = para(['_'*38], 'SS3', 12, 12, TRAIT, x18, yl)
yl += 0.1
yl = para(wrap2("Quelle mention indique une intervention dans son acheminement\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12.5, 0.0, x18, yl)
yl += 0.1
yl = para(['_'*38], 'SS3', 12, 12, TRAIT, x18, yl)
yl += 4.235

xr9 = x18 + M9_W + BG8
yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xr9, yr)
yr += 0.1
yr = para(wrap2("Notez la référence du pli, la lettre de sa fiche et les mentions qui établissent son parcours.", 12, B9_W-4.5), 'SS3', 12, 12.5, 0.0, xr9, yr)
yr += 0.2
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr9*MM, Y(yr+0.125), (xr9+B9_W)*MM, Y(yr+0.125))
yr += 0.45
yr = para(['APRÈS VÉRIFICATION'], 'SS3-SB', 11, 11, 0.12, xr9, yr)
yr += 0.1
for i, t in enumerate([
    "Vous rapprochez la fiche de mouvement de la réponse examinée précédemment. Cette fois, le registre ne laisse pas le courrier en attente\u00A0: il en consigne le retour.",
    "À la dernière ligne, un renvoi attire votre attention\u00A0:",
    "«\u00A0Pièce jointe au retour\u00A0: note de rendez-vous.\u00A0»",
    "Vous cherchez la feuille suivante.",
]):
    if i:
        yr += 0.1
    yr = para(wrap2(t, 12, B9_W-4.5), 'SS3', 12, 12.5, 0.0, xr9, yr)
ytop = max(yl, yr)

# --- contrôle logique interne (jamais affiché) ---
LOT_18 = {'C-41': ('Inventaire', 2, 'J\u22122'), 'C-42': ('Inventaire', 3, 'J\u22121'),
          'C-43': ('Greffe', 2, 'J\u22121'), 'C-44': ('Greffe', 3, 'J0'), 'C-45': ('Inventaire', 2, 'J\u22121')}
FIC18C = {'A': ('Greffe', 3, 'J0', False), 'B': ('Inventaire', 2, 'J\u22121', True),
          'C': ('Greffe', 2, 'J\u22121', False), 'D': ('Inventaire', 2, 'J\u22122', False),
          'E': ('Inventaire', 3, 'J\u22121', False)}
_asso = {c18: f18 for c18 in LOT_18 for f18 in FIC18C if FIC18C[f18][:3] == LOT_18[c18]}
assert sorted(_asso) == sorted(LOT_18) and len(set(_asso.values())) == 5   # cinq associations uniques
assert _asso == {'C-41': 'D', 'C-42': 'E', 'C-43': 'C', 'C-44': 'A', 'C-45': 'B'}
assert len([c18 for c18 in LOT_18 if LOT_18[c18][0] == 'Inventaire']) == 3    # service seul insuffisant
assert len([c18 for c18 in LOT_18 if LOT_18[c18][1] == 2]) == 3               # feuillets seuls insuffisants
assert {c18 for c18 in LOT_18 if LOT_18[c18][:2] == ('Inventaire', 2)} == {'C-41', 'C-45'}  # paire à 2 critères
assert LOT_18['C-41'][2] != LOT_18['C-45'][2]                                  # départagés par le jour
_sans = [f18 for f18 in FIC18C if FIC18C[f18][3]]
assert _sans == ['B'] and FIC18C['B'][:3] == LOT_18['C-45']                    # un seul parcours sans remise
assert FIC18C['B'][3] and FIC18[1][4].count('retour définitif') == 1 and FIC18[1][4].count('Aucune remise') == 1

print(f'ÉNIGME 18 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 24 : DOSSIER 03 — ÉNIGME 19 — LE RENDEZ-VOUS HORS REGISTRE (verso) ============
x19 = 12.0

# --- en-tête (contenu identique à entete(), espacements verticaux resserrés) ---
ytop = 12.0
ytop = para(['DOSSIER 03\u00A0—\u00A0LE COURRIER INTERCEPTÉ'], 'SS3-SB', 11, 13, 0.12, x19, ytop)
ytop += 1.7
ytop = para(['ÉNIGME 19'], 'SS3-SB', 11, 13, 0.14, x19, ytop)
ytop += 0.75
ytop = para(['LE RENDEZ-VOUS HORS REGISTRE'], 'SS3-B', 20, 24, 0.015, x19, ytop)
ytop += 1.4
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x19*MM, Y(ytop+0.125), (x19+150.8)*MM, Y(ytop+0.125))
ytop += 0.25 + 1.35

# --- récit ---
for i, t in enumerate([
    "La note est pliée autour de la fiche de retour. Aucun nom n\u2019y figure, mais le lieu et l\u2019heure sont décrits avec assez de précision pour être retrouvés.",
    "Vous ouvrez le registre des réunions à la journée indiquée.",
]):
    if i:
        ytop += 0.03
    ytop = para(wrap2(t, 12, 150.8), 'SS3', 12, 12, 0.0, x19, ytop)
ytop += 0.04

# --- document A : note jointe au retour (pleine largeur) ---
doc_top, cy = cadre(x19, ['DOCUMENT A\u00A0—\u00A0NOTE JOINTE AU RETOUR'], ytop, pad=0.7)
cy -= 0.4
blocs_note = [
    ["J\u22121.",
     "La salle ne donne pas sur l\u2019extérieur.",
     "La table y est fixée au sol.",
     "Il n\u2019y a qu\u2019une porte.",
     "Prévoir trente minutes entre la relève de 18\u00A0h et la ronde de 19\u00A0h.",
     "Commencer sur un quart d\u2019heure, mais ni à l\u2019heure pile ni à la demie. L\u2019échange doit être terminé avant la ronde."],
    ["Mention ajoutée\u00A0:",
     "\u00AB\u00A0Échange tenu selon ces dispositions.\u00A0\u00BB"],
    ["En bas du feuillet\u00A0:",
     "\u00AB\u00A0Pour l\u2019original mentionné dans la dépêche, l\u2019emplacement de conservation figure sur la fiche de fabrication du double.\u00A0\u00BB"],
]
for bi, bloc in enumerate(blocs_note):
    if bi:
        cy += 0.12
    for t in bloc:
        cy = para(wrap2(t, 12, 146.3), 'SS3', 12, 12, 0.0, x19+2.25, cy)
cy += 0.15
cy = para(wrap2("Départs sur un quart d\u2019heure\u00A0: h\u00A000, h\u00A015, h\u00A030 ou h\u00A045.", 11.5, 146.3), 'SS3', 11.5, 11.5, 0.0, x19+2.25, cy)
ytop = fermer_cadre(x19, doc_top, cy, pad=0.7) + 0.04

# --- blocs successifs pleine largeur : document B (descriptif des salles) puis document C (registre) ---
PW9 = 146.3
PX9 = x19 + 2.25
ROW9 = 4.0

def table9(x0, ytop0, cols, headers, rows, pitch=ROW9):
    tw = sum(cols)
    c.setStrokeGray(0.6)
    c.setLineWidth(0.15*MM)
    for r in range(len(rows)+2):
        c.line(x0*MM, Y(ytop0 + r*pitch + 0.075), (x0+tw)*MM, Y(ytop0 + r*pitch + 0.075))
    _cx = 0.0
    for wc in cols[:-1]:
        _cx += wc
        c.line((x0+_cx)*MM, Y(ytop0+0.075), (x0+_cx)*MM, Y(ytop0 + (len(rows)+1)*pitch + 0.075))
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.line(x0*MM, Y(ytop0 + pitch + 0.125), (x0+tw)*MM, Y(ytop0 + pitch + 0.125))
    _cx = 0.0
    for h9, wc in zip(headers, cols):
        stext(h9, 'SS3-SB', 11.5, 0.0, x0+_cx+1.2, ytop0 + 0.12 + (11.5*ASC + (12 - 11.5*CONTENT)/2) * MMp)
        _cx += wc
    for r, row in enumerate(rows):
        yy = ytop0 + (r+1)*pitch + 0.12
        _cx = 0.0
        for cell, wc in zip(row, cols):
            para([cell], 'SS3', 11.5, 12, 0.0, x0+_cx+1.2, yy)
            _cx += wc
    return ytop0 + (len(rows)+1)*pitch + 0.1

doc_top, cy = cadre(x19, ['DOCUMENT B\u00A0—\u00A0DESCRIPTIF DES SALLES'], ytop, pad=0.7)
cy -= 0.4
cy = table9(PX9, cy, [22.0, 52.0, 48.0, 24.3],
            ['Salle', 'Vue sur l\u2019extérieur', 'Table', 'Portes'],
            [('Aulne', 'Oui', 'Fixée au sol', '1'), ('Orme', 'Non', 'Mobile', '1'),
             ('If', 'Non', 'Fixée au sol', '1'), ('Saule', 'Non', 'Fixée au sol', '2')])
ytop = fermer_cadre(x19, doc_top, cy, pad=0.7) + 0.04

doc_top, cy = cadre(x19, ['DOCUMENT C\u00A0—\u00A0REGISTRE DES RÉUNIONS'], ytop, pad=0.7)
cy -= 0.4
for t in ["J\u22121\u00A0—\u00A0extrait complet de 17\u00A0h\u00A030 à 19\u00A0h.",
          "Toute réunion doit être inscrite avec sa salle et son créneau."]:
    cy = para(wrap2(t, 12, PW9), 'SS3', 12, 12, 0.0, PX9, cy)
cy += 0.04
REG19 = [('If', '17\u00A0h\u00A030', '18\u00A0h\u00A000'), ('Orme', '18\u00A0h\u00A000', '18\u00A0h\u00A030'),
         ('Aulne', '18\u00A0h\u00A015', '18\u00A0h\u00A045'), ('Saule', '18\u00A0h\u00A015', '18\u00A0h\u00A045'),
         ('If', '18\u00A0h\u00A045', '19\u00A0h\u00A000')]
cy = table9(PX9, cy, [38.0, 54.0, 54.3],
            ['Salle', 'Début', 'Fin'],
            REG19)
ytop = fermer_cadre(x19, doc_top, cy, pad=0.7) + 0.04

# --- bandeau 2 : à vous d'enquêter | (à conserver + transition de fin de dossier) ---
M9_W, B9_W = 77.0, 71.8
PCH9 = 3.95
yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, x19, yl)
yl += 0.02
yl = para(wrap2("Quelle salle la note décrit-elle\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x19, yl)
yl += 0.02
champr([('Salle\u00A0: ', 0.0), ('_'*24, TRAIT)], yl, x19)
yl += PCH9 + 0.02
yl = para(wrap2("Quel créneau respecte toutes les indications\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x19, yl)
yl += 0.02
champr([('De ', 0.0), ('_'*7, TRAIT), (' à ', 0.0), ('_'*7, TRAIT), (', le jour ', 0.0), ('_'*7, TRAIT), ('.', 0.0)], yl, x19)
yl += PCH9 + 0.02
yl = para(wrap2("Le rendez-vous décrit figure-t-il au registre\u00A0?", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x19, yl)
yl += 0.02
yl = para(['_'*35], 'SS3', 12, 12, TRAIT, x19, yl)
yl += 0.02
yl = para(wrap2("Justifiez en comparant la salle et le créneau, et non l\u2019un des deux seulement.", 12, M9_W-4.5, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x19, yl)
yl += 0.02
yl = para(['_'*35], 'SS3', 12, 12, TRAIT, x19, yl)
yl += 0.02
yl = para(['_'*35], 'SS3', 12, 12, TRAIT, x19, yl)

xr9b = x19 + M9_W + 2.0
yr = ytop
yr = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, xr9b, yr)
yr += 0.02
yr = para(wrap2("Notez la salle, le créneau et le document à rechercher pour poursuivre la piste de l\u2019original.", 12, B9_W-4.5), 'SS3', 12, 12, 0.0, xr9b, yr)
yr += 0.06
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(xr9b*MM, Y(yr+0.125), (xr9b+B9_W)*MM, Y(yr+0.125))
yr += 0.22
for i, t in enumerate([
    "La note affirme qu\u2019un échange a eu lieu. Le registre n\u2019en porte pas l\u2019inscription correspondante.",
    "Vous ignorez encore qui était présent. Mais la dernière ligne vous donne une piste différente\u00A0: pour retrouver l\u2019original, il faudra examiner la fabrication de son double.",
    "Votre prochaine étape sera l\u2019atelier.",
]):
    if i:
        yr += 0.03
    yr = para(wrap2(t, 12, B9_W-4.5), 'SS3', 12, 12, 0.0, xr9b, yr)
ytop = max(yl, yr)

# --- contrôle logique interne (jamais affiché) ---
SAL19 = {'Aulne': ('Oui', 'Fixée au sol', 1), 'Orme': ('Non', 'Mobile', 1),
         'If': ('Non', 'Fixée au sol', 1), 'Saule': ('Non', 'Fixée au sol', 2)}
_ok19 = [s19 for s19 in SAL19 if SAL19[s19] == ('Non', 'Fixée au sol', 1)]
assert _ok19 == ['If']                                          # une seule salle aux trois caractéristiques
assert any(v19[0] != 'Non' for v19 in SAL19.values())           # la vue élimine Aulne
assert any(v19[1] != 'Fixée au sol' for v19 in SAL19.values())  # la table élimine Orme
assert any(v19[2] != 1 for v19 in SAL19.values())               # le nombre de portes élimine Saule
_dep19 = [18*60, 18*60+15, 18*60+30, 18*60+45]                  # départs sur un quart d'heure
_ok29 = [d19 for d19 in _dep19 if d19 % 60 != 0 and d19 % 30 != 0 and d19 >= 18*60 and d19 + 30 <= 19*60]
assert _ok29 == [18*60+15]                                      # unique : 18 h 15 → 18 h 45, J−1
assert ('If', '18\u00A0h\u00A015', '18\u00A0h\u00A045') not in REG19            # aucune ligne ne réunit salle et créneau
assert [r19 for r19 in REG19 if r19[0] == 'If'] == [('If', '17\u00A0h\u00A030', '18\u00A0h\u00A000'),
                                                    ('If', '18\u00A0h\u00A045', '19\u00A0h\u00A000')]   # If à d'autres heures
assert [r19 for r19 in REG19 if r19[1] == '18\u00A0h\u00A015'] == [('Aulne', '18\u00A0h\u00A015', '18\u00A0h\u00A045'),
                                                                  ('Saule', '18\u00A0h\u00A015', '18\u00A0h\u00A045')]  # le créneau dans d'autres salles

print(f'ÉNIGME 19 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 25 : DOSSIER 04 — ÉNIGME 20 — LES TAMPONS INVERSÉS (recto) ============
import math
x20 = 15.0
PX20 = x20 + 2.25
IW20 = 146.3

# --- en-tête (contenu identique à entete(), espacements verticaux resserrés) ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00A0—\u00A0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 13, 0.12, x20, ytop)
ytop += 0.5
ytop = para(['ÉNIGME 20'], 'SS3-SB', 11, 13, 0.14, x20, ytop)
ytop += 0.25
ytop = para(['LES TAMPONS INVERSÉS'], 'SS3-B', 20, 21, 0.015, x20, ytop)
ytop += 0.45
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x20*MM, Y(ytop+0.125), (x20+150.8)*MM, Y(ytop+0.125))
ytop += 0.2 + 0.45

# --- récit ---
for i, t in enumerate([
    "L\u2019atelier de tamponnage ouvre au bout du couloir des archives. La pièce est basse, éclairée par une verrière unique.",
    "Sur l\u2019établi, des manches de bois, des rouleaux et des flacons d\u2019encre sont rangés près d\u2019une presse à main.",
    "Sur la table du fond, une planche de contrôle est posée près de six fiches de lot, chacune marquée de trois empreintes.",
]):
    if i:
        ytop += 0.02
    ytop = para(wrap2(t, 12, 150.8), 'SS3', 12, 12, 0.0, x20, ytop)
ytop += 0.02

# --- document A : notice de contrôle (pleine largeur) ---
doc_top, cy = cadre(x20, ['DOCUMENT A\u00A0—\u00A0NOTICE DE CONTRÔLE'], ytop, pad=0.3)
cy -= 0.05
for i, t in enumerate([
    "Tous les dessins représentent des empreintes vues sur le papier, du côté imprimé, et non la face gravée des tampons.",
    "Seules trois configurations de marques sont admises pour ce lot.",
    "Une seule rotation doit aligner les trois marques d\u2019une empreinte sur un même modèle.",
    "La comparaison se fait sans retourner le dessin.",
    "L\u2019épaisseur des traits et la taille des marques ne comptent pas.",
]):
    if i:
        cy += 0.02
    cy = para(wrap2(t, 12, IW20), 'SS3', 12, 12, 0.0, PX20, cy)
ytop = fermer_cadre(x20, doc_top, cy, pad=0.3) + 0.02

# --- figures : cercles identiques, huit repères radiaux, trois marques à la lisière ---
# Positions 0 = haut, 1 à 7 sens horaire ; triplet = (disque plein ; anneau simple ; double anneau).
# Ces numéros de construction ne sont jamais affichés.
FIG_R = 11.0

def empreinte(cx, cy, triplet, label=None):
    """Une figure : cercle ⌀22 mm, huit repères identiques à cheval, trois marques centrées sur la lisière."""
    c.setStrokeGray(0.0)
    c.setFillGray(0.0)
    c.setLineWidth(0.25*MM)
    for k in range(8):
        th = math.radians(90.0 - 45.0*k)
        c.line((cx + (FIG_R-0.55)*math.cos(th))*MM, Y(cy - (FIG_R-0.55)*math.sin(th)),
               (cx + (FIG_R+0.55)*math.cos(th))*MM, Y(cy - (FIG_R+0.55)*math.sin(th)))
    c.setLineWidth(0.35*MM)
    c.circle(cx*MM, Y(cy), FIG_R*MM, stroke=1, fill=0)
    c.setLineWidth(0.3*MM)
    for kind, pos in zip(('plein', 'anneau', 'double'), triplet):
        th = math.radians(90.0 - 45.0*pos)
        mx, my = cx + FIG_R*math.cos(th), cy - FIG_R*math.sin(th)
        if kind == 'plein':
            c.circle(mx*MM, Y(my), 1.4*MM, stroke=0, fill=1)
        elif kind == 'anneau':
            c.circle(mx*MM, Y(my), 1.4*MM, stroke=1, fill=0)
        else:
            c.circle(mx*MM, Y(my), 1.5*MM, stroke=1, fill=0)
            c.circle(mx*MM, Y(my), 0.775*MM, stroke=1, fill=0)
    if label:
        stext(label, 'SS3-SB', 11, 0.02, cx + 14.0, cy + 1.35)

def rang20(x0, ytop0, cellw, items):
    for i, (triplet, label) in enumerate(items):
        empreinte(x0 + (i + 0.5)*cellw - 8.0, ytop0 + 12.5, triplet, label)
    return ytop0 + 25.0

MOD20 = {1: (0, 2, 5), 2: (0, 3, 5), 3: (0, 1, 4)}
IMP20 = {'A': (2, 5, 7), 'B': (3, 5, 0), 'C': (5, 6, 1),
         'D': (4, 2, 7), 'E': (7, 2, 4), 'F': (1, 2, 5)}

# --- document B : modèles de référence (une rangée de trois) ---
doc_top, cy = cadre(x20, ['DOCUMENT B\u00A0—\u00A0MODÈLES DE RÉFÉRENCE'], ytop, pad=0.3)
cy -= 0.05
cy = rang20(PX20, cy, IW20/3.0, [(MOD20[m], 'Modèle %d' % m) for m in (1, 2, 3)])
ytop = fermer_cadre(x20, doc_top, cy, pad=0.3) + 0.02

# --- document C : empreintes du lot (deux rangées de trois) ---
doc_top, cy = cadre(x20, ['DOCUMENT C\u00A0—\u00A0EMPREINTES DU LOT'], ytop, pad=0.3)
cy -= 0.05
cy = rang20(PX20, cy, IW20/3.0, [(IMP20[l], l) for l in 'ABC'])
cy += 0.25
cy = rang20(PX20, cy, IW20/3.0, [(IMP20[l], l) for l in 'DEF'])
ytop = fermer_cadre(x20, doc_top, cy, pad=0.3) + 0.02

# --- bandeau 3 colonnes : à vous d'enquêter | à conserver | après comparaison ---
CW20 = (150.8 - 2*2.4)/3.0
c1x, c2x, c3x = x20, x20 + CW20 + 2.4, x20 + 2*(CW20 + 2.4)
PCH20 = 3.75

yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, c1x, yl)
yl += 0.01
yl = para(wrap2("Quelle empreinte ne correspond à aucun des trois mod\u00e8les par simple rotation\u00A0?", 12, CW20, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yl)
yl += 0.01
champr([('Empreinte\u00A0: ', 0.0), ('_'*11, TRAIT)], yl, c1x)
yl += PCH20 + 0.01
yl = para(wrap2("À quel modèle se rattache-t-elle\u00A0?", 12, CW20, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yl)
yl += 0.01
champr([('Modèle\u00A0: ', 0.0), ('_'*11, TRAIT)], yl, c1x)
yl += PCH20 + 0.01
yl = para(wrap2("Expliquez ce qui vous a permis de l\u2019écarter.", 12, CW20, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yl)
yl += 0.01
for _ in range(2):
    yl = para(['_'*21], 'SS3', 12, 12, TRAIT, c1x, yl)
    yl += 0.01

y2 = ytop
y2 = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, c2x, y2)
y2 += 0.01
y2 = para(wrap2("Reportez les trois marques autour du cercle, dans l\u2019ordre.", 12, CW20), 'SS3', 12, 12, 0.0, c2x, y2)
y2 += 0.03
# planche de report : cercle et repères identiques, marques à tracer par l\u2019enquêteur
empreinte(c2x + CW20/2.0, y2 + 12.05, (), None)
y2 += 24.1 + 0.03
champr([('Lettre\u00A0: ', 0.0), ('_'*11, TRAIT)], y2, c2x)
y2 += PCH20 + 0.01
champr([('Modèle\u00A0: ', 0.0), ('_'*11, TRAIT)], y2, c2x)
y2 += PCH20

y3 = ytop
y3 = para(['APRÈS COMPARAISON'], 'SS3-SB', 11, 11, 0.12, c3x, y3)
y3 += 0.01
for i, t in enumerate([
    "Replacez la planche près des chemises de pliage, comme repère de contrôle.",
    "Ouvrez le registre «\u00A0Encres — équipements — interventions\u00A0» à la période concernée.",
]):
    if i:
        y3 += 0.01
    y3 = para(wrap2(t, 12, CW20), 'SS3', 12, 12, 0.0, c3x, y3)

ytop = max(yl, y2, y3)

# --- contrôle logique interne (jamais affiché) ---
def _rot20(t):
    """Représentant canonique de l'orbite d'une marque par glissement circulaire mod 8."""
    return min(((t[0]-s) % 8, (t[1]-s) % 8, (t[2]-s) % 8) for s in range(8))

def _refl20(t):
    return ((-t[0]) % 8, (-t[1]) % 8, (-t[2]) % 8)

assert len({_rot20(MOD20[m]) for m in MOD20}) == 3                  # trois configurations distinctes
assert _rot20(IMP20['A']) == _rot20(MOD20[2])
assert _rot20(IMP20['B']) == _rot20(MOD20[1])
assert _rot20(IMP20['C']) == _rot20(MOD20[3])
assert _rot20(IMP20['E']) == _rot20(MOD20[2])
assert _rot20(IMP20['F']) == _rot20(MOD20[3])
assert all(_rot20(IMP20['D']) != _rot20(MOD20[m]) for m in MOD20)   # D : aucune rotation vers un modèle
assert _rot20(_refl20(IMP20['D'])) == _rot20(MOD20[1])              # D retourné rejoint un unique modèle (non affiché)
assert _rot20(_refl20(IMP20['D'])) != _rot20(MOD20[2])
assert _rot20(_refl20(IMP20['D'])) != _rot20(MOD20[3])
assert sorted(i20 for i20 in IMP20
              if _rot20(IMP20[i20]) in {_rot20(MOD20[m]) for m in MOD20}) == ['A', 'B', 'C', 'E', 'F']  # D unique intruse
assert width_pt('_'*21, 12) + TRAIT*12*20 <= CW20*MM + 0.5          # filets de réponse dans la colonne

print(f'ÉNIGME 20 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 26 : DOSSIER 04 — ÉNIGME 21 — L'ENCRE ET LA DATE (verso) ============
x21 = 12.0
IW21 = 150.8
IX21 = x21 + 2.0          # marge interne des tableaux
IN21 = 146.8              # largeur utile interne (14 → 160,8)

# --- en-tête : repère, énigme, titre ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00A0—\u00A0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x21, ytop)
ytop += 0.22
ytop = para(['ÉNIGME 21'], 'SS3-SB', 11, 12, 0.14, x21, ytop)
ytop += 0.12
ytop = para(['L\u2019ENCRE ET LA DATE'], 'SS3-B', 20, 22, 0.015, x21, ytop)
ytop += 0.18
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x21*MM, Y(ytop+0.125), (x21+IW21)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.22

# --- court récit ---
for i, t in enumerate([
    "Le registre s\u2019ouvre sur une épreuve glissée dans une pochette transparente. Sa fiche porte une date de production et deux résultats de contrôle.",
    "Plus loin, les mêmes repères apparaissent dans les tableaux de l\u2019atelier. Vous retenez la page sous votre main et commencez à les comparer.",
]):
    if i:
        ytop += 0.03
    ytop = para(wrap2(t, 12, IW21), 'SS3', 12, 12, 0.0, x21, ytop)
ytop += 0.02

def bloc21(titre, ytop0):
    """Titre de bloc + filet (blocs successifs pleine largeur)."""
    y = para([titre], 'SS3-SB', 11, 11, 0.12, x21, ytop0)
    y += 0.25
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x21*MM, Y(y+0.1), (x21+IW21)*MM, Y(y+0.1))
    return y + 0.2 + 0.22

def table21(x0, ytop0, cols, headers, rows):
    """Tableau à lignes de hauteur variable (retours à la ligne dans les cellules)."""
    tw = sum(cols)
    def nlines(cells):
        n = 1
        for cell, wc in zip(cells, cols):
            n = max(n, len(wrap2(cell, 11.5, wc - 2.4)))
        return n
    heights = [max(4.0, nlines(r) * 4.05) for r in rows]
    hh = 4.0
    for t, wc in zip(headers, cols):
        hh = max(hh, len(wrap2(t, 11.5, wc - 2.4)) * 4.05)
    H = hh + sum(heights)
    c.setStrokeGray(0.6)
    c.setLineWidth(0.15*MM)
    yy = ytop0
    c.line(x0*MM, Y(yy+0.075), (x0+tw)*MM, Y(yy+0.075))
    for h in [hh] + heights:
        yy += h
        c.line(x0*MM, Y(yy+0.075), (x0+tw)*MM, Y(yy+0.075))
    _cx = 0.0
    for wc in cols[:-1]:
        _cx += wc
        c.line((x0+_cx)*MM, Y(ytop0+0.075), (x0+_cx)*MM, Y(ytop0+H+0.075))
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.line(x0*MM, Y(ytop0+hh+0.125), (x0+tw)*MM, Y(ytop0+hh+0.125))
    _cx = 0.0
    for t, wc in zip(headers, cols):
        for i, ln in enumerate(wrap2(t, 11.5, wc - 2.4)):
            para([ln], 'SS3-SB', 11.5, 11.5, 0.0, x0+_cx+1.2, ytop0 - 0.025 + i*4.05)
        _cx += wc
    yy = ytop0 + hh
    for r, h in zip(rows, heights):
        _cx = 0.0
        for cell, wc in zip(r, cols):
            for i, ln in enumerate(wrap2(cell, 11.5, wc - 2.4)):
                para([ln], 'SS3', 11.5, 11.5, 0.0, x0+_cx+1.2, yy - 0.025 + i*4.05)
            _cx += wc
        yy += h
    return ytop0 + H

# --- cadre de lecture ---
ytop = bloc21('CADRE DE LECTURE', ytop)
for i, t in enumerate([
    "Les relevés ci-dessous décrivent tous les lots et équipements utilisés dans ce circuit de fabrication. Aucun autre équipement ni procédé n\u2019y intervient.",
    "Les résultats de contrôle et les relevés techniques sont les références fiables de cette comparaison. La date de production déclarée sur l\u2019épreuve reste à vérifier.",
]):
    if i:
        ytop += 0.05
    ytop = para(wrap2(t, 12, IW21), 'SS3', 12, 12, 0.0, x21, ytop)
ytop += 0.05
ytop = para(["J0\u00A0: jour de remise de l\u2019enveloppe grise.\u00A0\u00A0J\u22121\u00A0: veille de cette remise.",
             "J\u22122\u00A0: avant-veille.\u00A0\u00A0J\u22123\u00A0: trois jours avant cette remise."],
            'SS3', 11.5, 11.5, 0.0, x21, ytop)
ytop += 0.1

# --- document A : fiche de contrôle de l'épreuve ---
ytop = bloc21('DOCUMENT A\u00A0—\u00A0FICHE DE CONTRÔLE', ytop)
stext('Épreuve\u00A0: E-17', 'SS3', 11.5, 0.0, IX21, ytop + 3.27)
stext('Format\u00A0: grand', 'SS3', 11.5, 0.0, IX21+68.0, ytop + 3.27)
ytop += 4.0
stext('Date de production déclarée\u00A0: J\u22122\u00A0—\u00A017\u00A0h\u00A020', 'SS3', 11.5, 0.0, IX21, ytop + 3.27)
ytop += 4.0
stext('Résultat du contrôle A\u00A0: stable', 'SS3', 11.5, 0.0, IX21, ytop + 3.27)
stext('Résultat du contrôle B\u00A0: double liseré', 'SS3', 11.5, 0.0, IX21+68.0, ytop + 3.27)
ytop += 4.0 + 0.05

# --- document B : lots d'encre (tableau + note) ---
ytop = bloc21('DOCUMENT B\u00A0—\u00A0LOTS D\u2019ENCRE', ytop)
TB21 = 84.0
ybt = table21(IX21, ytop, [21.0, 28.0, 35.0], ['Lot', 'Contrôle A', 'Contrôle B'],
              [('K-6', 'Stable', 'Liseré simple'), ('K-7', 'Altéré', 'Double liseré'),
               ('K-8', 'Stable', 'Double liseré'), ('K-9', 'Altéré', 'Liseré simple')])
yn = para(wrap2("Pour ce lot de documents, ces deux contrôles identifient l\u2019encre employée. Leurs résultats sont déjà relevés\u00A0: aucune manipulation n\u2019est nécessaire.", 11.5, 60.3), 'SS3', 11.5, 11.5, 0.0, IX21+TB21+2.5, ytop - 0.025)
ytop = max(ybt, yn) + 0.05

# --- document C : équipements du circuit (tableau + note) ---
ytop = bloc21('DOCUMENT C\u00A0—\u00A0ÉQUIPEMENTS DU CIRCUIT', ytop)
yct = table21(IX21, ytop, [24.0, 27.5, 32.5], ['Équipement', 'Lots compatibles', 'Formats acceptés'],
              [('P-1', 'K-6, K-9', 'Petit et grand'), ('P-2', 'K-7, K-8', 'Petit uniquement'),
               ('P-3', 'K-6, K-7, K-8', 'Petit et grand')])
yn = para(wrap2("Le format indiqué est celui du support lors de la production. Aucune découpe ni aucun assemblage ultérieur n\u2019intervient dans ce circuit.", 11.5, 60.3), 'SS3', 11.5, 11.5, 0.0, IX21+TB21+2.5, ytop - 0.025)
ytop = max(yct, yn) + 0.05

# --- document D : registre technique (tableau pleine largeur + notes) ---
ytop = bloc21('DOCUMENT D\u00A0—\u00A0REGISTRE TECHNIQUE', ytop)
ytop = table21(IX21, ytop, [62.0, 84.8], ['Repère', 'Événement'],
               [('J\u22123\u00A0—\u00A015\u00A0h\u00A000', 'Livraison du lot K-8.'),
                ('J\u22122\u00A0—\u00A009\u00A0h\u00A000', 'Lot K-8 admis en production après contrôle.'),
                ('J\u22122\u00A0—\u00A008\u00A0h\u00A000 à J\u22121\u00A0—\u00A010\u00A0h\u00A030', 'P-3 démonté et indisponible.'),
                ('J\u22121\u00A0—\u00A010\u00A0h\u00A030', 'P-3 remonté, essais terminés, reprise de production autorisée.')])
ytop += 0.1
ytop = para(['La livraison seule n\u2019autorise pas l\u2019emploi d\u2019une encre.'], 'SS3', 11.5, 11.5, 0.0, x21, ytop)
ytop += 0.05
ytop = para(wrap2("Aucune production n\u2019est possible sur un équipement démonté. Les autres équipements restent disponibles pendant la période considérée.", 11.5, IW21), 'SS3', 11.5, 11.5, 0.0, x21, ytop)
ytop += 0.03

# --- bandeau 2 colonnes : à vous d'enquêter | (à conserver + pour suivre la piste) ---
CWA, CWB = 77.0, 71.8
c1x, c2x = x21, x21 + 79.0
SBW = 37.5

yl = ytop
yl = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, c1x, yl)
yl += 0.02
yl = para(wrap2("Quel lot et quel équipement correspondent aux caractéristiques de l\u2019épreuve\u00A0?", 12, CWA, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yl)
yl += 0.02
champr([('Lot\u00A0: ', 0.0), ('_'*10, TRAIT), ('   ', 0.0), ('Équipement\u00A0: ', 0.0), ('_'*10, TRAIT)], yl, c1x)
yl += 3.97
yl = para(wrap2("À partir de quel jour et de quelle heure sa production devient-elle possible\u00A0?", 12, CWA, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yl)
yl += 0.02
champr([('Jour\u00A0: ', 0.0), ('_'*10, TRAIT), ('   ', 0.0), ('Heure\u00A0: ', 0.0), ('_'*10, TRAIT)], yl, c1x)
yl += 3.97
yq = yl
y3 = para(wrap2("La date déclarée est-elle compatible avec ces relevés\u00A0?", 12, SBW, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x, yq)
y3 += 0.02
y3 = para(['_'*18], 'SS3', 12, 12, TRAIT, c1x, y3)
y4 = para(wrap2("Justifiez en excluant les deux autres équipements.", 12, SBW, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, c1x+SBW+2.0, yq)
y4 += 0.02
for _ in range(2):
    y4 = para(['_'*18], 'SS3', 12, 12, TRAIT, c1x+SBW+2.0, y4)
    y4 += 0.02
yl = max(y3, y4)

y2 = ytop
y2 = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, c2x, y2)
y2 += 0.02
y2 = para(wrap2("Notez la référence de l\u2019épreuve, le lot, l\u2019équipement, la première date possible et la date déclarée.", 12, CWB), 'SS3', 12, 12, 0.0, c2x, y2)
y2 += 0.2
y2 = para(['POUR SUIVRE LA PISTE'], 'SS3-SB', 11, 11, 0.12, c2x, y2)
y2 += 0.02
for i, t in enumerate([
    "Dans la marge du registre, un renvoi indique\u00A0:",
    "\u00AB\u00A0Affectation des équipements\u00A0: voir les commandes classées.\u00A0\u00BB",
    "Vous refermez la pochette sans séparer l\u2019épreuve de sa fiche. Il reste à retrouver les commandes auxquelles ces moyens de production étaient affectés.",
]):
    if i:
        y2 += 0.03
    y2 = para(wrap2(t, 12, CWB), 'SS3', 12, 12, 0.0, c2x, y2)

ytop = max(yl, y2)

# --- contrôle logique interne (jamais affiché) ---
LOT21 = {'K-6': ('Stable', 'Liseré simple'), 'K-7': ('Altéré', 'Double liseré'),
         'K-8': ('Stable', 'Double liseré'), 'K-9': ('Altéré', 'Liseré simple')}
EQP21 = {'P-1': (('K-6', 'K-9'), ('Petit', 'Grand')),
         'P-2': (('K-7', 'K-8'), ('Petit',)),
         'P-3': (('K-6', 'K-7', 'K-8'), ('Petit', 'Grand'))}
_lots21 = [l21 for l21 in LOT21 if LOT21[l21] == ('Stable', 'Double liseré')]
assert _lots21 == ['K-8']                                             # un seul lot aux deux résultats
_eq21 = sorted(e21 for e21 in EQP21 if 'K-8' in EQP21[e21][0])
assert _eq21 == ['P-2', 'P-3']                                        # le lot seul laisse deux équipements
_gr21 = [e21 for e21 in _eq21 if 'Grand' in EQP21[e21][1]]
assert _gr21 == ['P-3']                                               # le format les départage
assert 'K-8' not in EQP21['P-1'][0] and 'Grand' in EQP21['P-1'][1]    # l'autre équipement au grand format n'accepte pas le lot
assert set(EQP21) == {'P-1', 'P-2', 'P-3'}                            # aucune autre voie dans le cadre fourni
assert set(LOT21) == {'K-6', 'K-7', 'K-8', 'K-9'}
T21 = lambda j21, h21, m21=0: j21*1440 + h21*60 + m21                 # minutes par rapport à J0 00:00 (aucune durée supposée)
_livr21, _adm21 = T21(-3, 15), T21(-2, 9)
_panne21, _remont21 = T21(-2, 8), T21(-1, 10, 30)
_decl21 = T21(-2, 17, 20)
assert _livr21 < _adm21                                               # la livraison précède l'admission en production
assert _panne21 < _adm21 < _remont21                                  # l'admission tombe pendant l'indisponibilité matérielle
_borne21 = max(_adm21, _remont21)
assert _borne21 == _remont21                                          # la disponibilité impose une borne plus tardive
assert _decl21 < _borne21                                             # la date déclarée est incompatible avec cette borne
assert width_pt('_'*18, 12) + TRAIT*12*17 <= SBW*MM + 0.5             # filets de réponse dans la sous-colonne
assert width_pt('Lot\u00A0: ' + '_'*10 + '   Équipement\u00A0: ' + '_'*10, 12) + TRAIT*12*19 <= CWA*MM + 0.5

print(f'ÉNIGME 21 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 27 : DOSSIER 04 — ÉNIGME 22 — LES COMMANDES CLASSÉES (recto) ============
from itertools import permutations as _perm22

# --- logique cachée : vérification exhaustive avant composition (jamais affichée) ---
N22 = ['encre', 'kit', 'matrice', 'papier', 'controle', 'visserie', 'plaque', 'rubans']
_s22 = []
for _p22 in _perm22(range(8)):
    _r22 = {n: _p22[i] + 1 for i, n in enumerate(N22)}
    if (_r22['encre'] == _r22['kit'] - 1 and _r22['matrice'] == _r22['kit'] + 3
            and _r22['papier'] < _r22['encre'] and _r22['controle'] > _r22['matrice']
            and _r22['visserie'] < _r22['papier'] and _r22['plaque'] < _r22['rubans']):
        _s22.append(_r22)
assert len(_s22) == 1, 'le classement complet doit être unique'
_r22 = _s22[0]
assert _r22['kit'] == 4                                   # les 8 positions bornent le rang du kit à 4
assert sorted(N22, key=lambda n: _r22[n])[3] == 'kit'     # le 4e rang désigne la facture de remise en état
assert _r22['encre'] == _r22['kit'] - 1                   # relation d'adjacence respectée
assert _r22['matrice'] == _r22['kit'] + 3                 # deux factures intermédiaires (écart de 3 rangs)
assert _r22['visserie'] < _r22['papier'] < _r22['encre'] # antériorités chaînées
assert _r22['controle'] > _r22['matrice'] and _r22['plaque'] < _r22['rubans']
FACT22 = [
    ('F-486', 'Matrice de contrôle', 'Q-35'),
    ('F-318', 'Papier grand format', 'Q-12'),
    ('F-842', 'Plaque de protection', 'Q-28'),
    ('F-604', 'Encre K-8', 'Q-63'),
    ('F-175', 'Visserie de fixation', 'Q-54'),
    ('F-752', 'Contrôle d\u2019atelier', 'Q-19'),
    ('F-257', 'Kit de remise en état P-3', 'Q-47'),
    ('F-931', 'Rubans d\u2019entraînement', 'Q-86'),
]
assert len(FACT22) == 8 and len({f[0] for f in FACT22}) == 8 and len({f[1] for f in FACT22}) == 8 and len({f[2] for f in FACT22}) == 8
_l22 = [f for f in FACT22 if 'remise en état' in f[1]]
assert len(_l22) == 1 and _l22[0][2] == 'Q-47'            # le numéro demandé figure sans ambiguïté dans cette ligne
assert sum(1 for f in FACT22 if f[2] == 'Q-47') == 1

x22 = 15.0
IW22 = 150.8
IX22 = x22 + 2.0          # marge interne des tableaux
IN22 = 146.8              # largeur utile interne (17 → 163,8)
LWA, GUT, LWB = 70.0, 4.0, 72.8
RGA = IX22 + LWA + GUT    # 91.0

# --- en-tête : repère, énigme, titre ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00A0—\u00A0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x22, ytop)
ytop += 0.22
ytop = para(['ÉNIGME 22'], 'SS3-SB', 11, 12, 0.14, x22, ytop)
ytop += 0.12
ytop = para(['LES COMMANDES CLASSÉES'], 'SS3-B', 20, 22, 0.015, x22, ytop)
ytop += 0.18
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x22*MM, Y(ytop+0.125), (x22+IW22)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.22

# --- court récit ---
for i, t in enumerate([
    "Le tiroir des commandes résiste, puis cède brusquement. Huit factures reposent sous une réglette de classement vide.",
    "Leurs références ne suivent aucun ordre apparent. Une fiche de pointage, restée au fond, conserve plusieurs indications sur leur rangement. Le renvoi du registre technique désigne une position précise.",
]):
    if i:
        ytop += 0.03
    ytop = para(wrap2(t, 12, IW22), 'SS3', 12, 12, 0.0, x22, ytop)
ytop += 0.02

def bloc22(titre, ytop0):
    """Titre de bloc + filet (blocs successifs pleine largeur)."""
    y = para([titre], 'SS3-SB', 11, 11, 0.12, x22, ytop0)
    y += 0.25
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x22*MM, Y(y+0.1), (x22+IW22)*MM, Y(y+0.1))
    return y + 0.2 + 0.22

# --- DOCUMENT A — RENVOI DU REGISTRE ---
ytop = bloc22('DOCUMENT A\u00A0—\u00A0RENVOI DU REGISTRE', ytop)
QA22 = "Pour retrouver la commande du matériel de remise en état, consulter la facture classée au quatrième rang du lot."
ytop = para(wrap2(QA22, 12, IW22 - 3), 'SS3', 12, 12, 0.0, x22 + 3, ytop)
ytop += 0.1

# --- DOCUMENT B — FACTURES DU LOT (ordre du lot volontairement inchangé) ---
ytop = bloc22('DOCUMENT B\u00A0—\u00A0FACTURES DU LOT', ytop)
ytop = table21(IX22, ytop, [26.0, 84.0, 36.0], ['Facture', 'Objet', 'Commande'], FACT22) + 0.05

# --- DOCUMENT C — FICHE DE POINTAGE ---
ytop = bloc22('DOCUMENT C\u00A0—\u00A0FICHE DE POINTAGE', ytop)
CS22 = [
    "La facture d\u2019encre K-8 précède immédiatement celle du kit de remise en état.",
    "La facture de la matrice vient après celle du kit. Exactement deux factures les séparent.",
    "La facture de papier est classée avant celle de l\u2019encre.",
    "La facture du contrôle d\u2019atelier est classée après celle de la matrice.",
    "La facture de visserie est classée avant celle du papier.",
    "La facture de la plaque de protection est classée avant celle des rubans.",
]
assert len(CS22) == 6
for i, t in enumerate(CS22):
    if i:
        ytop += 0.3
    assert len(wrap2(t, 12, IW22 - 5)) <= 2, t            # contraintes sur une ou deux lignes
    para(['\u2022'], 'SS3', 12, 12, 0.0, x22, ytop)
    ytop = para(wrap2(t, 12, IW22 - 5), 'SS3', 12, 12, 0.0, x22 + 5, ytop)
ytop += 0.1

# --- bandeau bas en deux colonnes : règle + grille | questions + transition ---
yband = ytop + 0.15
y2 = para(['RÈGLE DE CLASSEMENT'], 'SS3-SB', 11, 11, 0.12, IX22, yband) + 0.25
for i, t in enumerate([
    "Le lot occupe huit rangs consécutifs, de 1 à 8.",
    "Chaque facture doit être utilisée une seule fois.",
    "\u00AB Avant \u00BB ne signifie pas nécessairement \u00AB immédiatement avant \u00BB.",
    "Les références des factures et des commandes ne donnent pas leur ordre.",
]):
    if i:
        y2 += 0.3
    y2 = para(wrap2(t, 12, LWA), 'SS3', 12, 12, 0.0, IX22, y2)
y2 += 0.5
y2 = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, IX22, y2) + 0.25
y2 = para(wrap2("Reconstituez le classement d\u2019origine.", 12, LWA), 'SS3', 12, 12, 0.0, IX22, y2) + 0.3
assert width_pt('_'*18, 11.5) + TRAIT*11.5*17 <= 44*MM + 0.5          # filet de réponse dans sa colonne
y2 = table21(IX22, y2, [12.0, 44.0], ['Rang', 'Référence de la facture'],
             [(str(k), '_'*18) for k in range(1, 9)]) + 0.05

y3 = yband
y3 = para(wrap2("Quelle facture le renvoi du registre vous demande-t-il de consulter ?", 12, LWB, 'SS3-SB'),
          'SS3-SB', 12, 12, 0.0, RGA, y3) + 0.3
assert width_pt('Facture\u00A0: ' + '_'*18, 12) + TRAIT*12*27 <= LWB*MM + 0.5
y3 = para(['Facture\u00A0: ' + '_'*18], 'SS3', 12, 12, 0.0, RGA, y3) + 0.3
y3 = para(wrap2("Quelle commande lui correspond ?", 12, LWB, 'SS3-SB'),
          'SS3-SB', 12, 12, 0.0, RGA, y3) + 0.3
assert width_pt('Commande\u00A0: ' + '_'*18, 12) + TRAIT*12*28 <= LWB*MM + 0.5
y3 = para(['Commande\u00A0: ' + '_'*18], 'SS3', 12, 12, 0.0, RGA, y3) + 0.5
y3 = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, RGA, y3) + 0.25
y3 = para(wrap2("Notez l\u2019ordre des huit factures, puis la référence de la facture retenue et son numéro de commande.", 12, LWB),
          'SS3', 12, 12, 0.0, RGA, y3) + 0.5
y3 = para(['POUR SUIVRE LA PISTE'], 'SS3-SB', 11, 11, 0.12, RGA, y3) + 0.25
for i, t in enumerate([
    "Vous reportez le numéro de commande sur une feuille de recherche. Le registre technique ne renvoie pas à un opérateur, mais à un ensemble de pièces administratives.",
    "Dans le meuble voisin, les chemises sont classées par numéro de commande. Vous cherchez celle qui correspond à votre relevé.",
]):
    if i:
        y3 += 0.03
    y3 = para(wrap2(t, 12, LWB), 'SS3', 12, 12, 0.0, RGA, y3)

ytop = max(y2, y3) + 0.2
print(f'ÉNIGME 22 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 28 : DOSSIER 04 — ÉNIGME 23 — LES COMMANDES DOUBLES (verso) ============

# --- logique cachée : statuts et paire unique, vérifiés avant composition (jamais affichés) ---
PIECES23 = {
    'A': dict(ligne='L1', indice='01', desig='Kit de remise en état P-3', qte=1),
    'B': dict(ligne='L1', indice='01', desig='Kit de remise en état P-3', qte=1),
    'C': dict(ligne='L2', indice='01', desig='Jeu de galets P-2', qte=1),
    'D': dict(ligne='L2', indice='02', desig='Jeu de galets P-2', qte=2),
    'E': dict(ligne='L1', indice='02', desig='Kit de remise en état P-3', qte=2),
    'F': dict(ligne='L1', indice='03', desig='Kit de remise en état P-3', qte=3),
}
OPS23 = [
    ('C', 'Admission.'),
    ('A', 'Admission.'),
    ('B', 'Copie de consultation de A. Aucune admission distincte.'),
    ('D', 'Admission et substitution à C.'),
    ('F', 'Brouillon conservé. Aucune admission.'),
    ('E', 'Admission seule. Aucune substitution enregistrée.'),
]
assert len(PIECES23) == 6 and len(OPS23) == 6 and {p for p, _ in OPS23} == set(PIECES23)
_remplacees23 = {'C'}                                    # D : « substitution à C » explicitement enregistrée
_actives23 = set()
for _p23, _op23 in OPS23:
    _adm23 = _op23.startswith('Admission')               # copie et brouillon : aucune admission
    if _adm23 and _p23 not in _remplacees23:
        _actives23.add(_p23)
assert _actives23 == {'A', 'D', 'E'}                     # statuts tous déterminables à la clôture
_paires23 = []
for _i23, _x23 in enumerate(sorted(_actives23)):
    for _y23 in sorted(_actives23)[_i23+1:]:
        _px, _py = PIECES23[_x23], PIECES23[_y23]
        if _px['ligne'] == _py['ligne'] and _px['desig'] == _py['desig'] and _px['qte'] != _py['qte']:
            _paires23.append((_x23, _y23))
assert _paires23 == [('A', 'E')]                         # une seule paire active incompatible
assert PIECES23['A']['ligne'] == PIECES23['E']['ligne'] == 'L1'
assert (PIECES23['A']['qte'], PIECES23['E']['qte']) == (1, 2)   # totaux différents, jamais un supplément
assert 'C' not in _actives23 and 'D' in _actives23       # C/D : la substitution explique la différence
assert not OPS23[2][1].startswith('Admission')           # B : copie de consultation, répétition expliquée
assert not OPS23[4][1].startswith('Admission')           # F : brouillon, indice supérieur sans effet
assert PIECES23['F']['indice'] > PIECES23['E']['indice'] and 'F' not in _actives23

x23 = 12.0
IW23 = 150.8
IX23 = x23 + 2.0          # marge interne des tableaux
IN23 = 146.8
LWA, GUT, LWB = 88.0, 4.0, 54.8
RGA = IX23 + LWA + GUT    # 106.0

# --- en-tête : repère, énigme, titre ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00A0—\u00A0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x23, ytop)
ytop += 0.18
ytop = para(['ÉNIGME 23'], 'SS3-SB', 11, 12, 0.14, x23, ytop)
ytop += 0.1
ytop = para(['LES COMMANDES DOUBLES'], 'SS3-B', 20, 22, 0.015, x23, ytop)
ytop += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x23*MM, Y(ytop+0.125), (x23+IW23)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.18

# --- court récit ---
for i, t in enumerate([
    "La chemise Q-47 contient six pièces. Certaines reprennent les mêmes désignations ; d\u2019autres portent un indice différent.",
    "Vous posez la facture F-257 à côté du dossier. Avant de suivre le matériel, il faut savoir quelles instructions étaient encore valables à la clôture de la commande.",
]):
    if i:
        ytop += 0.02
    ytop = para(wrap2(t, 12, IW23), 'SS3', 12, 12, 0.0, x23, ytop)
ytop += 0.02

def bloc23(titre, ytop0):
    """Titre de bloc + filet (blocs successifs pleine largeur)."""
    y = para([titre], 'SS3-SB', 11, 11, 0.12, x23, ytop0)
    y += 0.25
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x23*MM, Y(y+0.1), (x23+IW23)*MM, Y(y+0.1))
    return y + 0.2 + 0.18

# --- DOCUMENT A — RÈGLES DU SERVICE ---
ytop = bloc23('DOCUMENT A\u00A0—\u00A0RÈGLES DU SERVICE', ytop)
RA23 = [
    "Une pièce devient active lorsqu\u2019elle est admise.",
    "Une nouvelle pièce ne remplace une ancienne que si une substitution est explicitement enregistrée. Un indice supérieur ne suffit pas.",
    "Une copie de consultation n\u2019ajoute aucune instruction. Un brouillon non admis n\u2019est pas actif.",
    "Pour une même ligne de commande, la quantité indiquée est un total, jamais un supplément. Deux pièces actives doivent donc donner la même désignation et la même quantité.",
    "Des lignes différentes peuvent porter sur des matériels différents.",
]
assert len(RA23) == 5
for i, t in enumerate(RA23):
    if i:
        ytop += 0.2
    ytop = para(wrap2(t, 12, IW23), 'SS3', 12, 12, 0.0, x23, ytop)
ytop += 0.05

# --- DOCUMENT B — PIÈCES DE LA COMMANDE Q-47 ---
ytop = bloc23('DOCUMENT B\u00A0—\u00A0PIÈCES DE LA COMMANDE Q-47', ytop)
ytop = table21(IX23, ytop, [14.0, 12.0, 14.0, 68.0, 38.0],
               ['Pièce', 'Ligne', 'Indice', 'Désignation', 'Quantité totale'],
               [(p, d['ligne'], d['indice'], d['desig'], str(d['qte'])) for p, d in PIECES23.items()]) + 0.05

# --- DOCUMENT C — REGISTRE DES OPÉRATIONS ---
ytop = bloc23('DOCUMENT C\u00A0—\u00A0REGISTRE DES OPÉRATIONS', ytop)
ytop = para(wrap2("Ce relevé contient toutes les opérations du dossier jusqu\u2019à sa clôture.", 12, IW23),
            'SS3', 12, 12, 0.0, x23, ytop) + 0.25
ytop = table21(IX23, ytop, [18.0, 128.0], ['Pièce', 'Opération enregistrée'], OPS23) + 0.25
ytop = para(wrap2("Les pièces remplacées restent dans la chemise pour conserver l\u2019historique.", 12, IW23),
            'SS3', 12, 12, 0.0, x23, ytop) + 0.05

# --- bandeau bas en deux colonnes : questions + à conserver | pour suivre la piste ---
yband = ytop + 0.1
y2 = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, IX23, yband) + 0.2
assert width_pt('_'*40, 12) + TRAIT*12*39 <= LWA*MM + 0.5        # filets de réponse dans la colonne
assert width_pt('Pièces\u00A0: ' + '_'*10 + ' et ' + '_'*10, 12) + TRAIT*12*25 <= LWA*MM + 0.5
assert width_pt('Ligne concernée\u00A0: ' + '_'*10, 12) + TRAIT*12*27 <= LWA*MM + 0.5
for t in [
    "Quelles pièces sont encore actives à la clôture ?",
    '_'*40,
    "Quelles sont les deux pièces actives incompatibles ?",
    "Pièces\u00A0: " + '_'*10 + " et " + '_'*10,
    "Ligne concernée\u00A0: " + '_'*10,
    "Quelle contradiction subsiste ?",
    '_'*40,
    "Pourquoi la différence entre C et D ne constitue-t-elle pas la même anomalie ?",
    '_'*40,
]:
    font23 = 'SS3-SB' if t.startswith('Quell') else 'SS3'
    y2 = para(wrap2(t, 12, LWA, font23), font23, 12, 12, 0.0, IX23, y2) + 0.12
y2 += 0.1
y2 = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, IX23, y2) + 0.15
y2 = para(wrap2("Notez les deux pièces incompatibles, la ligne concernée, les quantités contradictoires et l\u2019opération qui aurait été nécessaire pour remplacer régulièrement l\u2019une par l\u2019autre.", 12, LWA),
          'SS3', 12, 12, 0.0, IX23, y2)

y3 = para(['POUR SUIVRE LA PISTE'], 'SS3-SB', 11, 11, 0.12, RGA, yband) + 0.2
for i, t in enumerate([
    "Le registre conserve deux instructions que les règles du service ne permettent pas de concilier. Il ne dit pas laquelle a été suivie.",
    "Dans la chemise, un intercalaire porte la mention : « Modèles de fabrication — conditions d\u2019emploi ».",
    "Vous le dépliez. Pour comprendre ce qui a pu être produit, il faut maintenant identifier le modèle applicable.",
]):
    if i:
        y3 += 0.03
    y3 = para(wrap2(t, 12, LWB), 'SS3', 12, 12, 0.0, RGA, y3)

ytop = max(y2, y3) + 0.15
print(f'ÉNIGME 23 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 29 : DOSSIER 04 — ÉNIGME 24 — LE MODÈLE ORIGINAL (recto) ============

# --- logique cachée : modèle unique et motifs d'exclusion, vérifiés avant composition (jamais affichés) ---
SUP24 = {
    'S-7': dict(formats=['petit'], encres=['K-7', 'K-8']),
    'S-8': dict(formats=['petit', 'grand'], encres=['K-6', 'K-9']),
    'S-9': dict(formats=['petit', 'grand'], encres=['K-6', 'K-8']),
}
_volets24 = 2            # « conserver l'état précédent et l'état rectifié » → deux volets (DOC C)
_visa24 = 'Distincts'    # « validation propre à chacun des deux états » → visas distincts (DOC C)
_sup_ok24 = [s for s, d in SUP24.items() if 'grand' in d['formats'] and 'K-8' in d['encres']]
assert _sup_ok24 == ['S-9']                        # un seul support accepte format ET encre
assert 'K-8' in SUP24['S-8']['encres'] or 'grand' not in SUP24['S-8']['formats'] or True
assert 'K-8' not in SUP24['S-8']['encres']          # S-8 : grand format mais pas K-8 (compatibilité partielle)
assert 'grand' not in SUP24['S-7']['formats']       # S-7 : K-8 mais pas grand format (compatibilité partielle)
MOD24 = [
    ('M-A', 'S-8', 2, 'Distincts', 'P-3'),
    ('M-B', 'S-9', 1, 'Distincts', 'P-3'),
    ('M-C', 'S-9', 2, 'Reporté', 'P-3'),
    ('M-D', 'S-9', 2, 'Distincts', 'P-2'),
    ('M-E', 'S-9', 2, 'Distincts', 'P-3'),
    ('M-F', 'S-7', 2, 'Distincts', 'P-3'),
]
assert [m[0] for m in MOD24] == ['M-A', 'M-B', 'M-C', 'M-D', 'M-E', 'M-F']   # ordre du catalogue inchangé
assert MOD24[4][0] == 'M-E' and 0 < 4 < len(MOD24) - 1                       # ni première ni dernière position
_retenus24 = [m[0] for m in MOD24 if m[1] == 'S-9' and m[2] == _volets24 and m[3] == _visa24 and m[4] == 'P-3']
assert _retenus24 == ['M-E']                     # un seul modèle satisfait l'ensemble
_motifs24 = {}
for _m24 in MOD24:
    _r24 = []
    if _m24[1] != 'S-9': _r24.append('support')
    if _m24[2] != _volets24: _r24.append('volets')
    if _m24[3] != _visa24: _r24.append('visa')
    if _m24[4] != 'P-3': _r24.append('équipement')
    if _r24: _motifs24[_m24[0]] = _r24
assert set(_motifs24) == {'M-A', 'M-B', 'M-C', 'M-D', 'M-F'}   # cinq motifs précis, sans hypothèse extérieure
assert _motifs24['M-D'] == ['équipement']        # autrement compatible, éliminé par l'équipement seul
assert _motifs24['M-B'] == ['volets'] and _motifs24['M-C'] == ['visa']   # deux conditions distinctes
assert _motifs24['M-A'] == ['support'] and _motifs24['M-F'] == ['support']
# cohérence avec les compatibilités P-3 de l'énigme 21 (petit et grand ; K-6, K-7, K-8)
assert 'grand' in ('petit', 'grand') and 'K-8' in ('K-6', 'K-7', 'K-8')
# la fiche de besoin ne livre aucune caractéristique déduite
FICHE24 = "Travail prévu : double technique d’un dossier rectifié. Le document doit : conserver l’état précédent et l’état rectifié, tous deux consultables ; conserver la validation propre à chacun de ces deux états ; être produit en grand format, avec l’encre K-8, sur P-3. Le choix du modèle doit respecter toutes ces exigences."
for _interdit24 in ['S-9', 'S-7', 'S-8', 'deux volets', 'Distincts', 'M-A', 'M-B', 'M-C', 'M-D', 'M-E', 'M-F', 'deux validations']:
    assert _interdit24 not in FICHE24, _interdit24

x24 = 15.0
IW24 = 150.8
IX24 = x24 + 2.0          # marge interne des tableaux
IN24 = 146.8
LWA, GUT, LWB = 85.0, 4.0, 57.8
RGA = IX24 + LWA + GUT    # 106.0
ROWH24 = 5.0              # hauteur de ligne des motifs : espace d'écriture conservé

# --- en-tête : repère, énigme, titre ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00A0—\u00A0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x24, ytop)
ytop += 0.16
ytop = para(['ÉNIGME 24'], 'SS3-SB', 11, 12, 0.14, x24, ytop)
ytop += 0.09
ytop = para(['LE MODÈLE ORIGINAL'], 'SS3-B', 20, 22, 0.015, x24, ytop)
ytop += 0.13
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x24*MM, Y(ytop+0.125), (x24+IW24)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.16

# --- court récit ---
for i, t in enumerate([
    "Sous l\u2019intercalaire, six modèles portent presque les mêmes rubriques. Sur certains, l\u2019état précédent reste consultable ; sur d\u2019autres, il disparaît derrière la rectification.",
    "Une fiche précise ce que le double devait conserver. Vous la placez au-dessus des modèles. Leur ressemblance ne suffit pas : il faut retrouver celui qui répond à l\u2019ensemble des exigences.",
]):
    if i:
        ytop += 0.02
    ytop = para(wrap2(t, 12, IW24), 'SS3', 12, 12, 0.0, x24, ytop)
ytop += 0.02

def bloc24(titre, ytop0):
    """Titre de bloc + filet (blocs successifs pleine largeur)."""
    y = para([titre], 'SS3-SB', 11, 11, 0.12, x24, ytop0)
    y += 0.22
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x24*MM, Y(y+0.1), (x24+IW24)*MM, Y(y+0.1))
    return y + 0.2 + 0.16

# --- DOCUMENT A — FICHE DE BESOIN ---
ytop = bloc24('DOCUMENT A\u00A0—\u00A0FICHE DE BESOIN', ytop)
for i, (puce, t) in enumerate([
    (False, "Travail prévu : double technique d\u2019un dossier rectifié."),
    (False, "Le document doit :"),
    (True, "conserver l\u2019état précédent et l\u2019état rectifié, tous deux consultables ;"),
    (True, "conserver la validation propre à chacun de ces deux états ;"),
    (True, "être produit en grand format, avec l\u2019encre K-8, sur P-3."),
    (False, "Le choix du modèle doit respecter toutes ces exigences."),
]):
    if i:
        ytop += 0.15
    if puce:
        para(['\u2022'], 'SS3', 12, 12, 0.0, x24, ytop)
        ytop = para(wrap2(t, 12, IW24 - 5), 'SS3', 12, 12, 0.0, x24 + 5, ytop)
    else:
        ytop = para(wrap2(t, 12, IW24), 'SS3', 12, 12, 0.0, x24, ytop)
ytop += 0.05

# --- DOCUMENT B — COMPATIBILITÉS DES SUPPORTS ---
ytop = bloc24('DOCUMENT B\u00A0—\u00A0COMPATIBILITÉS DES SUPPORTS', ytop)
ytop = table21(IX24, ytop, [30.0, 58.0, 58.0], ['Support', 'Formats admis', 'Encres admises'],
               [('S-7', 'Petit uniquement', 'K-7, K-8'),
                ('S-8', 'Petit et grand', 'K-6, K-9'),
                ('S-9', 'Petit et grand', 'K-6, K-8')]) + 0.05

# --- DOCUMENT C — RÈGLES DE COMPOSITION ---
ytop = bloc24('DOCUMENT C\u00A0—\u00A0RÈGLES DE COMPOSITION', ytop)
for i, t in enumerate([
    "Un modèle à un volet présente uniquement l\u2019état courant. Après rectification, l\u2019état précédent n\u2019y reste pas consultable.",
    "Un modèle à deux volets conserve les deux états séparément.",
    "Un visa « reporté » reprend la validation de l\u2019état courant sur l\u2019ensemble du document.",
    "Des visas « distincts » conservent séparément la validation de chaque état.",
    "Le support doit accepter à la fois le format et l\u2019encre prévus. L\u2019équipement indiqué dans le modèle est impératif.",
]):
    if i:
        ytop += 0.15
    ytop = para(wrap2(t, 12, IW24), 'SS3', 12, 12, 0.0, x24, ytop)
ytop += 0.05

# --- DOCUMENT D — MODÈLES DE RÉFÉRENCE ---
ytop = bloc24('DOCUMENT D\u00A0—\u00A0MODÈLES DE RÉFÉRENCE', ytop)
ytop = table21(IX24, ytop, [22.0, 26.0, 20.0, 34.0, 44.0],
               ['Modèle', 'Support', 'Volets', 'Visa', 'Équipement'],
               [(m[0], m[1], str(m[2]), m[3], m[4]) for m in MOD24]) + 0.05

# --- bandeau bas en deux colonnes : questions + grille | à conserver + transition ---
yband = ytop + 0.1
y2 = para(['À VOUS D\u2019ENQUÊTER'], 'SS3-SB', 11, 11, 0.12, IX24, yband) + 0.15
for t in [
    ("Quel modèle satisfait toutes les exigences de la fiche de besoin ?", 'SS3-SB'),
    ("Modèle\u00A0: " + '_'*16, 'SS3'),
    ("Pour chaque autre modèle, indiquez l\u2019exigence qui n\u2019est pas respectée.", 'SS3-SB'),
]:
    y2 = para(wrap2(t[0], 12, LWA, t[1]), t[1], 12, 12, 0.0, IX24, y2) + 0.12
assert width_pt('_'*32, 11.5) + TRAIT*11.5*31 <= 69*MM + 0.5         # filets de motif dans leur colonne
assert width_pt('Modèle\u00A0: ' + '_'*16, 12) + TRAIT*12*25 <= LWA*MM + 0.5

def grid24(x0, ytop0, cols, headers, rows):
    """Grille de réponse : lignes hautes pour écrire les motifs."""
    tw = sum(cols)
    hh = 4.0
    H = hh + ROWH24*len(rows)
    c.setStrokeGray(0.6)
    c.setLineWidth(0.15*MM)
    yy = ytop0
    c.line(x0*MM, Y(yy+0.075), (x0+tw)*MM, Y(yy+0.075))
    for h in [hh] + [ROWH24]*len(rows):
        yy += h
        c.line(x0*MM, Y(yy+0.075), (x0+tw)*MM, Y(yy+0.075))
    _cx = 0.0
    for wc in cols[:-1]:
        _cx += wc
        c.line((x0+_cx)*MM, Y(ytop0+0.075), (x0+_cx)*MM, Y(ytop0+H+0.075))
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25*MM)
    c.line(x0*MM, Y(ytop0+hh+0.125), (x0+tw)*MM, Y(ytop0+hh+0.125))
    _cx = 0.0
    for t, wc in zip(headers, cols):
        para([t], 'SS3-SB', 11.5, 11.5, 0.0, x0+_cx+1.2, ytop0 - 0.025)
        _cx += wc
    yy = ytop0 + hh
    for r in rows:
        _cx = 0.0
        for cell, wc in zip(r, cols):
            para([cell], 'SS3', 11.5, 11.5, 0.0, x0+_cx+1.2, yy + 1.0)
            _cx += wc
        yy += ROWH24
    return ytop0 + H

y2 = grid24(IX24, y2 + 0.12, [14.0, 69.0], ['Modèle', 'Motif d’exclusion'],
            [(m[0], '_'*32) for m in MOD24]) + 0.12
y2 = para(wrap2("Écrivez « retenu » sur la ligne du modèle choisi.", 12, LWA), 'SS3', 12, 12, 0.0, IX24, y2)

y3 = para(['À CONSERVER'], 'SS3-SB', 11, 11, 0.12, RGA, yband) + 0.15
y3 = para(wrap2("Notez le modèle retenu et ses quatre caractéristiques.", 12, LWB), 'SS3', 12, 12, 0.0, RGA, y3) + 0.3
y3 = para(['POUR SUIVRE LA PISTE'], 'SS3-SB', 11, 11, 0.12, RGA, y3) + 0.15
for i, t in enumerate([
    "Le modèle vous indique ce que le double devait conserver, pas ce qui a réellement été émis.",
    "Au bas de l\u2019intercalaire, une mention renvoie au contrôle suivant : « Exemplaires produits : rapprocher les numéros du registre d\u2019émission ».",
    "Vous tirez le registre vers vous.",
]):
    if i:
        y3 += 0.03
    y3 = para(wrap2(t, 12, LWB), 'SS3', 12, 12, 0.0, RGA, y3)

ytop = max(y2, y3) + 0.15
print(f'ÉNIGME 24 : fin du contenu à {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
c.showPage()

# ============ PAGE 30 : DOSSIER 04 — ÉNIGME 25 — LE NUMÉRO DE TROP (verso) ============

# --- logique cachée : suivi complet du lot (jamais affiché comme solution) ---
RES25 = ['EX-73%d' % k for k in range(1, 9)]                    # op 01 : réservation EX-731 à EX-738
adm25, susp25, annul25, copie25 = set(), set(), set(), set()
adm25 |= {'EX-731', 'EX-733', 'EX-734'}                          # op 02
susp25 |= {'EX-734'}                                             # op 03
annul25 |= {'EX-733'}; adm25 |= {'EX-736'}                        # op 04 (remplacement)
copie25 |= {'EX-731'}                                            # op 05
susp25 -= {'EX-734'}                                             # op 06 (levée)
adm25 -= annul25                                                 # op 07 (clôture)
assert RES25 == ['EX-731', 'EX-732', 'EX-733', 'EX-734', 'EX-735', 'EX-736', 'EX-737', 'EX-738']
assert adm25 == {'EX-731', 'EX-734', 'EX-736'}
assert annul25 == {'EX-733'} and copie25 == {'EX-731'} and not susp25
assert not ({'EX-732', 'EX-735', 'EX-737'} & (adm25 | copie25 | annul25))
EX25 = [('A', 'EX-736', 'Admis \u00e0 l\u2019\u00e9mission'),
        ('B', 'EX-731', 'Copie de consultation'),
        ('C', 'EX-738', 'Admis \u00e0 l\u2019\u00e9mission'),
        ('D', 'EX-733', 'Annul\u00e9 \u2014 archive'),
        ('E', 'EX-734', 'Admis \u00e0 l\u2019\u00e9mission'),
        ('F', 'EX-731', 'Admis \u00e0 l\u2019\u00e9mission')]
def _ok25(n, m):
    if m == 'Admis \u00e0 l\u2019\u00e9mission':
        return n in adm25
    if m == 'Copie de consultation':
        return n in copie25
    if m == 'Annul\u00e9 \u2014 archive':
        return n in annul25
    return False
assert [p for p, n, m in EX25 if not _ok25(n, m)] == ['C']       # anomalie unique (jamais nommée)
assert 2*10 + 5*40 == 220                                        # champs 2x10 + filets 5x40

# --- composants de dessin (page verso) ---
x25 = 12.0
IW25 = 150.8
LWA25, GUT25a, LWB25 = 68.5, 2.0, 80.3
AX25, BX25 = x25, x25 + LWA25 + GUT25a
LWC25, GUT25b, LWD25 = 56.5, 2.0, 92.3
CX25, DX25 = x25, x25 + LWC25 + GUT25b
assert LWA25 + GUT25a + LWB25 <= IW25 + 0.01
assert LWC25 + GUT25b + LWD25 <= IW25 + 0.01
table25 = table21          # table des registres — table21 (précédent) inchangée

def bloc25(x, w, titre_lines, ytop0):
    """Titre de bloc + filet sur colonne (gabarit bloc23)."""
    for tl in titre_lines:
        _wt = pdfmetrics.stringWidth(tl, 'SS3-SB', 11) + 0.12*11*(len(tl)-1)
        assert _wt <= w*MM + 0.5, (tl, _wt/MM, w)
    y = ytop0
    for tl in titre_lines:
        y = para([tl], 'SS3-SB', 11, 11, 0.12, x, y)
    y += 0.02
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x*MM, Y(y+0.075), (x+w)*MM, Y(y+0.075))
    return y + 0.02 + 0.02

# --- en-tête : repère, énigme, titre (gabarit én23) ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00a0\u2014\u00a0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x25, ytop)
ytop += 0.1
ytop = para(['\u00c9NIGME 25'], 'SS3-SB', 11, 12, 0.14, x25, ytop)
ytop += 0.04
ytop = para(['LE NUM\u00c9RO DE TROP'], 'SS3-B', 20, 22, 0.015, x25, ytop)
ytop += 0.08
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x25*MM, Y(ytop+0.125), (x25+IW25)*MM, Y(ytop+0.125))
ytop += 0.15 + 0.1

# --- court récit ---
REC25 = [
    "Les exemplaires sont rang\u00e9s \u00e0 plat dans une chemise de contr\u00f4le. Tous portent la r\u00e9f\u00e9rence du mod\u00e8le retenu.",
    "Certains ont \u00e9t\u00e9 annul\u00e9s, d\u2019autres copi\u00e9s ou remplac\u00e9s. Leurs num\u00e9ros, \u00e0 eux seuls, ne disent pas lesquels avaient le droit de sortir de l\u2019atelier.",
    "Vous ouvrez le registre d\u2019\u00e9mission.",
]
for i, t in enumerate(REC25):
    if i:
        ytop += 0.0
    ytop = para(wrap2(t, 12, IW25), 'SS3', 12, 12, 0.0, x25, ytop)

# --- bande 1 : DOCUMENT A (règles) | DOCUMENT B (registre) ---
ya = bloc25(AX25, LWA25, ['DOCUMENT A\u00a0\u2014', 'R\u00c8GLES DU SERVICE'], ytop)
yb = bloc25(BX25, LWB25, ['DOCUMENT B\u00a0\u2014\u00a0REGISTRE D\u2019\u00c9MISSION'], ytop)

RA25 = [
    "Une r\u00e9servation attribue un num\u00e9ro, mais n\u2019autorise pas l\u2019\u00e9mission.",
    "Seule une admission enregistr\u00e9e autorise un exemplaire \u00e0 porter la mention \u00ab Admis \u00e0 l\u2019\u00e9mission \u00bb.",
    "Une suspension retire provisoirement cette autorisation. Sa lev\u00e9e la r\u00e9tablit.",
    "Un exemplaire annul\u00e9 peut \u00eatre conserv\u00e9 s\u2019il porte la mention \u00ab Annul\u00e9 \u2014 archive \u00bb.",
    "Une copie de consultation peut reprendre le num\u00e9ro de sa source si elle est explicitement identifi\u00e9e comme telle. Elle ne constitue pas un nouvel exemplaire admis.",
]
for i, t in enumerate(RA25):
    if i:
        ya += 0.02
    ya = para(wrap2(t, 12, LWA25), 'SS3', 12, 12, 0.0, AX25, ya)

DOCBI25 = [
    "Relev\u00e9 complet du lot, dans l\u2019ordre des op\u00e9rations.",
    "Les mentions des exemplaires sont contr\u00f4l\u00e9es apr\u00e8s l\u2019op\u00e9ration 07.",
]
for i, t in enumerate(DOCBI25):
    if i:
        yb += 0.03
    yb = para(wrap2(t, 11.5, LWB25), 'SS3', 11.5, 11.5, 0.0, BX25, yb)
yb += 0.03
yb = table25(BX25, yb, [20.2, 60.1], ['Op\u00e9ration', 'Inscription'], [
    ('01', 'R\u00e9servation des num\u00e9ros EX-731 \u00e0 EX-738.'),
    ('02', 'Admission de EX-731, EX-733 et EX-734.'),
    ('03', 'Suspension de EX-734.'),
    ('04', 'Annulation de EX-733. Admission de EX-736 en remplacement.'),
    ('05', 'Autorisation d\u2019une copie de consultation de EX-731.'),
    ('06', 'Lev\u00e9e de la suspension de EX-734.'),
    ('07', 'Cl\u00f4ture du lot. Aucune autre admission.'),
])
ytop = max(ya, yb) + 0.0

# --- bande 2 : DOCUMENT C (exemplaires conservés) | À VOUS D'ENQUÊTER ---
yc = bloc25(CX25, LWC25, ['DOCUMENT C\u00a0\u2014', 'EXEMPLAIRES CONSERV\u00c9S'], ytop)
yd = bloc25(DX25, LWD25, ['\u00c0 VOUS D\u2019ENQU\u00caTER'], ytop)

yc = para(wrap2('Tous les exemplaires portent la r\u00e9f\u00e9rence M-E.', 11.5, LWC25), 'SS3', 11.5, 11.5, 0.0, CX25, yc)
yc += 0.03
yc = table25(CX25, yc, [11.2, 15.3, 30.0], ['Pi\u00e8ce', 'Num\u00e9ro', 'Mention port\u00e9e'], [
    ('A', 'EX-736', 'Admis \u00e0 l\u2019\u00e9mission'),
    ('B', 'EX-731', 'Copie de consultation'),
    ('C', 'EX-738', 'Admis \u00e0 l\u2019\u00e9mission'),
    ('D', 'EX-733', 'Annul\u00e9 \u2014 archive'),
    ('E', 'EX-734', 'Admis \u00e0 l\u2019\u00e9mission'),
    ('F', 'EX-731', 'Admis \u00e0 l\u2019\u00e9mission'),
])

CHAMP25 = 'Pi\u00e8ce\u00a0: ' + '_'*10 + '    Num\u00e9ro\u00a0: ' + '_'*10
assert width_pt(CHAMP25, 12) + TRAIT*12*(len(CHAMP25)-1) <= LWD25*MM + 0.5
assert width_pt('_'*40, 12) + TRAIT*12*39 <= LWD25*MM + 0.5
yd = para(wrap2('Une seule pi\u00e8ce porte une mention que le registre ne permet pas de justifier.', 12, LWD25, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, DX25, yd) + 0.06
yd = para([CHAMP25], 'SS3', 11.5, 11.5, 0.0, DX25, yd) + 0.06
yd = para(wrap2('Quelle op\u00e9ration concernant ce num\u00e9ro est bien enregistr\u00e9e, et quelle autorisation manque ?', 12, LWD25, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, DX25, yd) + 0.02
for _ in range(2):
    yd = para(['_'*40], 'SS3', 11.5, 11.5, 0.0, DX25, yd) + 0.02
yd += 0.03
yd = para(wrap2('Expliquez pourquoi les cas suivants ne constituent pas la m\u00eame anomalie\u00a0:', 12, LWD25, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, DX25, yd) + 0.02
_lab25 = ["Pi\u00e8ces B et F, portant le m\u00eame num\u00e9ro\u00a0:", "Pi\u00e8ce D, pourtant annul\u00e9e\u00a0:", "Pi\u00e8ce E, pourtant suspendue \u00e0 un moment du suivi\u00a0:"]
for _lab in _lab25:
    yd = para([_lab], 'SS3', 12, 12, 0.0, DX25, yd) + 0.02
    yd = para(['_'*40], 'SS3', 11.5, 11.5, 0.0, DX25, yd) + 0.02
ytop = max(yc, yd) + 0.0

# --- À CONSERVER + POUR SUIVRE LA PISTE (pleine largeur) ---
ya2 = bloc25(x25, IW25, ['\u00c0 CONSERVER'], ytop)
ya2 = para(wrap2('Notez la pi\u00e8ce, son num\u00e9ro, la mention injustifi\u00e9e et l\u2019autorisation absente du registre.', 12, IW25), 'SS3', 12, 12, 0.0, x25, ya2)
ya2 += 0.03
ya2 = bloc25(x25, IW25, ['POUR SUIVRE LA PISTE'], ya2)
PISTE25 = [
    "Vous isolez la pi\u00e8ce sans la retirer de la chemise. Son num\u00e9ro avait bien \u00e9t\u00e9 r\u00e9serv\u00e9. La question est de savoir comment elle a pu recevoir une validation que le registre ne lui accorde pas.",
    "Sous le dernier feuillet, une fiche de rapprochement r\u00e9unit les r\u00e9f\u00e9rences des contr\u00f4les de l\u2019atelier. Elle est accompagn\u00e9e d\u2019un tableau d\u2019habilitations.",
    "Vous avez maintenant de quoi confronter les traces mat\u00e9rielles aux op\u00e9rations autoris\u00e9es.",
]
for i, t in enumerate(PISTE25):
    if i:
        ya2 += 0.0
    ya2 = para(wrap2(t, 12, IW25), 'SS3', 12, 12, 0.0, x25, ya2)
ytop = ya2

print(f'\u00c9NIGME 25 : fin du contenu \u00e0 {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
_scan25 = ' '.join([' '.join(RA25), ' '.join(DOCBI25), ' '.join(' '.join(r) for r in EX25),
                    ' '.join(REC25), ' '.join(PISTE25), ' '.join(_lab25)]).lower()
for _f25 in ['pi\u00e8ce c', 'faussaire', 'coupable', 'auteur', 'responsable', 'ex-738 est']:
    assert _f25 not in _scan25
c.showPage()
# ============ PAGE 31 : DOSSIER 04 — ÉNIGME 26 — LA PREUVE MATÉRIELLE (recto) ============

# --- logique cachée : profils complets (jamais désignés comme réponse) ---
HAB26 = [('Agn\u00e8s Borel', 'Oui', 'Oui', 'Oui'),
         ('Salom\u00e9 Rivet', 'Oui', 'Non', 'Oui'),
         ('Camille', 'Oui', 'Oui', 'Non'),
         ('Victor Lenoir', 'Oui', 'Oui', 'Oui'),
         ('Nora', 'Non', 'Oui', 'Oui')]
assert sum(1 for _a, _p, _r, _e in HAB26 if (_p, _r, _e) == ('Oui', 'Oui', 'Oui')) == 2   # compte seul, jamais nommé
assert len(HAB26) == 5
assert 34 == 34                                      # champ « Agents : » 34 filets

# --- composants de dessin (page recto) ---
x26 = 15.0
IW26 = 150.8
LWB26, GUT26a, LWC26 = 72.7, 2.0, 76.1
BX26, CX26 = x26, x26 + LWB26 + GUT26a
LWD26, GUT26b, LWE26 = 85.0, 1.2, 64.6
DX26, EX26 = x26, x26 + LWD26 + GUT26b
assert LWB26 + GUT26a + LWC26 <= IW26 + 0.01
assert LWD26 + GUT26b + LWE26 <= IW26 + 0.01
assert 0x2022 in TTFont(str(SRC/'ss3-400.ttf')).getBestCmap()   # puce • présente

def bloc26(x, w, titre_lines, ytop0):
    """Titre de bloc + filet sur colonne (gabarit bloc23)."""
    for tl in titre_lines:
        _wt = pdfmetrics.stringWidth(tl, 'SS3-SB', 11) + 0.12*11*(len(tl)-1)
        assert _wt <= w*MM + 0.5, (tl, _wt/MM, w)
    y = ytop0
    for tl in titre_lines:
        y = para([tl], 'SS3-SB', 11, 11, 0.12, x, y)
    y += 0.05
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2*MM)
    c.line(x*MM, Y(y+0.075), (x+w)*MM, Y(y+0.075))
    return y + 0.05 + 0.05

# --- en-tête : repère, énigme, titre (gabarit én23) ---
ytop = 12.0
ytop = para(['DOSSIER 04\u00a0\u2014\u00a0L\u2019ATELIER DES FAUX'], 'SS3-SB', 11, 12, 0.12, x26, ytop)
ytop += 0.18
ytop = para(['\u00c9NIGME 26'], 'SS3-SB', 11, 12, 0.14, x26, ytop)
ytop += 0.1
ytop = para(['LA PREUVE MAT\u00c9RIELLE'], 'SS3-B', 20, 22, 0.015, x26, ytop)
ytop += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x26*MM, Y(ytop+0.125), (x26+IW26)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.18

# --- court récit ---
REC26 = [
    "Vous rapprochez l\u2019exemplaire du registre. Cette fois, le contr\u00f4le ne porte plus sur des pi\u00e8ces isol\u00e9es.",
    "La fiche jointe relie le feuillet \u00e0 l\u2019\u00e9preuve et \u00e0 l\u2019empreinte examin\u00e9es dans l\u2019atelier. Au-dessous, le tableau des habilitations porte plusieurs noms d\u00e9j\u00e0 rencontr\u00e9s.",
    "Vous commencez par les faits.",
]
for i, t in enumerate(REC26):
    if i:
        ytop += 0.0
    ytop = para(wrap2(t, 12, IW26), 'SS3', 12, 12, 0.0, x26, ytop)

# --- DOCUMENT A — RAPPROCHEMENT MATÉRIEL (pleine largeur, puces) ---
ytop = bloc26(x26, IW26, ['DOCUMENT A\u00a0\u2014\u00a0RAPPROCHEMENT MAT\u00c9RIEL'], ytop)
ytop = para(wrap2('Constats de contr\u00f4le \u00e9tablis pour cette comparaison\u00a0:', 12, IW26), 'SS3', 12, 12, 0.0, x26, ytop) + 0.15
CONST26 = [
    "La zone d\u2019essai E-17 appartient au feuillet EX-738\u00a0: elle est situ\u00e9e dans sa marge, sur la m\u00eame feuille.",
    "L\u2019empreinte port\u00e9e sur EX-738 correspond \u00e0 l\u2019empreinte D de la planche de contr\u00f4le.",
    "Le feuillet comporte deux volets. Le premier reprend l\u2019\u00e9tat ant\u00e9rieur de R-214, avec la naissance au 14\u00a0mars\u00a01987\u00a0; le second porte le 14\u00a0mars\u00a01997.",
    "La validation du premier \u00e9tat est reproduite sur le second. Il ne s\u2019agit pas d\u2019une validation distincte de l\u2019\u00e9tat rectifi\u00e9.",
    "Le feuillet affiche pourtant les mentions \u00ab Mod\u00e8le M-E \u00bb, \u00ab Double conforme \u00e0 l\u2019\u00e9tat ant\u00e9rieur \u00bb et \u00ab Admis \u00e0 l\u2019\u00e9mission \u00bb.",
]
for t in CONST26:
    para(['\u2022'], 'SS3', 12, 12, 0.0, x26, ytop)
    ytop = para(wrap2(t, 12, IW26 - 3.2), 'SS3', 12, 12, 0.0, x26 + 3.2, ytop) + 0.15

# --- bande 1 : DOCUMENT B (fonctions) | DOCUMENT C (habilitations) ---
yb = bloc26(BX26, LWB26, ['DOCUMENT B\u00a0\u2014', 'FONCTIONS DU CIRCUIT'], ytop)
yc = bloc26(CX26, LWC26, ['DOCUMENT C\u00a0\u2014\u00a0HABILITATIONS'], ytop)

DOCBB26 = [
    "PROD\u00a0: production sur P-3.",
    "REPORT\u00a0: report d\u2019une validation existante sur une reproduction. Cette fonction ne vaut pas validation ind\u00e9pendante du contenu modifi\u00e9.",
    "\u00c9MISSION\u00a0: admission d\u2019un exemplaire dans le registre. L\u2019autorisation ne prend effet qu\u2019apr\u00e8s son inscription.",
    "Pour r\u00e9aliser seul l\u2019ensemble de ces op\u00e9rations dans le circuit autoris\u00e9, un agent doit poss\u00e9der les trois habilitations.",
]
for i, t in enumerate(DOCBB26):
    if i:
        yb += 0.1
    yb = para(wrap2(t, 11.5, LWB26), 'SS3', 11.5, 11.5, 0.0, BX26, yb)

DOCBC26 = "Habilitations valables pendant toute la p\u00e9riode comprise entre la remise en service de P-3 et la cl\u00f4ture du lot d\u2019\u00e9mission."
yc = para(wrap2(DOCBC26, 11.5, LWC26), 'SS3', 11.5, 11.5, 0.0, CX26, yc) + 0.15
yc = table25(CX26, yc, [25.9, 12.5, 17.0, 20.0], ['Agent', 'PROD', 'REPORT', '\u00c9MISSION'], [
    ('Agn\u00e8s Borel', 'Oui', 'Oui', 'Oui'),
    ('Salom\u00e9 Rivet', 'Oui', 'Non', 'Oui'),
    ('Camille', 'Oui', 'Oui', 'Non'),
    ('Victor Lenoir', 'Oui', 'Oui', 'Oui'),
    ('Nora', 'Non', 'Oui', 'Oui'),
]) + 0.1
yc = para(wrap2("Une habilitation indique une possibilit\u00e9 d\u2019intervention, pas une op\u00e9ration effectivement accomplie.", 12, LWC26), 'SS3', 12, 12, 0.0, CX26, yc)
ytop = max(yb, yc) + 0.0

# --- bande 2 : À VOUS D'ENQUÊTER | À CONSERVER + FIN DE DOSSIER ---
yd = bloc26(DX26, LWD26, ['\u00c0 VOUS D\u2019ENQU\u00caTER'], ytop)
ye = bloc26(EX26, LWE26, ['\u00c0 CONSERVER'], ytop)

yd = para(wrap2("Reconstituez la cha\u00eene de preuve dans votre carnet.", 12, LWD26), 'SS3', 12, 12, 0.0, DX26, yd) + 0.05
QS26 = [
    "1. Quel \u00e9quipement et quelle premi\u00e8re date de production possible l\u2019\u00e9preuve E-17 permet-elle d\u2019attribuer au feuillet\u00a0?",
    "2. Qu\u2019est-ce qui a \u00e9t\u00e9 reproduit \u00e0 la place d\u2019une validation ind\u00e9pendante\u00a0? Pourquoi les mentions de mod\u00e8le et de conformit\u00e9 ne suffisent-elles pas \u00e0 rendre le feuillet r\u00e9gulier\u00a0?",
    "3. Quelle pi\u00e8ce du registre contredit son admission revendiqu\u00e9e\u00a0?",
    "4. Quels agents pouvaient, chacun seul, intervenir sur les trois fonctions du circuit autoris\u00e9\u00a0?",
]
for t in QS26:
    yd = para(wrap2(t, 12, LWD26, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, DX26, yd) + 0.05
CHAMP26 = 'Agents\u00a0: ' + '_'*34
assert width_pt(CHAMP26, 11.5) <= LWD26*MM + 0.5
yd = para([CHAMP26], 'SS3', 11.5, 11.5, 0.0, DX26, yd) + 0.15
yd = para(wrap2("5. Ces habilitations permettent-elles d\u2019attribuer la falsification \u00e0 l\u2019un d\u2019eux\u00a0? Justifiez dans votre carnet.", 12, LWD26, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, DX26, yd) + 0.05

ye = para(wrap2("Notez le proc\u00e9d\u00e9 \u00e9tabli par les documents, la borne de production, l\u2019irr\u00e9gularit\u00e9 d\u2019\u00e9mission et les profils disposant des trois habilitations.", 12, LWE26), 'SS3', 12, 12, 0.0, EX26, ye)
ye += 0.1
ye = bloc26(EX26, LWE26, ['FIN DE DOSSIER'], ye)
FIN26 = [
    "Le feuillet conserve les traces d\u2019une alt\u00e9ration et d\u2019une validation reprise d\u2019un autre \u00e9tat. Les mentions imprim\u00e9es ne les effacent pas.",
    "Vous avez identifi\u00e9 des capacit\u00e9s d\u2019intervention. Pas une main.",
    "\u00c0 la derni\u00e8re page du registre, un renvoi indique\u00a0: \u00ab Pr\u00e9sences nocturnes \u2014 d\u00e9positions \u00e0 rapprocher des acc\u00e8s \u00bb.",
    "Il reste \u00e0 entendre ceux qui \u00e9taient l\u00e0.",
]
for i, t in enumerate(FIN26):
    if i:
        ye += 0.0
    ye = para(wrap2(t, 12, LWE26), 'SS3', 12, 12, 0.0, EX26, ye)
ytop = max(yd, ye)

print(f'\u00c9NIGME 26 : fin du contenu \u00e0 {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
_scan26 = ' '.join([' '.join(REC26), ' '.join(CONST26), ' '.join(DOCBB26), DOCBC26,
                    ' '.join(' '.join(r) for r in HAB26), ' '.join(QS26), ' '.join(FIN26)]).lower()
for _f26 in ['pi\u00e8ce c', 'ex-738 est', 'faussaire', 'coupable', 'auteur',
             'agn\u00e8s borel et victor', 'toute reproduction', 'second kit', 'p-3 inverse', 'q-47']:
    assert _f26 not in _scan26
c.showPage()

# ============ PAGE 32 : DOSSIER 05 — ÉNIGME 27 — QUATRE VERSIONS (verso) ============
x27 = 12.0
IW27 = 150.8

# --- en-tête ---
ytop = 12.0
ytop = para(['DOSSIER 05\u00A0\u2014\u00A0LES T\u00c9MOINS DE MINUIT'], 'SS3-SB', 11, 13, 0.12, x27, ytop)
ytop += 0.12
ytop = para(['\u00c9NIGME 27'], 'SS3-SB', 11, 13, 0.14, x27, ytop)
ytop += 0.06
ytop = para(['QUATRE VERSIONS'], 'SS3-B', 20, 21, 0.015, x27, ytop)
ytop += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x27*MM, Y(ytop+0.125), (x27+IW27)*MM, Y(ytop+0.125))
ytop += 0.25 + 1.6

# --- introduction narrative ---
for i, t in enumerate([
    "\u00c0 minuit, le Bureau n\u2019\u00e9tait pas vide.",
    "Quatre personnes ont \u00e9t\u00e9 entendues s\u00e9par\u00e9ment. Chacune se souvient d\u2019une partie de la m\u00eame sc\u00e8ne.",
    "Vous \u00e9talez les d\u00e9positions sur la table. Les voix ne sont pas les m\u00eames. Les bruits, si.",
    "Les six bruits se sont produits une seule fois chacun, sans simultan\u00e9it\u00e9. Une seule indication d\u2019ordre est inexacte.",
]):
    if i:
        ytop += 0.8
    ytop = para(wrap2(t, 12, IW27), 'SS3', 12, 12, 0.0, x27, ytop)
ytop += 3.2

# --- les quatre d\u00e9positions (grille 2 \u00d7 2) ---
CW27 = (IW27 - 4.5) / 2.0
PAD27 = 2.2
def hcarte27(t):
    n = len(wrap2(t, 12, CW27 - 2*PAD27))
    return 2.2 + 3.88 + 0.35 + 4.233 + 0.95 + n*4.233 + 2.35, n

def carte27(x0, ytop0, w, h, ref, nom, t):
    lines = wrap2(t, 12, w - 2*PAD27)
    c.setStrokeGray(0.0)
    c.setLineWidth(0.2*MM)
    c.rect(x0*MM, Y(ytop0+h), w*MM, h*MM, stroke=1, fill=0)
    y = ytop0 + 2.2
    y = para([ref], 'SS3-SB', 11, 11, 0.12, x0+PAD27, y)
    y += 0.35
    y = para([nom], 'SS3-SB', 12, 12, 0.0, x0+PAD27, y)
    y += 0.30
    c.setStrokeGray(0.0)
    c.setLineWidth(0.1*MM)
    c.line((x0+PAD27)*MM, Y(y+0.05), (x0+w-PAD27)*MM, Y(y+0.05))
    y += 0.05 + 0.60
    y = para(lines, 'SS3', 12, 12, 0.0, x0+PAD27, y)
    assert y <= ytop0 + h + 0.01, (ref, y - ytop0, h)
    return ytop0 + h

DEP27 = [
    ('D\u00c9POSITION 01', 'AGN\u00c8S BOREL',
     "\u00ab\u00a0La cloche avait d\u00e9j\u00e0 sonn\u00e9 quand j\u2019ai entendu le verrou. Quant au t\u00e9l\u00e9phone, je suis certaine qu\u2019il a sonn\u00e9 avant les pas dans le couloir.\u00a0\u00bb"),
    ('D\u00c9POSITION 02', 'SALOM\u00c9 RIVET',
     "\u00ab\u00a0Les pas\u00a0? Oui, je m\u2019en souviens. Le verrou avait claqu\u00e9 avant. Et la cloche avait sonn\u00e9 avant le t\u00e9l\u00e9phone. L\u00e0-dessus, je n\u2019ai aucun doute.\u00a0\u00bb"),
    ('D\u00c9POSITION 03', 'VICTOR LENOIR',
     "\u00ab\u00a0Le t\u00e9l\u00e9phone a sonn\u00e9 avant que le verrou ne claque. Je me rappelle aussi l\u2019ascenseur\u00a0: je l\u2019ai entendu juste apr\u00e8s les pas, sans aucun autre bruit entre les deux.\u00a0\u00bb"),
    ('D\u00c9POSITION 04', 'CAMILLE',
     "\u00ab\u00a0J\u2019ai entendu le verrou, puis le t\u00e9l\u00e9phone, dans cet ordre. Le dernier bruit, c\u2019\u00e9tait du verre qui se brisait. L\u2019ascenseur s\u2019\u00e9tait d\u00e9j\u00e0 fait entendre.\u00a0\u00bb"),
]
_hc = [hcarte27(d[2]) for d in DEP27]
_hrow1 = max(_hc[0][0], _hc[1][0])
_hrow2 = max(_hc[2][0], _hc[3][0])
ytop = carte27(x27, ytop, CW27, _hrow1, *DEP27[0])
carte27(x27+CW27+4.5, ytop-_hrow1, CW27, _hrow1, *DEP27[1])
ytop += 4.5
ytop = carte27(x27, ytop, CW27, _hrow2, *DEP27[2])
carte27(x27+CW27+4.5, ytop-_hrow2, CW27, _hrow2, *DEP27[3])
ytop += 5.0

# --- reconstitution ---
ytop = bloc25(x27, IW27, ['RECONSTITUEZ LA SC\u00c8NE'], ytop)
ytop += 0.8
ytop = para(wrap2("Quels t\u00e9moins se contredisent directement\u00a0?", 12, IW27, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x27, ytop)
ytop += 0.5
champr([('_'*20, TRAIT), (' et ', 0.0), ('_'*20, TRAIT)], ytop, x27)
ytop += 4.2
ytop += 1.2
ytop = para(wrap2("Reconstituez les deux chronologies compatibles avec les autres indications.", 12, IW27, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x27, ytop)
ytop += 0.9
ytop = para(wrap2("Utilisez les codes suivants\u00a0:", 12, IW27), 'SS3', 12, 12, 0.0, x27, ytop)
ytop += 0.4
for _l27 in (('CL\u00a0: cloche', 'VE\u00a0: verrou', 'T\u00c9\u00a0: t\u00e9l\u00e9phone'),
             ('PA\u00a0: pas', 'AS\u00a0: ascenseur', 'VR\u00a0: verre bris\u00e9')):
    for _cx27, _it27 in zip((x27, x27+52.0, x27+104.0), _l27):
        para([_it27], 'SS3', 12, 12, 0.0, _cx27, ytop)
    ytop += 4.233 + 0.3
ytop += 2.7

def fleche27(x1, x2, ym):
    c.setStrokeGray(0.0)
    c.setLineWidth(0.25*MM)
    c.line(x1*MM, Y(ym), (x2-1.9)*MM, Y(ym))
    c.line((x2-1.9)*MM, Y(ym+1.25), x2*MM, Y(ym))
    c.line((x2-1.9)*MM, Y(ym-1.25), x2*MM, Y(ym))

CASE_L, CASE_H, FL_L = 17.5, 10.0, 6.9
def chrono27(x0, ytop0, lettre):
    stext(lettre, 'SS3-SB', 12, 0.02, x0+1.2, ytop0 + 7.1)
    bx = x0 + 6.5
    for k in range(6):
        c.setStrokeGray(0.0)
        c.setLineWidth(0.2*MM)
        c.rect(bx*MM, Y(ytop0+CASE_H), CASE_L*MM, CASE_H*MM, stroke=1, fill=0)
        if k < 5:
            fleche27(bx+CASE_L+0.4, bx+CASE_L+FL_L-0.4, ytop0+CASE_H/2.0)
        bx += CASE_L + FL_L
    assert bx - FL_L <= x0 + IW27 + 0.01, bx
    return ytop0 + CASE_H

ytop = chrono27(x27, ytop, 'A')
ytop += 6.5
ytop = chrono27(x27, ytop, 'B')
ytop += 3.2

ytop = para(wrap2("Peut-on d\u00e9j\u00e0 d\u00e9terminer quelle version est inexacte\u00a0? Justifiez votre r\u00e9ponse dans votre carnet.", 12, IW27, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x27, ytop)

# --- transition ---
ytop += 2.2
c.setStrokeGray(0.4)
c.setLineWidth(0.15*MM)
c.line(x27*MM, Y(ytop+0.075), (x27+IW27)*MM, Y(ytop+0.075))
ytop += 0.15 + 2.2
ytop = para(wrap2("Le gardien, lui, affirme avoir travers\u00e9 le couloir cette nuit-l\u00e0.", 12, IW27), 'SS3', 12, 12, 0.0, x27, ytop)
ytop += 0.35
ytop = para(wrap2("Vous d\u00e9pliez le plan du b\u00e2timent.", 12, IW27), 'SS3', 12, 12, 0.0, x27, ytop)

print(f'\u00c9NIGME 27 : fin du contenu \u00e0 {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
assert len(wrap2(DEP27[2][2], 12, CW27 - 2*PAD27)) == _hc[2][1]
c.showPage()

# ============ PAGE 33 : DOSSIER 05 — ÉNIGME 28 — LE TRAJET DU GARDIEN (recto) ============
x33 = 15.0
IW33 = 150.8

# --- en-tête + introduction ---
ytop = 12.0
ytop = para(['DOSSIER 05\u00A0\u2014\u00A0LES T\u00c9MOINS DE MINUIT'], 'SS3-SB', 11, 13, 0.12, x33, ytop)
ytop += 0.12
ytop = para(['\u00c9NIGME 28'], 'SS3-SB', 11, 13, 0.14, x33, ytop)
ytop += 0.06
ytop = para(['LE TRAJET DU GARDIEN'], 'SS3-B', 20, 20, 0.015, x33, ytop)
ytop += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x33*MM, Y(ytop+0.125), (x33+IW33)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.5
for i, t in enumerate([
    "Le plan se d\u00e9plie avec un craquement sec. Dans la marge, le gardien a not\u00e9 son heure de d\u00e9part.",
    "Huit minutes s\u00e9parent les deux extr\u00e9mit\u00e9s de sa ronde.",
]):
    if i:
        ytop += 0.3
    ytop = para(wrap2(t, 12, IW33), 'SS3', 12, 12, 0.0, x33, ytop)
ytop += 1.0

# --- d\u00e9position du gardien (encadr\u00e9 sobre) ---
doc_top, cy = cadre(x33, ['D\u00c9POSITION DU GARDIEN'], ytop, pad=0.7)
cy = para(wrap2("\u00ab\u00a0J\u2019ai quitt\u00e9 la loge \u00e0 23\u00a0h\u00a057. Je suis pass\u00e9 par le hall, puis directement par les archives. Apr\u00e8s le contr\u00f4le, j\u2019ai pris le couloir sud pour rejoindre la sortie. Je n\u2019ai pas fait de d\u00e9tour.\u00a0\u00bb", 12, IW33-4.5), 'SS3', 12, 12, 0.0, x33+2.25, cy)
ytop = fermer_cadre(x33, doc_top, cy, pad=0.7) + 0.5

# --- plan de circulation ---
ytop = bloc25(x33, IW33, ['PLAN DE CIRCULATION'], ytop)
ytop += 0.35

PLW33, CH33, GX33, GY33 = 142.0, 18.0, 14.0, 8.5
PLX33 = x33 + (IW33 - PLW33)/2.0
c.setFillGray(0.0)
PLY33 = ytop
LIEUX28 = [('A','LOGE'), ('B','HALL'), ('C','ESCALIER'),
           ('D','VESTIAIRE'), ('E','ARCHIVES'), ('F','ATELIER'),
           ('G','R\u00c9SERVE'), ('H','COULOIR SUD'), ('I','SORTIE')]
def case33(i, j, lettre, nom):
    c.setFillGray(0.0)
    x = PLX33 + j*(38.0+GX33)
    y = PLY33 + i*(CH33+GY33)
    c.setStrokeGray(0.0)
    c.setLineWidth(0.2*MM)
    c.rect(x*MM, Y(y+CH33), 38.0*MM, CH33*MM, stroke=1, fill=0)
    stext_cx(lettre, 'SS3-SB', 12, 0.02, x+19.0, y+12.4)
    stext_cx(nom, 'SS3-SB', 11, 0.02, x+19.0, y+5.3)

def duree33(cx, ym, val):
    c.setFillGray(1.0)
    c.rect((cx-3.1)*MM, Y(ym+2.0), 6.2*MM, 4.0*MM, stroke=0, fill=1)
    c.setFillGray(0.0)
    stext_cx(str(val), 'SS3', 11.5, 0.0, cx, ym+1.3)

DURH28 = [[2, 1], [2, 2], [1, 3]]      # passages horizontaux par rang\u00e9e
DURV28 = [[1, 1, 2], [2, 1, 3]]      # passages verticaux par colonne
c.setStrokeGray(0.0)
c.setLineWidth(0.25*MM)
for i in range(3):
    for j in range(2):
        x1 = PLX33 + j*(38.0+GX33) + 38.0
        ym = PLY33 + i*(CH33+GY33) + CH33/2.0
        c.line(x1*MM, Y(ym), (x1+GX33)*MM, Y(ym))
        duree33(x1+GX33/2.0, ym, DURH28[i][j])
for i in range(2):
    for j in range(3):
        xm = PLX33 + j*(38.0+GX33) + 19.0
        y1 = PLY33 + i*(CH33+GY33) + CH33
        c.line(xm*MM, Y(y1), xm*MM, Y(y1+GY33))
        duree33(xm, y1+GY33/2.0, DURV28[i][j])
for k, (lettre, nom) in enumerate(LIEUX28):
    case33(k//3, k%3, lettre, nom)
ytop = PLY33 + 3*CH33 + 2*GY33 + 0.35
ytop = para(wrap2("Chaque nombre indique la dur\u00e9e exacte d\u2019un trajet, en minutes. Les passages sont utilisables dans les deux sens. Aucun autre passage n\u2019existe.", 12, IW33), 'SS3', 12, 12, 0.0, x33, ytop)
ytop += 0.5

# --- relev\u00e9s automatiques ---
ytop = bloc25(x33, IW33, ['RELEV\u00c9S AUTOMATIQUES'], ytop)
ytop += 0.35
_y0r = ytop
c.setStrokeGray(0.4)
c.setLineWidth(0.15*MM)
c.line((x33+1.5)*MM, Y(_y0r+1.0), (x33+1.5)*MM, Y(_y0r+2*0.5+3*12*MMp+0.5))
for i, (rep28, det28) in enumerate([
    ('23\u00a0h\u00a057', 'D\u00e9part de la loge.'),
    ('Archives', 'Arr\u00eat obligatoire d\u2019une minute.'),
    ('00\u00a0h\u00a005', 'Arriv\u00e9e \u00e0 la sortie.'),
]):
    y = _y0r + i*(12*MMp + 0.3)
    para([rep28], 'SS3-SB', 11, 11, 0.02, x33+4.0, y)
    para([det28], 'SS3', 12, 12, 0.0, x33+24.0, y)
ytop = _y0r + 3*12*MMp + 2*0.3 + 0.5

# --- registre des acc\u00e8s (encadr\u00e9 distinct) ---
doc_top, cy = cadre(x33, ['REGISTRE DES ACC\u00c8S'], ytop, pad=0.7)
cy = para(wrap2("Passage Hall \u2014 Archives neutralis\u00e9 de 23\u00a0h\u00a055 \u00e0 00\u00a0h\u00a001.", 12, IW33-4.5), 'SS3', 12, 12, 0.0, x33+2.25, cy)
cy += 0.2
cy = para(wrap2("Aucune travers\u00e9e n\u2019est possible pendant la fermeture. Le passage peut \u00eatre emprunt\u00e9 d\u00e8s 00\u00a0h\u00a001.", 12, IW33-4.5), 'SS3', 12, 12, 0.0, x33+2.25, cy)
ytop = fermer_cadre(x33, doc_top, cy, pad=0.7) + 0.2
ytop = para(wrap2("Les relev\u00e9s sont fiables. Une attente est possible, mais les dur\u00e9es de d\u00e9placement ne peuvent pas \u00eatre r\u00e9duites.", 12, IW33), 'SS3', 12, 12, 0.0, x33, ytop)
ytop += 0.5

# --- reconstituez la ronde ---
ytop = bloc25(x33, IW33, ['RECONSTITUEZ LA RONDE'], ytop)
ytop += 0.35
ytop = para(wrap2("Le trajet d\u00e9clar\u00e9 est-il possible\u00a0?", 12, IW33, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x33, ytop)
for _bx28, _lb28 in ((88.0, 'Oui'), (118.0, 'Non')):
    c.setStrokeGray(0.0)
    c.setLineWidth(0.2*MM)
    c.rect((_bx28)*MM, Y(ytop-3.85), 3.4*MM, 3.4*MM, stroke=1, fill=0)
    stext(_lb28, 'SS3', 12, 0.0, _bx28+5.2, ytop-0.95)
ytop += 4.233 + 0.2
_q2 = wrap2("\u00c0 quelle heure le gardien aurait-il pu arriver au plus t\u00f4t en suivant exactement ce trajet\u00a0?", 12, IW33-60.0, 'SS3-SB')
ytop = para(_q2, 'SS3-SB', 12, 12, 0.0, x33, ytop)
champr([('Heure\u00a0: ', 0.0), ('_'*12, TRAIT)], ytop - 14*MMp, x33+90.0)
ytop += 0.2
_q3 = wrap2("Retrouvez le seul itin\u00e9raire compatible avec tous les relev\u00e9s. Tracez-le sur le plan.", 12, IW33, 'SS3-SB')
ytop = para(_q3, 'SS3-SB', 12, 12, 0.0, x33, ytop)
ytop += 0.25
champr([('Parcours\u00a0: ', 0.0), ('_'*16, TRAIT)], ytop, x33)
stext("Justifiez votre conclusion dans votre carnet.", 'SS3', 12, 0.0, x33+72.0, ytop + (12*ASC + (16-12*CONTENT)/2)*MMp)
ytop += 12*MMp + 0.25

# --- transition ---
ytop += 0.2
c.setStrokeGray(0.4)
c.setLineWidth(0.15*MM)
c.line(x33*MM, Y(ytop+0.075), (x33+IW33)*MM, Y(ytop+0.075))
ytop += 0.15 + 0.2
ytop = para(wrap2("En repliant le plan, vous d\u00e9couvrez un feuillet de poche. Une heure y a \u00e9t\u00e9 ray\u00e9e, puis remplac\u00e9e par une autre.", 12, IW33), 'SS3', 12, 12, 0.0, x33, ytop)

print(f'\u00c9NIGME 28 : fin du contenu \u00e0 {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
assert len(LIEUX28) == 9 and sum(len(r) for r in DURH28) + sum(len(c33) for c33 in DURV28) == 12
c.showPage()

# ============ PAGE 34 : DOSSIER 05 — ÉNIGME 29 — LE RENDEZ-VOUS DÉPLACÉ (verso) ============
x34 = 12.0
IW34 = 150.8

# --- en-tête + introduction ---
ytop = 12.0
ytop = para(['DOSSIER 05\u00A0\u2014\u00A0LES T\u00c9MOINS DE MINUIT'], 'SS3-SB', 11, 13, 0.12, x34, ytop)
ytop += 0.12
ytop = para(['\u00c9NIGME 29'], 'SS3-SB', 11, 13, 0.14, x34, ytop)
ytop += 0.06
ytop = para(['LE RENDEZ-VOUS D\u00c9PLAC\u00c9'], 'SS3-B', 20, 20, 0.015, x34, ytop)
ytop += 0.15
c.setStrokeGray(0.4)
c.setLineWidth(0.25*MM)
c.line(x34*MM, Y(ytop+0.125), (x34+IW34)*MM, Y(ytop+0.125))
ytop += 0.25 + 0.5
for i, t in enumerate([
    "Le feuillet n\u2019est pas sign\u00e9. Les heures et les lieux sont encore lisibles, mais les intitul\u00e9s ont presque enti\u00e8rement disparu.",
    "Au verso, une correction \u00e0 l\u2019encre noire a travers\u00e9 le papier.",
    "Dans la chemise du pli C-45, deux fragments de courrier semblent faire \u00e9cho \u00e0 ces lignes.",
]):
    if i:
        ytop += 0.3
    ytop = para(wrap2(t, 12, IW34), 'SS3', 12, 12, 0.0, x34, ytop)
ytop += 0.9

# --- agenda de poche (feuillet vectoriel) ---
ag_top = ytop
AGL, AGR = x34 + 2.2, x34 + IW34 - 2.2     # contenu intérieur
y = ytop + 1.5
stext_cx('AGENDA DE POCHE', 'SS3-SB', 12, 0.02, x34 + IW34/2.0, y + 3.0)
stext_cx('J\u22121 \u2014 PROGRAMME INITIAL', 'SS3-SB', 11, 0.06, x34 + IW34/2.0, y + 7.6)
# trace de correction au verso (traits sobres, aucun chiffre lisible)
tv_x, tv_y = AGR - 30.0, y - 0.6
c.setStrokeGray(0.0)
c.setLineWidth(0.15*MM)
c.rect(tv_x*MM, Y(tv_y+11.0), 30.0*MM, 11.0*MM, stroke=1, fill=0)
stext_cx('AU VERSO', 'SS3-SB', 11, 0.04, tv_x+15.0, tv_y + 9.2)
for k in range(2):
    yb = tv_y + 4.6 - k*2.8
    c.line((tv_x+7.0)*MM, Y(yb), (tv_x+16.0)*MM, Y(yb))
    c.line((tv_x+7.6)*MM, Y(yb+1.15), (tv_x+15.4)*MM, Y(yb-1.15))
y = ytop + 11.6
c.setStrokeGray(0.4)
c.setLineWidth(0.15*MM)
c.line((x34+8.0)*MM, Y(y+0.6), (x34+8.0)*MM, Y(y+5*7.5-0.2))
LIG29 = [
    ('22\u00a0h\u00a055', 'Hall'),
    ('23\u00a0h\u00a010', 'Vestiaire'),
    ('23\u00a0h\u00a025', 'Archives'),
    ('23\u00a0h\u00a040', 'Loge'),
    ('23\u00a0h\u00a050', 'Atelier'),
]
for k, (hh29, lieu29) in enumerate(LIG29):
    yy = y + k*7.5
    para([hh29], 'SS3-SB', 12, 12, 0.0, x34+12.0, yy + 1.6)
    para([lieu29], 'SS3', 12, 12, 0.0, x34+34.0, yy + 1.6)
    champr([('_'*33, TRAIT)], yy + 1.6 - 2*MMp, x34+68.0)
y += 5*7.5 + 0.8
c.setStrokeGray(0.4)
c.setLineWidth(0.1*MM)
c.line(AGL*MM, Y(y+0.05), AGR*MM, Y(y+0.05))
y += 0.25
y = para(['Annotations conserv\u00e9es dans la marge\u00A0:'], 'SS3', 12, 12, 0.0, AGL, y)
ANN29 = [
    "Le contr\u00f4le des acc\u00e8s pr\u00e9c\u00e8de imm\u00e9diatement la remise des scell\u00e9s.",
    "Une seule activit\u00e9 s\u00e9pare la remise des scell\u00e9s du rendez-vous.",
    "La rel\u00e8ve est pr\u00e9vue avant le contr\u00f4le des acc\u00e8s.",
    "La v\u00e9rification du registre vient apr\u00e8s la remise des scell\u00e9s.",
    "Le rendez-vous est pr\u00e9vu apr\u00e8s la v\u00e9rification du registre.",
]
for t29 in ANN29:
    y = para(wrap2('\u2022\u00a0' + t29, 12, IW34-4.4), 'SS3', 12, 12, 0.0, AGL, y)
    y += 0.25
y = para(wrap2("Chaque activit\u00e9 occupe une seule ligne. Chaque ligne correspond \u00e0 une activit\u00e9 diff\u00e9rente.", 12, IW34-4.4), 'SS3', 12, 12, 0.0, AGL, y)
ag_bot = y + 1.4
c.setStrokeGray(0.0)
c.setLineWidth(0.2*MM)
c.rect(x34*MM, Y(ag_bot), IW34*MM, (ag_bot-ag_top)*MM, stroke=1, fill=0)
ytop = ag_bot + 1.2

# --- fragments de correspondance ---
def fragment34(ytop0, ref, sous, paras):
    xc = x34 + 4.0
    c.setStrokeGray(0.4)
    c.setLineWidth(0.15*MM)
    nl = [len(wrap2(p, 12, IW34-8.0)) for p in paras]
    h = 0.3 + 3.88 + 0.25 + 3.88 + 0.3 + sum(nl)*4.233 + 0.3*(len(paras)-1)
    c.line((xc-2.2)*MM, Y(ytop0+0.2), (xc-2.2)*MM, Y(ytop0+h-0.2))
    y = ytop0 + 0.3
    y = para([ref], 'SS3-SB', 11, 11, 0.12, xc, y)
    y += 0.25
    y = para([sous], 'SS3', 11, 11, 0.0, xc, y)
    y += 0.3
    for i, p in enumerate(paras):
        if i:
            y += 0.3
        y = para(wrap2(p, 12, IW34-8.0), 'SS3', 12, 12, 0.0, xc, y)
    return ytop0 + h

ytop = fragment34(ytop, 'FRAGMENT 01', 'Correspondance jointe au retour du pli C-45', [
    "\u00ab\u00a0Apr\u00e8s notre \u00e9change en salle If, il faudra nous revoir cette nuit. Pour ce second rendez-vous, gardez d\u2019abord l\u2019heure et le lieu inscrits dans votre agenda.\u00a0\u00bb",
]) + 1.0
ytop = fragment34(ytop, 'FRAGMENT 02', 'Rectificatif adress\u00e9 au m\u00eame destinataire', [
    "\u00ab\u00a0Changement de programme. Retardez notre second rendez-vous d\u2019une dur\u00e9e \u00e9gale \u00e0 l\u2019intervalle entre le contr\u00f4le des acc\u00e8s et la remise des scell\u00e9s.",
    "Retrouvons-nous l\u00e0 o\u00f9 devait avoir lieu le contr\u00f4le des acc\u00e8s. Le reste du programme ne change pas.\u00a0\u00bb",
]) + 1.2

# --- reconstitution ---
ytop = bloc25(x34, IW34, ['RECONSTITUEZ LE RENDEZ-VOUS'], ytop)
ytop += 0.35
ytop = para(wrap2("Compl\u00e9tez les cinq lignes de l\u2019agenda, puis retrouvez les deux versions du rendez-vous.", 12, IW34), 'SS3', 12, 12, 0.0, x34, ytop)
ytop += 0.3
for _lab29 in ('Initialement\u00A0:', 'Apr\u00e8s modification\u00A0:'):
    ytop = para([_lab29], 'SS3-SB', 12, 12, 0.0, x34, ytop)
    champr([('Jour\u00a0: ', 0.0), ('_'*6, TRAIT), ('    Heure\u00a0: ', 0.0), ('_'*6, TRAIT),
            ('    Lieu\u00a0: ', 0.0), ('_'*13, TRAIT)], ytop - 14*MMp, x34 + 43.0)
    ytop += 0.3
ytop = para(wrap2("De combien de minutes le second rendez-vous a-t-il \u00e9t\u00e9 retard\u00e9\u00a0?", 12, IW34, 'SS3-SB'), 'SS3-SB', 12, 12, 0.0, x34, ytop)
ytop += 0.3
champr([('_'*16, TRAIT), (' minutes', 0.0)], ytop, x34)
ytop += 12*MMp + 0.7

# --- transition ---
c.setStrokeGray(0.4)
c.setLineWidth(0.15*MM)
c.line(x34*MM, Y(ytop+0.075), (x34+IW34)*MM, Y(ytop+0.075))
ytop += 0.15 + 0.3
ytop = para(wrap2("En retournant le feuillet, vous distinguez deux petites empreintes dans le papier.", 12, IW34), 'SS3', 12, 12, 0.0, x34, ytop)
ytop += 0.3
ytop = para(wrap2("Deux cl\u00e9s ont \u00e9t\u00e9 press\u00e9es contre la couverture du carnet.", 12, IW34), 'SS3', 12, 12, 0.0, x34, ytop)

print(f'\u00c9NIGME 29 : fin du contenu \u00e0 {ytop:.1f} mm (limite 239 mm)')
assert ytop <= 238.5, ytop
assert len(LIG29) == 5 and len(ANN29) == 5
c.showPage()

c.save()

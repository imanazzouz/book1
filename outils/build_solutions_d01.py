#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Solutions — Dossiers 01 à 04 — Énigmes 01 à 26.
Document de solutions SÉPARÉ du livre de jeu (28 pages, 177,8 × 254 mm).
Couverture + solutions 01 à 06 (dossier 01) + séparation + solutions 07 à 12
(dossier 02) + solutions 13 à 19 (dossier 03) + solutions 20 à 26 (dossier 04).
Génère pages/solutions/solutions-dossier-01.pdf (fichier unique regroupé).
"""
import os
import math
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

MM = 72 / 25.4
MMp = 25.4 / 72
W, H = 504, 720  # 177,8 x 254 mm
ASC, CONTENT = 1.024, 1.424

FDIR = '/tmp/fonts-src'
pdfmetrics.registerFont(TTFont('SS3', f'{FDIR}/ss3-400.ttf'))
pdfmetrics.registerFont(TTFont('SS3-SB', f'{FDIR}/ss3-600.ttf'))
pdfmetrics.registerFont(TTFont('SS3-B', f'{FDIR}/ss3-700.ttf'))

OUT = '/home/user/book1/pages/solutions/solutions-dossier-01.pdf'
os.makedirs(os.path.dirname(OUT), exist_ok=True)

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle('Solutions — Dossiers 01 à 04 — Énigmes 01 à 26')
c.setFillColorRGB(1, 1, 1)
c.rect(0, 0, W, H, stroke=0, fill=1)
c.setFillColorRGB(0, 0, 0)

LH_PROSE = 15.0   # texte courant (≈16 pt)
LH_LIST = 13.5    # listes et données (interlignage des listes du livre)
LH_LAB = 12.5     # sous-titres 12 pt SB


def Y(mm):
    return H - mm * MM


def width_pt(s, size, font='SS3'):
    return pdfmetrics.stringWidth(s, font, size)


def wrap(text, size, maxw_mm=150.8, font='SS3'):
    maxw = maxw_mm * MM
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        cand = (cur + ' ' + w) if cur else w
        if width_pt(cand, size, font) <= maxw or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def line1(text, font, size_pt, lh_pt, track_em, x_mm, ytop_mm):
    off = (size_pt * ASC + (lh_pt - size_pt * CONTENT) / 2) * MMp
    t = c.beginText(x_mm * MM, Y(ytop_mm + off))
    t.setFont(font, size_pt)
    t.setCharSpace(track_em * size_pt)
    t.textOut(text)
    c.drawText(t)


def para(lines, font, size_pt, lh_pt, track_em, x_mm, ytop_mm):
    for ln in lines:
        line1(ln, font, size_pt, lh_pt, track_em, x_mm, ytop_mm)
        ytop_mm += lh_pt * MMp
    return ytop_mm


def prose(text, x, y, size=12, lh=LH_PROSE):
    return para(wrap(text, size), 'SS3', size, lh, 0.0, x, y)


def bold_start(letter, rest, x_mm, ytop_mm, size_pt=12, lh_pt=LH_PROSE):
    off = (size_pt * ASC + (lh_pt - size_pt * CONTENT) / 2) * MMp
    base = Y(ytop_mm + off)
    t = c.beginText(x_mm * MM, base)
    t.setFont('SS3-B', size_pt)
    t.setCharSpace(0)
    t.textOut(letter)
    c.drawText(t)
    x2 = x_mm + width_pt(letter, size_pt, 'SS3-B') * MMp
    t2 = c.beginText(x2 * MM, base)
    t2.setFont('SS3', size_pt)
    t2.setCharSpace(0)
    t2.textOut(rest)
    c.drawText(t2)


def stext(text, font, size, track, x_mm, baseline_mm):
    t = c.beginText(x_mm * MM, Y(baseline_mm))
    t.setFont(font, size)
    t.setCharSpace(track * size)
    t.textOut(text)
    c.drawText(t)


def entete(x, mention, titre, head='SOLUTIONS — DOSSIER 01 — L’ACCUEIL DES OUBLIÉS'):
    y = 12.0
    y = para([head], 'SS3-SB', 10, 12, 0.12, x, y)
    y += 0.5
    y = para([mention], 'SS3-SB', 11, 13, 0.14, x, y)
    y += 0.5
    y = para([titre], 'SS3-B', 20, 24, 0.015, x, y)
    y += 1.1
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25 * MM)
    c.line(x * MM, Y(y + 0.125), (x + 150.8) * MM, Y(y + 0.125))
    y += 0.25 + 1.2
    return y


def rubrique(label, y, x):
    y = para([label], 'SS3-SB', 12, LH_LAB, 0.08, x, y)
    y += 0.2
    return y


def table(x, y, cols, rows):
    pad = 0.2
    lh = LH_LIST
    row_h = lh * MMp + 2 * pad
    tab_top = y
    tw = sum(cols)
    for i, row in enumerate(rows):
        rt = tab_top + i * row_h
        cx = x
        for j, cell in enumerate(row):
            font = 'SS3-SB' if i == 0 else 'SS3'
            line1(cell, font, 12, lh, 0.0, cx + 2.0, rt + pad)
            cx += cols[j]
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2 * MM)
    c.rect(x * MM, Y(tab_top + len(rows) * row_h), tw * MM, len(rows) * row_h * MM, stroke=1, fill=0)
    c.setLineWidth(0.25 * MM)
    c.line(x * MM, Y(tab_top + row_h), (x + tw) * MM, Y(tab_top + row_h))
    c.setStrokeGray(0.6)
    c.setLineWidth(0.15 * MM)
    cx = x
    for wcol in cols[:-1]:
        cx += wcol
        c.line(cx * MM, Y(tab_top), cx * MM, Y(tab_top + len(rows) * row_h))
    for k in range(2, len(rows)):
        c.line(x * MM, Y(tab_top + k * row_h), (x + tw) * MM, Y(tab_top + k * row_h))
    return tab_top + len(rows) * row_h


def bullets(items, x, y, maxw_mm=150.8, size=12, lh=LH_LIST, gap=0.02, indent=5.0):
    for it in items:
        lines = wrap('• ' + it, size, maxw_mm - indent)
        for k, ln in enumerate(lines):
            y = para([ln], 'SS3', size, lh, 0.0, x + (indent if k else 0), y)
        y += gap
    return y


# =====================================================================
# PAGE 1 — COUVERTURE (recto)
# =====================================================================
xr = 15.0
y = 12.0
y = para(['SOLUTIONS'], 'SS3-B', 20, 24, 0.015, xr, y)
y += 2.5
y = para(['Dossiers 01 à 04 — Énigmes 01 à 26'], 'SS3-SB', 14, 17, 0.10, xr, y)
y += 2.0
c.setStrokeGray(0.4)
c.setLineWidth(0.2 * MM)
c.line(xr * MM, Y(y + 0.1), (xr + 150.8) * MM, Y(y + 0.1))
y += 0.2 + 3.0
y = para(['Escape Game Papier — Le Bureau des Heures Effacées'], 'SS3', 12, 16, 0.0, xr, y)
y += 8.0
y = para(['AVERTISSEMENT'], 'SS3-SB', 12, 14, 0.08, xr, y)
y += 1.2
box_top = y
y += 2.5
y = prose('Ce document révèle les réponses et le raisonnement des vingt-six énigmes des dossiers 01 à 04.', xr + 2.5, y)
y += 2.0
y = prose('Consultez uniquement la solution dont vous avez besoin : les suivantes peuvent dévoiler des éléments que vous n’avez pas encore découverts.', xr + 2.5, y)
y += 2.0
y = prose('Ce corrigé est indépendant du livre de jeu. Il ne contient pas les solutions des énigmes 27 à 40.', xr + 2.5, y)
y += 2.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25 * MM)
c.rect(xr * MM, Y(y), 150.8 * MM, (y - box_top) * MM, stroke=1, fill=0)
print(f'PAGE 1 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 2 — ÉNIGME 01 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 01', 'LE REGISTRE INCOMPLET')

y = rubrique('RÉPONSE', y, xv)
y = para(['Référence manquante : A-184.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Fiche à retenir : fiche 3.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = para(['Le registre présente la suite suivante :'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.5
for ln in ['A-168', 'A-172', 'A-176', 'A-180', '(référence manquante)', 'A-188']:
    y = para([ln], 'SS3', 12, LH_LIST, 0.0, xv + 6.0, y)
y += 0.7
y = prose('L’écart entre deux références successives est toujours de quatre.', xv, y)
y += 0.5
for ln in ['168 + 4 = 172', '172 + 4 = 176', '176 + 4 = 180', '180 + 4 = 184', '184 + 4 = 188']:
    y = para([ln], 'SS3', 12, LH_LIST, 0.0, xv + 6.0, y)
y += 0.7
y = para(['La référence manquante est donc A-184.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.8
y = prose('Il faut ensuite sélectionner la fiche qui correspond à deux conditions :', xv, y)
y = bullets(['porter cette référence ;', 'avoir le statut « À consulter ».'], xv, y)
y += 0.5
y = para(['Comparaison :'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.5
for l1, l2 in [('Fiche 1 : A-180 — À consulter.', 'Le statut convient, mais pas la référence.'),
               ('Fiche 2 : A-184 — Transféré.', 'La référence convient, mais pas le statut.'),
               ('Fiche 3 : A-184 — À consulter.', 'Les deux conditions sont réunies.')]:
    y = para([l1], 'SS3', 12, LH_LIST, 0.0, xv + 6.0, y)
    y = para([l2], 'SS3', 12, LH_LIST, 0.0, xv + 6.0, y)
    y += 0.8

y += 0.6
y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xv)
y = para(['Référence : A-184.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = prose('Les deux fiches portant A-184 ne sont pas une erreur : elles correspondent à des demandes distinctes concernant une même chemise.', xv, y)
print(f'PAGE 2 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 3 — ÉNIGME 02 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 02', 'LES BADGES ÉCHANGÉS')

y = rubrique('RÉPONSE', y, xr)
y = table(xr, y, [60.0, 90.8], [('Nom', 'Badge'),
                                 ('Nora', '4172'),
                                 ('Sami', '8624'),
                                 ('Camille', '5831'),
                                 ('Émile', '2965')])
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Les quatre numéros disponibles sont : 5831, 2965, 8624 et 4172.', xr, y)
y += 0.5
y = prose('1. Le numéro de Nora commence par 4. Seul 4172 remplit cette condition. Nora possède donc le badge 4172.', xr, y)
y += 0.5
y = prose('2. Émile possède le badge portant le plus petit numéro. Parmi les quatre numéros, le plus petit est 2965. Émile possède donc le badge 2965.', xr, y)
y += 0.5
y = prose('3. Il reste les badges 5831 et 8624 pour Camille et Sami. Le numéro de Camille est inférieur à celui de Sami. Comme 5831 est inférieur à 8624 :', xr, y)
y = bullets(['Camille possède le badge 5831 ;', 'Sami possède le badge 8624.'], xr + 6.0, y, maxw_mm=144.8)
y += 0.3
y = para(['Chaque personne possède bien un badge différent.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = prose('La correspondance complète entre les quatre personnes et leurs badges.', xr, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xr)
y = prose('Ce tableau établit l’attribution officielle des badges. Il ne prouve pas qui les portait lors de leur utilisation.', xr, y)
print(f'PAGE 3 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 4 — ÉNIGME 03 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 03', 'LE PASSAGE DE TROP')

y = rubrique('RÉPONSE', y, xv)
y = para(['Badge utilisé pour entrer après la fermeture : 5831.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Propriétaire officiel : Camille.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Heure réelle de l’entrée : 22 h 06.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Le lecteur de badges avance de huit minutes. Il affiche donc une heure plus tardive que l’heure réelle.', xv, y)
y += 0.5
y = prose('Pour retrouver l’heure réelle, il faut retirer huit minutes à chaque heure enregistrée.', xv, y)
y += 0.8
y = table(xv, y, [42.0, 38.0, 28.0, 42.8], [('Heure enregistrée', 'Heure réelle', 'Badge', 'Mouvement'),
                                             ('21 h 50', '21 h 42', '8624', 'Sortie'),
                                             ('21 h 59', '21 h 51', '4172', 'Sortie'),
                                             ('22 h 05', '21 h 57', '2965', 'Sortie'),
                                             ('22 h 14', '22 h 06', '5831', 'Entrée')])
y += 1.0
y = para(['La fermeture a lieu à 22 h 00, en heure réelle.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.5
y = prose('Le passage enregistré à 22 h 05 correspond en réalité à 21 h 57 : il a eu lieu avant la fermeture. Il s’agit en outre d’une sortie.', xv, y)
y += 0.5
y = prose('L’entrée réalisée avec le badge 5831 a lieu à 22 h 06, soit six minutes après la fermeture.', xv, y)
y += 0.5
y = prose('L’énigme 02 indique que ce badge est officiellement attribué à Camille.', xv, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xv)
y = para(['Badge : 5831.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Propriétaire officiel : Camille.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Heure réelle : 22 h 06.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xv)
y = prose('Le journal prouve l’utilisation du badge 5831. Il ne permet pas d’affirmer que Camille le portait.', xv, y)
print(f'PAGE 4 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 5 — ÉNIGME 04 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 04', 'LE MESSAGE DE PERMANENCE')

y = rubrique('RÉPONSE', y, xr)
y = para(['PLAN.'], 'SS3-B', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('La formulation « Le début de chaque consigne » oriente vers la première lettre de chaque consigne, à lire dans l’ordre.', xr, y)
y += 0.5
y = prose('Voici les quatre consignes, avec leur première lettre en évidence :', xr, y)
y += 0.5
for letter, rest in [('P', 'réparez les dossiers demandés avant chaque relève.'),
                     ('L', 'aissez les registres sur le bureau d’accueil.'),
                     ('A', 'ssurez-vous que les documents restent dans leur chemise.'),
                     ('N', 'otez toute anomalie dans le cahier de permanence.')]:
    bold_start(letter, rest, xr, y)
    y += LH_PROSE * MMp
y += 0.7
y = para(['Les initiales donnent :'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = para(['P — L — A — N'], 'SS3-B', 12, LH_PROSE, 0.02, xr + 6.0, y)
y += 0.7
y = para(['Le document à récupérer est donc un plan.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y += 0.5
y = prose('Le repère R-2 permet de reconnaître le document associé dans la suite du chapitre. Il ne fait pas partie du mot à extraire.', xr, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = para(['Mot obtenu : PLAN.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = prose('Il s’agit d’une indication pour poursuivre l’exploration, et non d’une preuve d’identité.', xr, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xr)
y = prose('Il faut prendre une lettre par consigne, et non une lettre par ligne imprimée. Le titre et le repère R-2 ne comptent pas.', xr, y)
print(f'PAGE 5 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 6 — ÉNIGME 05 (verso) — copie du plan, parcours marqué
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 05', 'LE PLAN INTERDIT')

y = rubrique('RÉPONSE', y, xv)
y = para(['Accueil → Galerie → Reprographie → Sas intérieur.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = para(['Depuis l’accueil, trois directions sont dessinées :'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.5
y = prose('1. Vers la réserve. Le passage vers la réserve est ouvert. Toutefois, pour poursuivre par cette branche, il faudrait entrer dans la salle de tri, interdite au public. Cette branche ne permet donc pas d’atteindre la destination en respectant les règles.', xv, y)
y += 0.5
y = prose('2. Vers le vestiaire. Le passage entre le vestiaire et la reprographie est fermé. Cette branche est une impasse.', xv, y)
y += 0.5
y = para(['3. Vers la galerie. Ce passage est ouvert et autorisé.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.7
y = para(['Depuis la galerie :'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = bullets(['le passage direct vers le sas intérieur est fermé ;',
             'la salle de tri est interdite ;',
             'le passage vers la reprographie est ouvert.'], xv, y)
y += 0.3
y = prose('Depuis la reprographie, un passage ouvert permet de rejoindre le sas intérieur.', xv, y)
y += 0.7
y = prose('Le parcours valide est donc : Accueil → Galerie → Reprographie → Sas intérieur.', xv, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xv)
y = prose('Les quatre pièces dans cet ordre, départ et arrivée inclus.', xv, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xv)
y = prose('Un passage ouvert ne rend pas une pièce interdite accessible au public. Il faut respecter à la fois le plan et l’avis de maintenance.', xv, y)
y += 1.4

# --- copie du plan avec le parcours marqué ---
y = para(['PARCOURS VALIDÉ SUR LE PLAN'], 'SS3-SB', 11, 13, 0.12, xv, y)
y += 0.8
S = 0.92
in_x = xv + (150.8 - 146.7 * S) / 2
svg_top = y


def sx(px):
    return in_x + S * px


def sy(py):
    return svg_top + S * py


BW, BH = 35.0, 8.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25 * MM)
open_links = [(46.84, 33.0, 55.85, 33.0), (90.85, 33.0, 99.86, 33.0),
              (73.35, 28.75, 73.35, 23.25), (29.34, 28.75, 29.34, 23.25),
              (46.84, 19.0, 55.85, 19.0), (90.85, 19.0, 99.86, 19.0),
              (103.99, 14.75, 86.71, 9.25)]
for x1, y1, x2, y2 in open_links:
    c.line(sx(x1) * MM, Y(sy(y1)), sx(x2) * MM, Y(sy(y2)))
closed_links = [(73.35, 14.75, 73.35, 9.25, 73.35, 12.0),
                (117.36, 28.75, 117.36, 23.25, 117.36, 26.0)]
for x1, y1, x2, y2, mx, my in closed_links:
    c.line(sx(x1) * MM, Y(sy(y1)), sx(x2) * MM, Y(sy(y2)))
    c.setLineWidth(0.3 * MM)
    c.line(sx(mx - 1.6) * MM, Y(sy(my - 1.6)), sx(mx + 1.6) * MM, Y(sy(my + 1.6)))
    c.line(sx(mx - 1.6) * MM, Y(sy(my + 1.6)), sx(mx + 1.6) * MM, Y(sy(my - 1.6)))
    c.setLineWidth(0.25 * MM)
pieces = [('SAS INTÉRIEUR', 73.35, 5.0), ('SALLE DE TRI', 29.34, 19.0),
          ('GALERIE', 73.35, 19.0), ('REPROGRAPHIE', 117.36, 19.0),
          ('RÉSERVE', 29.34, 33.0), ('ACCUEIL', 73.35, 33.0), ('VESTIAIRE', 117.36, 33.0)]
for name, x_c, y_c in pieces:
    c.setStrokeGray(0.4)
    c.setLineWidth(0.25 * MM)
    c.rect(sx(x_c - BW / 2) * MM, Y(sy(y_c + BH / 2)), BW * S * MM, BH * S * MM, stroke=1, fill=0)
for name, x_c, y_c in pieces:
    vis = width_pt(name, 11.5 * S, 'SS3-SB')
    stext(name, 'SS3-SB', 11.5 * S, 0.0, sx(x_c) - (vis * MMp) / 2, sy(y_c + 1.4))
c.setStrokeGray(0.4)
c.setLineWidth(0.25 * MM)
stext('LÉGENDE', 'SS3-SB', 10 * S, 0.14, sx(1), sy(41.3))
c.line(sx(1) * MM, Y(sy(44.5)), sx(13) * MM, Y(sy(44.5)))
stext('Trait continu : passage ouvert.', 'SS3', 11.5 * S, 0.0, sx(16), sy(45.9))
c.line(sx(1) * MM, Y(sy(48.7)), sx(13) * MM, Y(sy(48.7)))
c.setLineWidth(0.3 * MM)
c.line(sx(5.4) * MM, Y(sy(47.1)), sx(8.6) * MM, Y(sy(50.3)))
c.line(sx(5.4) * MM, Y(sy(50.3)), sx(8.6) * MM, Y(sy(47.1)))
stext('Trait barré d’un X : passage fermé.', 'SS3', 11.5 * S, 0.0, sx(16), sy(50.5))
# parcours validé : trait noir épais + flèches
c.setStrokeGray(0)
c.setLineWidth(0.8 * MM)
route = [(73.35, 28.75, 73.35, 23.25), (90.85, 19.0, 99.86, 19.0), (103.99, 14.75, 86.71, 9.25)]
for x1, y1, x2, y2 in route:
    c.line(sx(x1) * MM, Y(sy(y1)), sx(x2) * MM, Y(sy(y2)))
    dx, dy = x2 - x1, y2 - y1
    Lg = math.hypot(dx, dy)
    ux, uy = dx / Lg, dy / Lg
    px, py = -uy, ux
    basex, basey = x2 - ux * 3.4, y2 - uy * 3.4
    p = c.beginPath()
    p.moveTo(sx(x2) * MM, Y(sy(y2)))
    p.lineTo(sx(basex + px * 1.5) * MM, Y(sy(basey + py * 1.5)))
    p.lineTo(sx(basex - px * 1.5) * MM, Y(sy(basey - py * 1.5)))
    p.close()
    c.drawPath(p, stroke=0, fill=1)
y = svg_top + 51.8 * S
print(f'PAGE 6 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 7 — ÉNIGME 06 + BILAN (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 06', 'LA PORTE SANS NOM')

y = rubrique('RÉPONSE', y, xr)
y = para(['Porte IV.'], 'SS3', 12, 14.5, 0.0, xr, y)
y += 0.2

y = rubrique('RAISONNEMENT', y, xr)
y = para(['Il faut croiser trois informations :'], 'SS3', 12, 14.5, 0.0, xr, y)
y = bullets(['Référence obtenue dans l’énigme 01 : A-184.',
             'Badge repéré dans l’énigme 03 : 5831.',
             'Mouvement concerné après la fermeture : Entrée.'], xr, y)
y += 0.2
y = table(xr, y, [20.0, 32.0, 48.0, 50.8], [('Porte', 'Référence', 'Badge mentionné', 'Mouvement'),
                                             ('I', 'A-180', '5831', 'Entrée'),
                                             ('II', 'A-184', '8624', 'Entrée'),
                                             ('III', 'A-184', '5831', 'Sortie'),
                                             ('IV', 'A-184', '5831', 'Entrée')])
y += 0.2
y = bullets(['Porte I : la référence A-180 ne correspond pas à A-184.',
             'Porte II : le badge 8624 ne correspond pas au badge 5831.',
             'Porte III : la ligne concerne une sortie, pas une entrée.',
             'Porte IV : les trois critères correspondent.'], xr, y)
y += 0.15
y = para(['Le dossier recherché se trouve donc derrière la porte IV.'], 'SS3', 12, 14.5, 0.0, xr, y)
y += 0.2

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = para(['Porte : IV.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Badge utilisé : 5831.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Propriétaire officiel : Camille.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Heure réelle de l’entrée : 22 h 06.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y += 0.2

y = rubrique('BILAN DU DOSSIER 01', y, xr)
gut = 6.0
col_w = (150.8 - gut) / 2
y0 = y
yA = para(['Ce qui est établi'], 'SS3-SB', 12, LH_LAB, 0.02, xr, y0)
yA += 0.1
yA = bullets(['Le badge 5831 a été utilisé pour entrer à 22 h 06, après la fermeture de 22 h 00.',
              'Ce badge est officiellement attribué à Camille.',
              'Le répertoire situe le dossier recherché derrière la porte IV.',
              'Le récit final montre que l’intitulé « Salle des identités » a été effacé d’une ancienne liste d’orientation.'],
             xr, yA, maxw_mm=col_w, gap=0.02)
yB = para(['Ce qui reste inconnu'], 'SS3-SB', 12, LH_LAB, 0.02, xr + col_w + gut, y0)
yB += 0.1
yB = bullets(['L’identité de la personne qui portait le badge.',
              'Le motif de cette entrée.',
              'L’identité de l’auteur de la note.',
              'L’auteur et la raison de l’effacement sur l’ancienne liste.',
              'Les liens éventuels entre ces éléments.'],
             xr + col_w + gut, yB, maxw_mm=col_w, gap=0.02)
y = max(yA, yB)
y += 0.3
y = prose('Précision finale : L’intitulé effacé est un élément du récit ; il ne demande aucune recherche supplémentaire.', xr, y, lh=14.5)
print(f'PAGE 7 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 8 — SÉPARATION DOSSIER 02 (verso)
# =====================================================================
xv = 12.0
y = 12.0
y = para(['SOLUTIONS — DOSSIER 02'], 'SS3-B', 20, 24, 0.015, xv, y)
y += 2.5
y = para(['LA SALLE DES IDENTITÉS'], 'SS3-SB', 14, 17, 0.10, xv, y)
y += 2.0
c.setStrokeGray(0.4)
c.setLineWidth(0.2 * MM)
c.line(xv * MM, Y(y + 0.1), (xv + 150.8) * MM, Y(y + 0.1))
y += 0.2 + 3.0
y = para(['Énigmes 07 à 12'], 'SS3-SB', 12, 14, 0.08, xv, y)
y += 8.0
box_top = y
y += 2.5
y = prose('Les pages suivantes révèlent les réponses des énigmes 07 à 12.', xv + 2.5, y)
y += 2.5
c.setStrokeGray(0.4)
c.setLineWidth(0.25 * MM)
c.rect(xv * MM, Y(y), 150.8 * MM, (y - box_top) * MM, stroke=1, fill=0)
print(f'PAGE 8 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

D2HEAD = 'SOLUTIONS — DOSSIER 02 — LA SALLE DES IDENTITÉS'

# =====================================================================
# PAGE 9 — ÉNIGME 07 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 07', 'DEUX FICHES POUR UN VISAGE', head=D2HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['Rubrique en contradiction : date de naissance.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = para(['Fiche A : 14 mars 1987.'], 'SS3', 12, LH_PROSE, 0.0, xr + 6.0, y)
y = para(['Fiche B : 14 mars 1997.'], 'SS3', 12, LH_PROSE, 0.0, xr + 6.0, y)
y = para(['Dossier R-214 — Lucie Morel.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('La règle du service indique que les mises à jour ordinaires peuvent modifier le domicile et l’activité professionnelle, tandis que les données de naissance sont des données fixes du dossier.', xr, y)
y += 0.5
y = prose('Les deux fiches portent le même numéro permanent R-214, le même nom et le même prénom. Trois rubriques diffèrent :', xr, y)
y += 0.5
y = table(xr, y, [42.0, 54.0, 54.8], [('Rubrique', 'Fiche A', 'Fiche B'),
                                      ('Date de naissance', '14 mars 1987', '14 mars 1997'),
                                      ('Adresse', '8, rue des Tilleuls', '21, rue des Tilleuls'),
                                      ('Profession', 'Relieuse', 'Employée municipale')])
y += 0.8
y = bullets(['L’écart d’adresse peut résulter d’une mise à jour ordinaire.',
             'L’écart de profession peut résulter d’une mise à jour ordinaire.',
             'L’écart de date de naissance, lui, contredit la règle : les deux valeurs sont censées rester identiques.'], xr, y)
y += 0.3
y = prose('La contradiction porte donc sur la date de naissance : 14 mars 1987 contre 14 mars 1997.', xr, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = para(['Numéro permanent : R-214.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Date sur la fiche A : 14 mars 1987.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Date sur la fiche B : 14 mars 1997.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xr)
y = prose('Aucune des deux fiches n’est marquée « annulée ». La contradiction ne permet pas de choisir laquelle croire : elle signale un écart à vérifier, sans accuser personne ni conclure à une falsification.', xr, y)
print(f'PAGE 9 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 10 — ÉNIGME 08 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 08', 'LES NOMS DÉPLACÉS', head=D2HEAD)

y = rubrique('RÉPONSE', y, xv)
y = table(xv, y, [22.0, 62.0, 66.8], [('Case', 'Nom', 'Numéro permanent'),
                                      ('01', 'Élise Morand', 'R-308'),
                                      ('02', 'Nadia Moreau', 'R-162'),
                                      ('03', 'Nadir Moreau', 'R-196'),
                                      ('04', 'Adrien Morel', 'R-137'),
                                      ('05', 'Lucie Morel', 'R-214'),
                                      ('06', 'Lucien Morel', 'R-275')])
y += 0.8
y = para(['L’enveloppe R-214 se trouve donc dans la case 05.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Les six cartes portent un nom, un prénom et un numéro permanent ; elles ont été déposées dans le désordre. La consigne demande de les classer dans l’ordre alphabétique du meuble.', xv, y)
y += 0.5
y = prose('Le tri s’effectue d’abord sur le nom, puis sur le prénom :', xv, y)
y += 0.5
for ln in ['MORAND Élise', 'MOREAU Nadia', 'MOREAU Nadir', 'MOREL Adrien', 'MOREL Lucie', 'MOREL Lucien']:
    y = para([ln], 'SS3', 12, LH_LIST, 0.0, xv + 6.0, y)
y += 0.7
y = prose('Plusieurs noms sont identiques : il faut alors départager par le prénom — Nadia avant Nadir, Adrien avant Lucie avant Lucien. Cet ordre remplit les cases 01 à 06 sans ambiguïté.', xv, y)
y += 0.5
y = prose('Lucie Morel arrive en cinquième position : la case 05 lui revient, et l’enveloppe du dossier R-214 est rangée à la place prévue pour son nom.', xv, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xv)
y = prose('La correspondance complète entre les cases 01 à 06, les six noms et leurs numéros permanents.', xv, y)
y = para(['Case de l’enveloppe R-214 : 05.'], 'SS3', 12, LH_LIST, 0.0, xv, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xv)
y = prose('L’enveloppe R-214 était bien dans sa case prévue. C’est la carte qui permet de la retrouver qui était posée sur la tablette, et l’on ne sait pas depuis quand. Cet écart ne prouve ni remplacement de l’enveloppe, ni sabotage.', xv, y)
print(f'PAGE 10 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 11 — ÉNIGME 09 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 09', 'L’ADRESSE IMPOSSIBLE', head=D2HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['Adresse exclue : C — 12, rue des Horlogers.'], 'SS3-B', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Le plan de contrôle donne l’intégralité des adresses des trois voies au moment de l’établissement du relevé :', xr, y)
y += 0.5
for ln in ['Rue des Tilleuls : côtés pairs 2 à 8, côtés impairs 15 à 21.',
           'Rue des Horlogers : côtés pairs 2 à 10, côtés impairs 1 à 9.',
           'Passage des Verriers : côtés impairs 1 à 7.']:
    y = para([ln], 'SS3', 12, LH_LIST, 0.0, xr + 6.0, y)
y += 0.7
y = bullets(['A — 8, rue des Tilleuls : le rectangle 8 figure au côté pair.',
             'B — 21, rue des Tilleuls : le rectangle 21 figure au côté impair.',
             'C — 12, rue des Horlogers : aucun rectangle 12 n’existe ; le côté pair s’arrête au numéro 10.',
             'D — 7, passage des Verriers : le rectangle 7 figure au côté impair.'], xr, y)
y += 0.3
y = prose('Une seule adresse du relevé ne correspond à aucune adresse du plan : C — 12, rue des Horlogers.', xr, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = para(['Adresse : C — 12, rue des Horlogers.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = prose('Justification : la rue des Horlogers côté pair s’arrête au numéro 10 ; l’adresse 12 n’est pas au plan.', xr, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xr)
y = prose('Le relevé porte le tampon « Adresses vérifiées » : le contrôle est annoncé, mais le plan ne le confirme pas. Le tampon ne prouve pas la vérification, et l’absence d’une adresse sur le plan ne prouve pas que Lucie Morel n’a jamais vécu ailleurs. Les deux adresses des Tilleuls restent possibles.', xr, y)
print(f'PAGE 11 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 12 — ÉNIGME 10 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 10', 'LE PORTRAIT ABSENT', head=D2HEAD)

y = rubrique('RÉPONSE', y, xv)
y = table(xv, y, [55.0, 45.0, 50.8], [('Personne', 'N° permanent', 'Portrait'),
                                      ('Nadia Moreau', 'R-162', 'D'),
                                      ('Nadir Moreau', 'R-196', 'C'),
                                      ('Adrien Morel', 'R-137', 'A'),
                                      ('Lucien Morel', 'R-275', 'B'),
                                      ('Élise Morand', 'R-308', 'absent')])
y += 0.8
y = para(['De qui manque-t-il le portrait ? Élise Morand — R-308.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = prose('La règle de contrôle impose que les trois caractéristiques du portrait — lunettes, col, raie — concordent avec le signalement, et qu’un portrait ne soit attribué qu’une seule fois.', xv, y)
y += 0.5
y = bullets(['Nadia Moreau : lunettes rondes, col à revers, raie à gauche → carte D.',
             'Nadir Moreau : sans lunettes, foulard, raie à droite → carte C.',
             'Adrien Morel : lunettes rondes, foulard, raie à gauche → carte A.',
             'Lucien Morel : lunettes rectangulaires, col à revers, raie à droite → carte B.'], xv, y)
y += 0.3
y = prose('Élise Morand est signalée sans lunettes, col à revers, raie à droite. Aucune carte ne réunit ces trois traits : la carte C a un foulard, pas un col à revers. Son emplacement reste vide.', xv, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xv)
y = prose('La correspondance complète entre les cinq personnes et les quatre portraits, avec la mention « absent » pour la cinquième.', xv, y)
y = para(['Portrait absent : Élise Morand — R-308.'], 'SS3', 12, LH_LIST, 0.0, xv, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xv)
y = prose('Un portrait absent n’est pas une personne disparue : c’est une pièce manquante dans la planche de contrôle. Aucune conclusion sur ce qu’est devenue Élise Morand ne peut être tirée de cette seule absence.', xv, y)
print(f'PAGE 12 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 13 — ÉNIGME 11 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 11', 'LES SIGNATURES TÉMOINS', head=D2HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['Bordereau en incohérence : C — Rectification de la date de naissance.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = para(['Nom imprimé : Salomé Rivet.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = para(['Paraphe : il correspond au modèle de Victor Lenoir.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y = para(['Cela ne prouve pas qui l’a tracé.'], 'SS3', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('La convention du service décrit trois repères fixes : un signe central, des traits placés dessous et un éventuel point final. Pour être conforme, le paraphe doit correspondre aux trois repères du modèle associé au nom imprimé.', xr, y)
y += 0.5
y = table(xr, y, [20.0, 33.0, 37.0, 22.0, 38.8], [('Modèle', 'Agent', 'Signe central', 'Traits', 'Point final'),
                                                  ('1', 'Agnès Borel', 'boucle fermée', 'un', 'présent'),
                                                  ('2', 'Victor Lenoir', 'boucle fermée', 'deux', 'absent'),
                                                  ('3', 'Salomé Rivet', 'angle ouvert', 'deux', 'présent')])
y += 0.8
y = bullets(['Bordereau A, imprimé Agnès Borel : boucle fermée, un trait, point présent — conforme au modèle 1.',
             'Bordereau B, imprimé Victor Lenoir : boucle fermée, deux traits, point absent — conforme au modèle 2.',
             'Bordereau C, imprimé Salomé Rivet : boucle fermée, deux traits, point absent — ce paraphe correspond au modèle de Victor Lenoir, incompatible avec le nom imprimé (le modèle 3 attend un angle ouvert et un point présent).'], xr, y)
y += 1.4

y = rubrique('CE QUE VOUS DEVIEZ NOTER', y, xr)
y = para(['Bordereau : C.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Objet : Rectification de la date de naissance.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = para(['Les deux noms : Salomé Rivet (imprimé), Victor Lenoir (modèle du paraphe).'], 'SS3', 12, LH_LIST, 0.0, xr, y)
y = prose('Ce bordereau porte la mention « Remplace l’indication précédente » : l’indication précédente n’est pas jointe. Cette pièce manquante donne une raison de chercher un état antérieur de la date de naissance.', xr, y)
y += 1.4

y = rubrique('POINT DE VIGILANCE', y, xr)
y = prose('Un paraphe incompatible avec le nom imprimé ne suffit pas à prouver une falsification : la comparaison établit un désaccord documentaire. Le paraphe correspond au modèle de Victor Lenoir ; cela ne permet pas d’affirmer que Victor Lenoir l’a tracé, ni de connaître son intention.', xr, y)
print(f'PAGE 13 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 14 — ÉNIGME 12 + BILAN DU DOSSIER 02 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 12', 'L’IDENTITÉ D’ORIGINE', head=D2HEAD)

y = rubrique('RÉPONSE', y, xv)
y = para(['Version retenue : D.'], 'SS3-B', 12, LH_PROSE, 0.0, xv, y)
y = para(['Premier dossier de la série documentée : R-214 — Lucie Morel.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y = para(['Double d’expédition : expéditrice Lucie Morel.'], 'SS3', 12, LH_PROSE, 0.0, xv, y)
y += 0.5

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Les deux extraits se rattachent au même dossier R-214 et décrivent l’état antérieur aux modifications : des repères à rapprocher, et non deux sources indépendantes.', xv, y)
y += 0.4
y = bullets(['A — 21, rue des Tilleuls : numéro impair, contraire au relevé.',
             'B — 14 mars 1997 : la date ne correspond pas au relevé (14 mars 1987).',
             'C — 12, rue des Horlogers : la voie ne correspond pas au relevé (rue des Tilleuls) ; le plan confirme ensuite que cette adresse n’existe pas.',
             'D — 14 mars 1987, 8, rue des Tilleuls : date, voie, côté pair et adresse existante concordent.'], xv, y)
y += 0.3
y = prose('La trace 001 : R-214 est le premier dossier modifié de cette série.', xv, y)
y += 0.4
y = prose('Au dos du feuillet, le double d’expédition mentionne un pli « Enveloppe grise — invitation à consulter les archives » et, dans la case « Expéditrice », un nom : Lucie Morel.', xv, y)
y += 0.5

y = rubrique('POINT DE VIGILANCE', y, xv)
y = prose('Version D : conforme aux pièces antérieures aux modifications, sans preuve définitive. Consigne : substitution volontaire et retrait du classement courant, et non une destruction. Plan de l’énigme 09 : vérification complémentaire, pas une étape obligatoire.', xv, y)
y += 0.5

y = rubrique('BILAN DU DOSSIER 02', y, xv)
gut = 6.0
col_w = (150.8 - gut) / 2
y0 = y
yA = para(['Ce qui est établi'], 'SS3-SB', 12, LH_LAB, 0.02, xv, y0)
yA += 0.1
yA = bullets(['Dates de naissance incompatibles : 14 mars 1987 / 14 mars 1997.',
              'Enveloppe R-214 dans la case 05 ; carte de renvoi déplacée.',
              'Adresse « 12, rue des Horlogers » absente du plan.',
              'Portrait d’Élise Morand (R-308) absent de la planche.',
              'Bordereau C : paraphe conforme au modèle de Victor Lenoir, mais nom imprimé Salomé Rivet.',
              'Version D conforme aux pièces antérieures ; R-214 premier dossier.',
              'La version antérieure documentée porte la date du 14 mars 1987.'],
             xv, yA, maxw_mm=col_w, gap=0.02)
yB = para(['Ce qui reste inconnu'], 'SS3-SB', 12, LH_LAB, 0.02, xv + col_w + gut, y0)
yB += 0.1
yB = bullets(['L’histoire complète des modifications reste à établir.',
              'Qui a déplacé la carte de renvoi, et depuis quand.',
              'Qui a apposé le tampon « Adresses vérifiées ».',
              'Ce qu’il en est d’Élise Morand.',
              'Qui a tracé le paraphe du bordereau C, et pourquoi.',
              'Qui a réalisé les substitutions, et pour quel motif.',
              'Où se trouve Lucie Morel.'],
             xv + col_w + gut, yB, maxw_mm=col_w, gap=0.02)
y = max(yA, yB)
y += 0.1
y = prose('Précision finale : ces pièces relient Lucie Morel à l’invitation initiale, sans identifier l’auteur des modifications.', xv, y, lh=14.5)
print(f'PAGE 14 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# -*- coding: utf-8 -*-
# =====================================================================
# D3HEAD — en-tête des pages du dossier 03
# =====================================================================
D3HEAD = 'SOLUTIONS — DOSSIER 03 — LE COURRIER INTERCEPTÉ'

# =====================================================================
# PAGE 15 — ÉNIGME 13 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 13', 'LA LETTRE DÉCALÉE', head=D3HEAD)

y = rubrique('RÉPONSE', y, xr)
y = prose('La lettre concerne le dossier R-214, mais elle a été classée dans R-241.', xr, y)
y += 0.5
y = prose('Elle est signée par Lucie Morel et porte la référence de courrier C-42.', xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Les mentions du document ont des fonctions différentes :', xr, y)
y += 0.4
y = bullets(['Lucie Morel est la signataire.',
             'R-214 est le dossier concerné par la lettre.',
             'C-42 est la référence du courrier.',
             'R-241 est le dossier dans lequel la lettre a été retrouvée.'], xr, y)
y += 0.5
y = prose('Pour contrôler le classement, il faut comparer le dossier concerné au dossier de rangement.', xr, y)
y += 0.5
y = prose('R-214 et R-241 sont deux références différentes. La lettre ne se trouve donc pas dans le dossier auquel elle se rapporte.', xr, y)
y += 0.5
y = prose('Le mot « décalée » désigne ici un déplacement documentaire. Il n’annonce pas un décalage de lettres à déchiffrer.', xr, y)
y += 1.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('Une anomalie de classement est établie.', xr, y)
y += 0.5
y = prose('En revanche, ces seules mentions ne permettent pas de déterminer qui a déplacé la lettre ni si ce déplacement était volontaire.', xr, y)
y += 1.4

y = rubrique('À CONSERVER', y, xr)
for t in ['Signataire : Lucie Morel.',
          'Dossier concerné : R-214.',
          'Dossier de rangement : R-241.',
          'Référence du courrier : C-42.',
          'Dépôt : J−1, avant la remise de l’enveloppe grise.']:
    y = para([t], 'SS3', 12, LH_LIST, 0.0, xr, y)
print(f'PAGE 15 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 16 — ÉNIGME 14 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 14', 'LES ENVELOPPES DATÉES', head=D3HEAD)

y = rubrique('RÉPONSE', y, xv)
y = prose('L’ordre des dépôts, du plus ancien au plus récent, est :', xv, y)
y += 0.5
y = para(['C-41 → C-43 → C-45 → C-42 → C-44.'], 'SS3-SB', 12, LH_PROSE, 0.0, xv, y)
y += 0.5
y = prose('Le pli déposé immédiatement avant C-42 est C-45.', xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Il faut utiliser les cachets de dépôt, et non les cachets de tri.', xv, y)
y += 0.8
y = table(xv, y, [60.0, 90.8], [('Courrier', 'Dépôt'),
                                ('C-41', 'J−2 — 16 h 40'),
                                ('C-43', 'J−1 — 09 h 10'),
                                ('C-45', 'J−1 — 14 h 50'),
                                ('C-42', 'J−1 — 18 h 25'),
                                ('C-44', 'J0 — 08 h 15')])
y += 1.0
y = prose('On compare d’abord les jours.', xv, y)
y += 0.5
y = prose('À l’intérieur de J−1, les heures donnent l’ordre : 09 h 10, puis 14 h 50, puis 18 h 25.', xv, y)
y += 0.5
y = prose('C-45 précède donc directement C-42 dans l’ordre des dépôts.', xv, y)
y += 1.4

y = rubrique('DÉPÔT ET TRI\u00A0: DEUX ÉTAPES DISTINCTES', y, xv)
y = prose('La question porte sur la prise en charge initiale des courriers\u00A0: il faut donc comparer les cachets de dépôt.', xv, y)
y += 0.5
y = prose('Dans ce lot, les cachets de tri conduisent au même ordre relatif.', xv, y)
y += 0.5
y = prose('Cela ne change pas la réponse, mais ces cachets renseignent une autre étape du parcours et ne prouvent pas la remise au destinataire.', xv, y)
y += 1.4

y = rubrique('À CONSERVER', y, xv)
for t in ['Pli à examiner : C-45.',
          'Dépôt : J−1 — 14 h 50.']:
    y = para([t], 'SS3', 12, LH_LIST, 0.0, xv, y)
print(f'PAGE 16 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 17 — ÉNIGME 15 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 15', 'LE TÉLÉGRAMME LACUNAIRE', head=D3HEAD)

y = rubrique('RÉPONSE', y, xr)
for t in ['1. CONSERVEZ L’ORIGINAL.',
          '2. DÉPLACEZ LE DOUBLE.',
          '3. NE DÉTRUISEZ PAS LE REGISTRE.']:
    y = para([t], 'SS3-SB', 12, LH_PROSE, 0.0, xr, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Aucune instruction n’autorise la destruction d’un document.', xr, y)
y += 0.5
y = prose('Le verbe DÉTRUISEZ doit donc occuper la troisième instruction, où il est encadré par la négation : « NE … PAS ».', xr, y)
y += 0.5
y = prose('La première instruction concerne la pièce unique : il s’agit de l’ORIGINAL.', xr, y)
y += 0.5
y = prose('Le déplacement ne concerne pas l’original. Le premier verbe est donc CONSERVEZ.', xr, y)
y += 0.5
y = prose('Il reste DÉPLACEZ pour la deuxième instruction.', xr, y)
y += 0.5
y = prose('Le DOUBLE n’est pas l’objet de la troisième instruction. Il appartient donc à la deuxième.', xr, y)
y += 0.5
y = prose('Le dernier nom disponible, REGISTRE, complète la troisième instruction.', xr, y)
y += 0.5
y = prose('Les six mots sont ainsi utilisés une seule fois.', xr, y)
y += 1.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('La dépêche demande de conserver l’original, de déplacer le double et de ne pas détruire le registre.', xr, y)
y += 0.5
y = prose('Elle ne prouve pas que ces instructions ont été exécutées et ne donne aucun lieu de conservation.', xr, y)
y += 1.4

y = rubrique('À CONSERVER', y, xr)
y = para(['Les trois instructions complètes.'], 'SS3', 12, LH_LIST, 0.0, xr, y)
print(f'PAGE 17 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 18 — ÉNIGME 16 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 16', 'LE CASIER DES SYMBOLES', head=D3HEAD)

y = rubrique('RÉPONSE', y, xv)
y = para(['Il faut ouvrir le compartiment 05.'], 'SS3-SB', 12, LH_PROSE, 0.0, xv, y)
y += 1.4

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Le renvoi demande une réponse jointe au courrier.', xv, y)
y += 0.5
y = prose('Dans la légende du meuble, cette catégorie correspond au triangle vide.', xv, y)
y += 0.5
y = prose('Deux compartiments portent ce symbole :', xv, y)
y += 0.3
y = bullets(['le compartiment 02, marqué J0 ;',
             'le compartiment 05, marqué J−1.'], xv, y)
y += 0.5
y = prose('Le pli de la dépêche est C-45. L’énigme 14 établit qu’il a été déposé à J−1, à 14 h 50.', xv, y)
y += 0.5
y = prose('Le compartiment recherché doit donc réunir :', xv, y)
y += 0.3
y = bullets(['le triangle vide ;',
             'le repère J−1.'], xv, y)
y += 0.5
y = prose('Seul le compartiment 05 satisfait ces deux critères.', xv, y)
y += 1.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xv)
y = prose('Le classement conduit à une réponse rattachée au courrier.', xv, y)
y += 0.5
y = prose('Il ne prouve ni son authenticité ni la réception effective du courrier par son destinataire.', xv, y)
y += 0.5
y = prose('Le repère J−1 concerne le dépôt du courrier initial, pas la rédaction de la réponse.', xv, y)
y += 1.4

y = rubrique('À CONSERVER', y, xv)
for t in ['Compartiment : 05.',
          'Catégorie : réponses jointes.',
          'Symbole : triangle vide.',
          'Jour de dépôt : J−1.']:
    y = para([t], 'SS3', 12, LH_LIST, 0.0, xv, y)
print(f'PAGE 18 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 19 — ÉNIGME 17 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 17', 'LA RÉPONSE FALSIFIÉE', head=D3HEAD)

y = rubrique('RÉPONSE', y, xr)
y = prose('La réponse B, concernant C-45, est incompatible avec la chronologie de circulation.', xr, y)
y += 1.4

y = rubrique('TABLEAU DE VÉRIFICATION', y, xr)
t17_cols = [18.5, 19.5, 32.5, 43.0, 37.3]
t17_hdr = [['Réponse'], ['Courrier'], ['Passage au tri'], ['Réponse enregistrée'], ['Chronologie', 'possible']]
t17_rows = [('A', 'C-42', 'J0 — 09 h 00', 'J0 — 09 h 20', 'Oui'),
            ('B', 'C-45', 'J0 — 08 h 35', 'J−1 — 16 h 10', 'Non'),
            ('C', 'C-43', 'J−1 — 15 h 40', 'J−1 — 16 h 10', 'Oui')]
pad17 = 0.2
row17 = LH_LIST * MMp + 2 * pad17
hdr17 = 2 * LH_LIST * MMp + 2 * pad17
tab_top = y
c.setStrokeGray(0.4)
c.setLineWidth(0.2 * MM)
c.rect(xr * MM, Y(tab_top + hdr17 + 3 * row17), sum(t17_cols) * MM, (hdr17 + 3 * row17) * MM, stroke=1, fill=0)
c.setLineWidth(0.25 * MM)
c.line(xr * MM, Y(tab_top + hdr17), (xr + sum(t17_cols)) * MM, Y(tab_top + hdr17))
c.setStrokeGray(0.6)
c.setLineWidth(0.15 * MM)
cx = xr
for wcol in t17_cols[:-1]:
    cx += wcol
    c.line(cx * MM, Y(tab_top), cx * MM, Y(tab_top + hdr17 + 3 * row17))
for k in range(3):
    c.line(xr * MM, Y(tab_top + hdr17 + k * row17), (xr + sum(t17_cols)) * MM, Y(tab_top + hdr17 + k * row17))
cx = xr
for hdr_lines, wcol in zip(t17_hdr, t17_cols):
    for k, hl in enumerate(hdr_lines):
        line1(hl, 'SS3-SB', 12, LH_LIST, 0.0, cx + 2.0, tab_top + pad17 + k * LH_LIST * MMp)
    cx += wcol
for r, row in enumerate(t17_rows):
    cx = xr
    rt = tab_top + hdr17 + r * row17
    for j, cell in enumerate(row):
        line1(cell, 'SS3', 12, LH_LIST, 0.0, cx + 2.0, rt + pad17)
        cx += t17_cols[j]
y = tab_top + hdr17 + 3 * row17
y += 1.4

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Chaque réponse affirme que l’original physique a déjà été reçu et ouvert au moment de son enregistrement.', xr, y)
y += 0.5
y = prose('Or les plis doivent obligatoirement passer au bureau de tri avant leur remise.', xr, y)
y += 0.5
y = prose('Pour B, la réception est affirmée dès J−1 à 16 h 10, alors que C-45 ne passe au tri qu’à J0 à 08 h 35.', xr, y)
y += 0.5
y = prose('La réception décrite ne peut donc pas avoir été acquise au moment indiqué.', xr, y)
y += 0.5
y = prose('Pour A et C, l’enregistrement est postérieur au passage au tri. Leur chronologie est possible, sans que cela suffise à prouver leur authenticité.', xr, y)
y += 1.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('La réponse B ne peut pas être exacte dans l’état où elle est enregistrée.', xr, y)
y += 0.5
y = prose('Ces documents ne permettent pas encore de déterminer si son texte a été inventé, sa date altérée ou son rattachement modifié.', xr, y)
y += 0.5
y = prose('Ils ne permettent pas non plus de désigner un responsable.', xr, y)
y += 1.4

y = rubrique('À CONSERVER', y, xr)
for t in ['Réponse écartée : B.',
          'Courrier : C-45.',
          'Réponse enregistrée : J−1 — 16 h 10.',
          'Passage au tri : J0 — 08 h 35.']:
    y = para([t], 'SS3', 12, LH_LIST, 0.0, xr, y)
print(f'PAGE 19 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 20 — ÉNIGME 18 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 18', 'LE PLI JAMAIS DISTRIBUÉ', head=D3HEAD)

y = rubrique('RÉPONSE', y, xv)
y = prose('Le pli C-45 correspond à la fiche B.', xv, y)
y += 0.5
y = prose('Il a été retourné à son expéditeur sans remise au destinataire.', xv, y)
y += 1.4

y = rubrique('CORRESPONDANCES COMPLÈTES', y, xv)
y = table(xv, y, [32.0, 15.0, 36.0, 24.0, 43.8], [('Courrier', 'Fiche', 'Service', 'Feuillets', 'Dépôt'),
                                                   ('C-41', 'D', 'Inventaire', '2', 'J−2'),
                                                   ('C-42', 'E', 'Inventaire', '3', 'J−1'),
                                                   ('C-43', 'C', 'Greffe', '2', 'J−1'),
                                                   ('C-44', 'A', 'Greffe', '3', 'J0'),
                                                   ('C-45', 'B', 'Inventaire', '2', 'J−1')])
y += 1.0

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Chaque rapprochement exige de vérifier les trois caractéristiques.', xv, y)
y += 0.5
y = prose('C-41 et C-45 ont le même service destinataire et le même nombre de feuillets. Le jour de dépôt les distingue :', xv, y)
y += 0.3
y = bullets(['J−2 pour C-41 ;', 'J−1 pour C-45.'], xv, y)
y += 0.5
y = prose('La fiche B appartient donc à C-45.', xv, y)
y += 0.5
y = prose('Elle décrit le parcours : « Tri → mise à l’écart sur instruction → retour définitif à l’expéditeur. »', xv, y)
y += 0.5
y = prose('Elle précise : « Aucune remise au destinataire. »', xv, y)
y += 0.5
y = prose('La clôture du mouvement est enregistrée à J0, à 11 h 05.', xv, y)
y += 1.4

y = rubrique('LES DEUX MENTIONS DÉCISIVES', y, xv)
y = prose('Le « retour définitif à l’expéditeur » établit qu’il ne s’agit pas d’une livraison simplement en attente.', xv, y)
y += 0.5
y = prose('La « mise à l’écart sur instruction » établit une intervention dans l’acheminement.', xv, y)
y += 1.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xv)
y = prose('Le pli n’a pas été remis à son destinataire dans le parcours retracé par cette fiche.', xv, y)
y += 0.5
y = prose('L’identité de l’auteur de l’instruction, celle de l’exécutant et leur motif restent inconnus.', xv, y)
y += 1.4

y = rubrique('À CONSERVER', y, xv)
for t in ['Courrier : C-45.',
          'Fiche : B.',
          'Parcours : mise à l’écart sur instruction, puis retour définitif sans remise.',
          'Clôture : J0 — 11 h 05.',
          'Pièce suivante : note de rendez-vous jointe au retour.']:
    y = para([t], 'SS3', 12, LH_LIST, 0.0, xv, y)
print(f'PAGE 20 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 21 — ÉNIGME 19 (recto) — page dense : interlignes resserrés
# =====================================================================
xr = 15.0
LP, LL = 13.5, 13.0
y = entete(xr, 'ÉNIGME 19', 'LE RENDEZ-VOUS HORS REGISTRE', head=D3HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['La note décrit un rendez-vous en salle If, à J−1, de 18 h 15 à 18 h 45.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.3
y = para(['Aucune ligne du registre ne correspond à cette salle et à ce créneau réunis.'], 'SS3', 12, LP, 0.0, xr, y)
y += 1.0

y = rubrique('RAISONNEMENT — LA SALLE', y, xr)
y = para(['La salle doit :'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = bullets(['ne pas donner sur l’extérieur ;',
             'posséder une table fixée au sol ;',
             'n’avoir qu’une porte.'], xr, y, lh=LL, gap=0.02)
y += 0.3
y = para(['Aulne est éliminée parce qu’elle donne sur l’extérieur.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(['Orme est éliminée parce que sa table est mobile.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(['Saule est éliminée parce qu’elle possède deux portes.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(['Seule la salle If satisfait les trois conditions.'], 'SS3', 12, LP, 0.0, xr, y)
y += 1.0

y = rubrique('RAISONNEMENT — LE CRÉNEAU', y, xr)
for t in ['L’échange dure trente minutes, après la relève de 18 h et avant la ronde de 19 h.',
          'Le départ doit se faire sur un quart d’heure, mais ni à l’heure pile ni à la demie.',
          '18 h 00 et 18 h 30 sont donc exclus.',
          'Un départ à 18 h 45 ferait terminer l’échange à 19 h 15, après la ronde.',
          'Il reste 18 h 15, pour une fin à 18 h 45.']:
    y = para(wrap(t, 12, 150.8), 'SS3', 12, LP, 0.0, xr, y)
    y += 0.15
y += 0.85

y = rubrique('RAISONNEMENT — LE REGISTRE', y, xr)
y = para(['La salle If figure au registre :'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = bullets(['de 17 h 30 à 18 h 00 ;',
             'de 18 h 45 à 19 h 00.'], xr, y, lh=LL, gap=0.02)
y += 0.3
y = para(wrap('Le créneau 18 h 15–18 h 45 figure également, mais pour Aulne et Saule.', 12, 150.8), 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(wrap('Aucune inscription ne réunit la salle If et le créneau 18 h 15–18 h 45.', 12, 150.8), 'SS3', 12, LP, 0.0, xr, y)
y += 1.0

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
for t in ['La note affirme qu’un échange s’est tenu selon ces dispositions.',
          'L’extrait complet du registre ne contient aucune inscription correspondante.',
          'Cela établit la non-inscription du rendez-vous décrit, mais ne permet pas de vérifier indépendamment tous les faits relatés dans la note ni d’identifier les participants.']:
    y = para(wrap(t, 12, 150.8), 'SS3', 12, LP, 0.0, xr, y)
    y += 0.15
y += 0.85

y = rubrique('LA PISTE VERS L’ORIGINAL', y, xr)
for t in ['La note indique que l’emplacement de conservation de l’original figure sur la fiche de fabrication du double.',
          'Le document à rechercher est donc cette fiche.',
          'Cette information conduit vers l’atelier, sans révéler encore le lieu de conservation de l’original.']:
    y = para(wrap(t, 12, 150.8), 'SS3', 12, LP, 0.0, xr, y)
    y += 0.15
y += 0.85

y = rubrique('À CONSERVER', y, xr)
for t in ['Jour : J−1.',
          'Salle : If.',
          'Créneau : 18 h 15–18 h 45.',
          'Constat : aucune inscription correspondante.',
          'Document à rechercher : fiche de fabrication du double.']:
    y = para([t], 'SS3', 12, LL, 0.0, xr, y)
print(f'PAGE 21 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()


# =====================================================================
# D4HEAD — en-tête des pages du dossier 04 (ajout : énigmes 20 à 26)
# =====================================================================
D4HEAD = 'SOLUTIONS — DOSSIER 04 — L’ATELIER DES FAUX'


def tablew(x, y, cols, rows, size=11.5, lh_pt=12.5):
    """Tableau à cellules multi-lignes (texte 11,5 pt), hauteur de ligne adaptée."""
    pad = 0.25
    lh = lh_pt * MMp
    tw = sum(cols)
    data = []
    for i, row in enumerate(rows):
        font = 'SS3-SB' if i == 0 else 'SS3'
        lines = [wrap(str(cell), size, cols[j] - 4.0, font) for j, cell in enumerate(row)]
        n = max(len(ls) for ls in lines)
        data.append((font, lines, n * lh + 2 * pad))
    total_h = sum(d[2] for d in data)
    tab_top = y
    yy = tab_top
    for i, (font, lines, h) in enumerate(data):
        cx = x
        for j, ls in enumerate(lines):
            para(ls, font, size, lh_pt, 0.0, cx + 2.0, yy + pad)
            cx += cols[j]
        yy += h
        if i < len(data) - 1:
            c.setStrokeGray(0.4 if i == 0 else 0.6)
            c.setLineWidth((0.25 if i == 0 else 0.15) * MM)
            c.line(x * MM, Y(yy), (x + tw) * MM, Y(yy))
    c.setStrokeGray(0.4)
    c.setLineWidth(0.2 * MM)
    c.rect(x * MM, Y(tab_top + total_h), tw * MM, total_h * MM, stroke=1, fill=0)
    cx = x
    for wcol in cols[:-1]:
        cx += wcol
        c.setStrokeGray(0.6)
        c.setLineWidth(0.15 * MM)
        c.line(cx * MM, Y(tab_top), cx * MM, Y(tab_top + total_h))
    return tab_top + total_h


# =====================================================================
# PAGE 22 — ÉNIGME 20 (verso) — interlignes resserrés (page dense)
# =====================================================================
xv = 12.0
LP, LL = 13.5, 13.0
y = entete(xv, 'ÉNIGME 20', 'LES TAMPONS INVERSÉS', head=D4HEAD)

y = rubrique('RÉPONSE', y, xv)
y = para(['L’empreinte D ne correspond à aucun modèle par simple rotation.'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = prose('Sa disposition correspond à une image réfléchie du modèle M1, éventuellement tournée.', xv, y, lh=LP)
y += 1.0

y = rubrique('RAISONNEMENT', y, xv)
y = para(['Il faut comparer les trois marques ensemble :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['le disque plein ;', 'l’anneau simple ;', 'le double anneau.'], xv, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Une rotation change leur orientation sur la feuille, mais conserve les écarts et l’ordre circulaire des marques.', xv, y, lh=LP)
y += 0.15
y = prose('On peut commencer par aligner mentalement les disques pleins. Les deux autres marques doivent alors coïncider simultanément.', xv, y, lh=LP)
y += 0.15
y = para(['Les cinq empreintes conformes se rattachent aux modèles suivants :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.4
y = tablew(xv, y, [30.0, 30.0, 90.8], [('Empreinte', 'Modèle', 'Rotation horaire du modèle'),
                                      ('A', 'M2', '90°'),
                                      ('B', 'M1', '135°'),
                                      ('C', 'M3', '225°'),
                                      ('E', 'M2', '315°'),
                                      ('F', 'M3', '45°')])
y += 0.5
y = prose('Aucune rotation de M1, M2 ou M3 ne permet de retrouver D.', xv, y, lh=LP)
y += 0.15
y = para(['Pour M1, en partant du disque plein dans le sens horaire :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['l’anneau simple se situe deux intervalles plus loin ;',
             'le double anneau se situe cinq intervalles plus loin.'], xv, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Dans D, ces positions relatives deviennent respectivement six et trois intervalles. Cette disposition est celle d’une réflexion, pas d’une simple rotation.', xv, y, lh=LP)
y += 1.0

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xv)
y = prose('D est incompatible avec les modèles admis par la règle de rotation.', xv, y, lh=LP)
y += 0.15
y = prose('Cette anomalie ne suffit pas à identifier le procédé physique qui l’a produite, une machine ou un opérateur.', xv, y, lh=LP)
y += 0.15
y = prose('Tous les dessins représentent des empreintes vues du côté imprimé : il ne faut pas introduire une inversion supplémentaire liée à la face d’un tampon.', xv, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xv)
for t in ['Empreinte : D.',
          'Modèle de comparaison : M1.',
          'Anomalie : disposition réfléchie, non explicable par rotation seule.']:
    y = para([t], 'SS3', 12, LL, 0.0, xv, y)
print(f'PAGE 22 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 23 — ÉNIGME 21 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 21', 'L’ENCRE ET LA DATE', head=D4HEAD)

y = rubrique('RÉPONSE', y, xr)
for t in ['Lot d’encre : K-8.',
          'Équipement : P-3.',
          'Première production possible : J−1 — 10 h 30.']:
    y = para([t], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = prose('La date déclarée sur E-17, J−2 à 17 h 20, est incompatible avec les relevés.', xr, y, lh=LP)
y += 1.0

y = rubrique('RAISONNEMENT', y, xr)
y = para(['1. Identifier l’encre.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(['Les résultats sont :'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = bullets(['contrôle A : stable ;', 'contrôle B : double liseré.'], xr, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Seul K-8 réunit ces deux caractéristiques.', xr, y, lh=LP)
y += 0.4
y = para(['2. Identifier l’équipement.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
for t in ['P-1 accepte le grand format, mais pas K-8.',
          'P-2 accepte K-8, mais seulement le petit format.',
          'Seul P-3 accepte à la fois K-8 et le grand format.']:
    y = prose(t, xr, y, lh=LP)
    y += 0.15
y += 0.25
y = para(['3. Croiser les disponibilités.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
for t in ['La livraison de K-8 à J−3, à 15 h, ne suffit pas : son emploi n’est autorisé qu’à J−2, à 09 h.',
          'Mais P-3 est démonté de J−2 à 08 h jusqu’à J−1 à 10 h 30.',
          'La production ne devient donc possible qu’à la remise en service de P-3, à J−1 à 10 h 30.']:
    y = prose(t, xr, y, lh=LP)
    y += 0.15
y += 0.25
y = para(['4. Comparer les dates.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = prose('La date déclarée, J−2 à 17 h 20, se situe pendant l’indisponibilité de P-3.', xr, y, lh=LP)
y += 0.15
y = prose('Elle ne peut pas être la date de production de l’épreuve dans le circuit décrit.', xr, y, lh=LP)
y += 1.0

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('La date déclarée n’est pas compatible avec les conditions matérielles documentées.', xr, y, lh=LP)
y += 0.15
y = prose('J−1 à 10 h 30 est une borne de production possible, pas la date effective de fabrication.', xr, y, lh=LP)
y += 0.15
y = prose('À ce stade, le lien matériel entre E-17 et un exemplaire précis n’est pas encore établi.', xr, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xr)
for t in ['Épreuve : E-17.',
          'Encre : K-8.',
          'Équipement : P-3.',
          'Première production possible : J−1 — 10 h 30.',
          'Date déclarée incompatible : J−2 — 17 h 20.']:
    y = para([t], 'SS3', 12, LL, 0.0, xr, y)
print(f'PAGE 23 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 24 — ÉNIGME 22 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 22', 'LES COMMANDES CLASSÉES', head=D4HEAD)

y = rubrique('RÉPONSE', y, xv)
y = tablew(xv, y, [16.0, 27.0, 107.8], [('Rang', 'Facture', 'Objet'),
                                        ('1', 'F-175', 'Visserie de fixation'),
                                        ('2', 'F-318', 'Papier grand format'),
                                        ('3', 'F-604', 'Encre K-8'),
                                        ('4', 'F-257', 'Kit de remise en état P-3'),
                                        ('5', 'F-842', 'Plaque de protection'),
                                        ('6', 'F-931', 'Rubans d’entraînement'),
                                        ('7', 'F-486', 'Matrice de contrôle'),
                                        ('8', 'F-752', 'Contrôle d’atelier')])
y += 0.5
y = para(['La facture demandée est F-257.'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = para(['Elle correspond à la commande Q-47.'], 'SS3', 12, LP, 0.0, xv, y)
y += 1.0

y = rubrique('RAISONNEMENT', y, xv)
y = prose('La position du kit permet de bloquer le classement.', xv, y, lh=LP)
y += 0.15
y = para(['Avant le kit doivent se trouver :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['l’encre, immédiatement avant lui ;',
             'le papier, avant l’encre ;',
             'la visserie, avant le papier.'], xv, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Le kit ne peut donc pas être placé avant le quatrième rang.', xv, y, lh=LP)
y += 0.15
y = para(['Après le kit doivent se trouver :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['deux factures intermédiaires ;',
             'la matrice ;',
             'le contrôle d’atelier, après la matrice.'], xv, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Il faut donc au moins quatre rangs après le kit.', xv, y, lh=LP)
y += 0.15
y = prose('Dans un lot de huit factures, le kit ne peut pas être placé après le quatrième rang.', xv, y, lh=LP)
y += 0.15
y = prose('Il occupe nécessairement le rang 4.', xv, y, lh=LP)
y += 0.15
y = prose('L’encre est donc au rang 3. Le papier et la visserie occupent les rangs 2 et 1.', xv, y, lh=LP)
y += 0.15
y = prose('La matrice est au rang 7, puisque deux factures la séparent du kit. Le contrôle occupe le rang 8.', xv, y, lh=LP)
y += 0.15
y = prose('Les rangs 5 et 6 reviennent à la plaque et aux rubans. La plaque précédant les rubans, leur ordre est fixé.', xv, y, lh=LP)
y += 0.15
y = prose('Le renvoi demande le quatrième rang : F-257, commande Q-47.', xv, y, lh=LP)
y += 1.0

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xv)
y = prose('La commande à examiner est identifiée.', xv, y, lh=LP)
y += 0.15
y = prose('Ce classement ne prouve ni l’ordre des livraisons ni l’utilisation effective du matériel.', xv, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xv)
for t in ['Le classement complet.',
          'Facture retenue : F-257.',
          'Commande : Q-47.']:
    y = para([t], 'SS3', 12, LL, 0.0, xv, y)
print(f'PAGE 24 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 25 — ÉNIGME 23 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 23', 'LES COMMANDES DOUBLES', head=D4HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['Les pièces actives à la clôture sont A, D et E.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = prose('Les pièces incompatibles sont A et E : elles concernent toutes deux la ligne L1, mais indiquent respectivement un et deux kits de remise en état P-3.', xr, y, lh=LP)
y += 1.0

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Il faut reconstruire les statuts à la clôture.', xr, y, lh=LP)
y += 0.4
y = tablew(xr, y, [16.0, 42.0, 92.8], [('Pièce', 'Statut à la clôture', 'Justification'),
                                        ('A', 'Active', 'Admission sans remplacement enregistré.'),
                                        ('B', 'Copie de consultation', 'Reproduction de A, sans admission distincte.'),
                                        ('C', 'Remplacée', 'D lui a été explicitement substituée.'),
                                        ('D', 'Active', 'Admission et substitution à C.'),
                                        ('E', 'Active', 'Admission sans substitution à A.'),
                                        ('F', 'Brouillon', 'Aucune admission.')])
y += 0.5
y = prose('Un indice supérieur ne remplace pas automatiquement une pièce précédente.', xr, y, lh=LP)
y += 0.15
y = prose('E porte l’indice 02, mais aucune substitution à A n’est enregistrée. A reste donc active en même temps que E.', xr, y, lh=LP)
y += 0.15
y = prose('Les quantités sont des totaux, et non des suppléments. Les deux instructions ne peuvent pas être conciliées sur la même ligne.', xr, y, lh=LP)
y += 1.0

y = rubrique('POURQUOI LES AUTRES CAS SONT DIFFÉRENTS', y, xr)
for l1, l2 in [('A et B :', 'B est une copie de consultation, pas une seconde instruction active.'),
               ('C et D :', 'la substitution est explicite. La différence de quantité relève d’un remplacement enregistré.'),
               ('E et F :', 'F n’est pas admise. Son indice 03 ne lui donne aucun effet.')]:
    y = para([l1], 'SS3-SB', 12, LL, 0.0, xr + 4.0, y)
    y = prose(l2, xr + 4.0, y, lh=LL)
    y += 0.3
y += 0.4

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('Le dossier conserve deux instructions actives incompatibles pour L1.', xr, y, lh=LP)
y += 0.15
y = prose('Pour remplacer régulièrement A par E, une substitution explicite aurait dû être enregistrée.', xr, y, lh=LP)
y += 0.15
y = prose('Ces documents ne prouvent pas que deux kits ont été livrés ou utilisés.', xr, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xr)
for t in ['Commande : Q-47.',
          'Pièces incompatibles : A et E.',
          'Ligne : L1.',
          'Quantités totales : 1 et 2.',
          'Opération absente : substitution explicite de E à A.']:
    y = para([t], 'SS3', 12, LL, 0.0, xr, y)
print(f'PAGE 25 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 26 — ÉNIGME 24 (verso)
# =====================================================================
xv = 12.0
y = entete(xv, 'ÉNIGME 24', 'LE MODÈLE ORIGINAL', head=D4HEAD)

y = rubrique('RÉPONSE', y, xv)
y = para(['Le modèle à retenir est M-E.'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = para(['Ses caractéristiques sont :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['support S-9 ;', 'deux volets ;', 'visas distincts ;', 'équipement P-3.'], xv, y, lh=LL, gap=0.02)
y += 1.0

y = rubrique('RAISONNEMENT', y, xv)
y = prose('Le besoin impose de conserver l’état précédent et l’état rectifié. Il faut donc deux volets.', xv, y, lh=LP)
y += 0.15
y = prose('Il impose aussi de conserver la validation propre à chaque état. Il faut donc des visas distincts : un visa reporté ne suffit pas.', xv, y, lh=LP)
y += 0.15
y = para(['Le support doit accepter simultanément le grand format et l’encre K-8 :'], 'SS3', 12, LP, 0.0, xv, y)
y += 0.15
y = bullets(['S-7 accepte K-8, mais pas le grand format ;',
             'S-8 accepte le grand format, mais pas K-8 ;',
             'seul S-9 accepte les deux.'], xv, y, lh=LL, gap=0.02)
y += 0.3
y = prose('Enfin, l’équipement prévu est P-3.', xv, y, lh=LP)
y += 1.0

y = rubrique('TABLEAU D’EXCLUSION', y, xv)
y = tablew(xv, y, [24.0, 126.8], [('Modèle', 'Conclusion'),
                                   ('M-A', 'Exclu : S-8 n’accepte pas K-8.'),
                                   ('M-B', 'Exclu : un seul volet ne conserve pas les deux états.'),
                                   ('M-C', 'Exclu : un visa reporté ne conserve pas séparément leurs validations.'),
                                   ('M-D', 'Exclu : l’équipement indiqué est P-2 au lieu de P-3.'),
                                   ('M-E', 'Retenu : toutes les exigences sont respectées.'),
                                   ('M-F', 'Exclu : S-7 n’accepte pas le grand format.')])
y += 1.0

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xv)
y = prose('M-E est le modèle de référence applicable au besoin décrit.', xv, y, lh=LP)
y += 0.15
y = prose('Cela ne prouve pas qu’il a réellement été respecté lors de la production d’un exemplaire.', xv, y, lh=LP)
y += 0.15
y = prose('La mention imprimée d’un modèle ne garantit ni la conformité du document ni l’authenticité de son contenu.', xv, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xv)
y = para(['M-E : S-9, deux volets, visas distincts, P-3.'], 'SS3', 12, LL, 0.0, xv, y)
print(f'PAGE 26 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 27 — ÉNIGME 25 (recto)
# =====================================================================
xr = 15.0
y = entete(xr, 'ÉNIGME 25', 'LE NUMÉRO DE TROP', head=D4HEAD)

y = rubrique('RÉPONSE', y, xr)
y = para(['La pièce C porte une mention injustifiée.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = para(['Son numéro est EX-738.'], 'SS3', 12, LP, 0.0, xr, y)
y += 0.15
y = prose('Elle affiche « Admis à l’émission », alors que seule sa réservation est enregistrée.', xr, y, lh=LP)
y += 1.0

y = rubrique('RAISONNEMENT', y, xr)
y = prose('Il faut reconstruire les statuts après l’opération 07.', xr, y, lh=LP)
y += 0.4
y = tablew(xr, y, [15.0, 24.0, 111.8], [('Pièce', 'Numéro', 'Vérification'),
                                         ('A', 'EX-736', 'Admission explicite à l’opération 04.'),
                                         ('B', 'EX-731', 'Copie de consultation autorisée à l’opération 05.'),
                                         ('C', 'EX-738', 'Réservation seulement : aucune admission.'),
                                         ('D', 'EX-733', 'Annulé à l’opération 04 ; conservation autorisée comme archive.'),
                                         ('E', 'EX-734', 'Admis, puis suspendu ; suspension levée à l’opération 06.'),
                                         ('F', 'EX-731', 'Admission enregistrée à l’opération 02.')])
y += 1.0

y = rubrique('POURQUOI LES AUTRES SITUATIONS SONT RÉGULIÈRES', y, xr)
for t in ['B et F portent le même numéro, mais pas le même statut : B est une copie autorisée de l’exemplaire admis.',
          'D est annulée, mais porte bien la mention « Annulé — archive ». Sa conservation est permise.',
          'E a été suspendue, mais cette suspension a ensuite été levée.',
          'EX-736 est un remplacement explicitement admis. Son absence de la première liste d’admission n’est donc pas une anomalie.']:
    y = prose(t, xr, y, lh=LP)
    y += 0.15
y += 0.6

y = rubrique('CE QUE L’ON PEUT CONCLURE', y, xr)
y = prose('EX-738 revendique une admission que le registre complet ne lui accorde pas.', xr, y, lh=LP)
y += 0.15
y = prose('La réservation d’un numéro ne vaut pas autorisation d’émission.', xr, y, lh=LP)
y += 0.15
y = prose('Cela ne prouve pas que le feuillet a quitté l’atelier ni qu’il a été distribué.', xr, y, lh=LP)
y += 1.0

y = rubrique('À CONSERVER', y, xr)
for t in ['Pièce : C.',
          'Numéro : EX-738.',
          'Mention injustifiée : « Admis à l’émission ».',
          'Opération enregistrée : réservation.',
          'Autorisation absente : admission à l’émission.']:
    y = para([t], 'SS3', 12, LL, 0.0, xr, y)
print(f'PAGE 27 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

# =====================================================================
# PAGE 28 — ÉNIGME 26 (verso) — page dense : interlignes et espaces resserrés
# =====================================================================
xv = 12.0
LP6, LL6 = 12.7, 12.5
y = entete(xv, 'ÉNIGME 26', 'LA PREUVE MATÉRIELLE', head=D4HEAD)

y = rubrique('RÉPONSE', y, xv)
y = prose('EX-738 présente un état modifié accompagné d’une validation reprise de l’état antérieur, et non d’une validation indépendante.', xv, y, lh=LP6)
y += 0.06
y = prose('Il revendique pourtant la conformité à cet état antérieur, le respect du modèle M-E et une admission non enregistrée.', xv, y, lh=LP6)
y += 0.06
y = prose('Sa production dans le circuit décrit ne peut pas être antérieure à J−1, à 10 h 30.', xv, y, lh=LP6)
y += 0.06
y = prose('Agnès Borel et Victor Lenoir possèdent chacun les trois habilitations du circuit normal. Cela ne permet pas de désigner l’auteur.', xv, y, lh=LP6)
y += 0.5

y = rubrique('RAISONNEMENT', y, xv)
y = para(['1. Relier les pièces.'], 'SS3-SB', 12, LL6, 0.0, xv, y)
y += 0.02
y = prose('Le contrôle matériel établit que la zone E-17 appartient à la même feuille que EX-738.', xv, y, lh=LP6)
y += 0.06
y = prose('Les résultats de l’énigme 21 s’appliquent donc au feuillet : K-8, grand format, P-3, avec une première production possible à J−1 à 10 h 30.', xv, y, lh=LP6)
y += 0.06
y = prose('La date déclarée de J−2 à 17 h 20 reste incompatible avec ces conditions.', xv, y, lh=LP6)
y += 0.15
y = para(['2. Examiner la validation.'], 'SS3-SB', 12, LL6, 0.0, xv, y)
y += 0.02
y = prose('Le premier volet reprend la naissance au 14 mars 1987 ; le second porte le 14 mars 1997.', xv, y, lh=LP6)
y += 0.06
y = prose('La validation du premier état est reproduite sur le second. Elle ne constitue pas une validation indépendante de la donnée modifiée.', xv, y, lh=LP6)
y += 0.06
y = prose('M-E exige pourtant des validations distinctes. Le feuillet ne respecte donc pas cette condition, malgré sa référence imprimée.', xv, y, lh=LP6)
y += 0.06
y = prose('La mention « Double conforme à l’état antérieur » est également incompatible avec la donnée modifiée.', xv, y, lh=LP6)
y += 0.15
y = para(['3. Contrôler l’admission.'], 'SS3-SB', 12, LL6, 0.0, xv, y)
y += 0.02
y = prose('Le registre de l’énigme 25 réserve EX-738, mais ne l’admet jamais à l’émission.', xv, y, lh=LP6)
y += 0.06
y = prose('Le feuillet revendique ainsi une autorisation absente du registre.', xv, y, lh=LP6)
y += 0.15
y = para(['4. Situer l’empreinte.'], 'SS3-SB', 12, LL6, 0.0, xv, y)
y += 0.02
y = prose('L’empreinte D relie au même feuillet l’anomalie géométrique de l’énigme 20. Elle ne suffit pas à expliquer le mécanisme de l’inversion.', xv, y, lh=LP6)
y += 0.15
y = para(['5. Croiser les habilitations.'], 'SS3-SB', 12, LL6, 0.0, xv, y)
y += 0.02
y = prose('Seuls Agnès Borel et Victor Lenoir possèdent PROD, REPORT et ÉMISSION.', xv, y, lh=LP6)
y += 0.06
for t in ['Salomé Rivet ne possède pas REPORT.',
          'Camille ne possède pas ÉMISSION.',
          'Nora ne possède pas PROD.']:
    y = para([t], 'SS3', 12, LL6, 0.0, xv + 4.0, y)
y += 0.5

y = rubrique('PORTÉE DE LA PREUVE', y, xv)
y = prose('La chaîne établit une reproduction altérée présentée comme régulièrement validée et admise.', xv, y, lh=LP6)
y += 0.06
y = prose('Elle ne désigne pas l’auteur : une capacité d’intervention ne prouve pas son exercice. Une action collective ou hors du circuit normal n’est pas exclue.', xv, y, lh=LP6)
y += 0.06
y = prose('La contradiction de Q-47 ne prouve toujours pas une livraison supplémentaire.', xv, y, lh=LP6)
y += 0.5

y = rubrique('À CONSERVER', y, xv)
for t in ['EX-738 : état modifié, validation reportée, conformité et admission injustifiées.',
          'P-3 ; production possible à partir de J−1 — 10 h 30.',
          'Profils disposant des trois habilitations : Agnès Borel et Victor Lenoir.',
          'Responsabilité : non établie.']:
    y = para([t], 'SS3', 12, LL6, 0.0, xv, y)
print(f'PAGE 28 : fin du contenu à {y:.1f} mm (limite 239 mm)')
assert y <= 238.5
c.showPage()

c.save()

print('PDF écrit :', OUT)

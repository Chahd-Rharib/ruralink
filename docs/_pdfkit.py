"""Outils communs pour générer les documents PDF de RURALINK (reportlab).
Utilisé par docs/build_documentation.py et docs/build_guide_lancement.py."""
import os

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph,
                                Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

FONTS = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FONTS + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", FONTS + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I", FONTS + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", FONTS + "DejaVuSans-BoldOblique.ttf"))
pdfmetrics.registerFont(TTFont("DVM", FONTS + "DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

VERT = colors.HexColor("#1f6f4a")
VERT_CLAIR = colors.HexColor("#e6f2ec")
GRIS = colors.HexColor("#555555")
GRIS_CLAIR = colors.HexColor("#f3f4f6")
BORD = colors.HexColor("#c9d1cc")
ORANGE = colors.HexColor("#b45309")
ORANGE_CLAIR = colors.HexColor("#fdf3e3")
BLEU = colors.HexColor("#1e4e8c")
BLEU_CLAIR = colors.HexColor("#e8f0fb")

ST = {
    "body": ParagraphStyle("body", fontName="DV", fontSize=9.2, leading=13.6, alignment=TA_JUSTIFY, spaceAfter=5),
    "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=17, leading=21, textColor=VERT, spaceBefore=4, spaceAfter=9),
    "coverh": ParagraphStyle("coverh", fontName="DV-B", fontSize=17, leading=21, textColor=VERT, spaceAfter=9),
    "h2": ParagraphStyle("h2", fontName="DV-B", fontSize=12, leading=15, textColor=VERT, spaceBefore=10, spaceAfter=5),
    "h3": ParagraphStyle("h3", fontName="DV-B", fontSize=10, leading=13, textColor=colors.black, spaceBefore=7, spaceAfter=3),
    "bul": ParagraphStyle("bul", fontName="DV", fontSize=9.2, leading=13.2, leftIndent=14, bulletIndent=3, spaceAfter=2.5),
    "cell": ParagraphStyle("cell", fontName="DV", fontSize=8, leading=10.6),
    "cellb": ParagraphStyle("cellb", fontName="DV-B", fontSize=8, leading=10.6, textColor=colors.white),
    "mono": ParagraphStyle("mono", fontName="DVM", fontSize=7.6, leading=9.8),
    "code": ParagraphStyle("code", fontName="DVM", fontSize=7.8, leading=10.2, backColor=GRIS_CLAIR, borderColor=BORD,
                           borderWidth=0.5, borderPadding=5, leftIndent=4, rightIndent=4, spaceBefore=4, spaceAfter=8),
    "note": ParagraphStyle("note", fontName="DV", fontSize=8.8, leading=12.6),
    "cap": ParagraphStyle("cap", fontName="DV-I", fontSize=8, leading=10.5, textColor=GRIS, alignment=TA_CENTER, spaceAfter=8),
    "toc1": ParagraphStyle("toc1", fontName="DV-B", fontSize=9, leading=13.5, leftIndent=0, spaceBefore=2),
    "toc2": ParagraphStyle("toc2", fontName="DV", fontSize=8, leading=10.8, leftIndent=14),
}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(t, s="body"):
    return Paragraph(t, ST[s])


def H1(t):
    return Paragraph(t, ST["h1"])


def H2(t):
    return Paragraph(t, ST["h2"])


def H3(t):
    return Paragraph(t, ST["h3"])


def BUL(items):
    return [Paragraph(i, ST["bul"], bulletText="•") for i in items]


def CODE(t):
    return Preformatted(t.strip("\n"), ST["code"])


def SP(h=6):
    return Spacer(1, h)


def NOTE(t, kind="info"):
    fond, bord = {"info": (VERT_CLAIR, VERT), "warn": (ORANGE_CLAIR, ORANGE), "bleu": (BLEU_CLAIR, BLEU)}[kind]
    tb = Table([[Paragraph(t, ST["note"])]], colWidths=[16.6 * cm])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fond), ("LINEBEFORE", (0, 0), (0, -1), 3, bord),
                            ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                            ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([tb, SP(6)])


def TABLE(rows, widths, header=True, mono_cols=()):
    """rows : liste de listes de chaînes (le balisage <b>, <i> est accepté)."""
    data = []
    for ri, r in enumerate(rows):
        line = []
        for ci, c in enumerate(r):
            if header and ri == 0:
                line.append(Paragraph(str(c), ST["cellb"]))
            elif ci in mono_cols:
                line.append(Paragraph(str(c), ST["mono"]))
            else:
                line.append(Paragraph(str(c), ST["cell"]))
        data.append(line)
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, BORD), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), VERT)]
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), GRIS_CLAIR))
    t.setStyle(TableStyle(style))
    return [t, SP(8)]


# ---------------------------------------------------------------- schémas
def box(d, x, y, w, h, titre, lignes=(), fond=VERT_CLAIR, bord=VERT, tsize=8.4):
    d.add(Rect(x, y, w, h, fillColor=fond, strokeColor=bord, strokeWidth=1, rx=4, ry=4))
    d.add(String(x + w / 2, y + h - 11, titre, fontName="DV-B", fontSize=tsize, textAnchor="middle", fillColor=colors.black))
    for i, l in enumerate(lignes):
        d.add(String(x + w / 2, y + h - 22 - i * 9, l, fontName="DV", fontSize=6.8, textAnchor="middle", fillColor=GRIS))


def fleche(d, x1, y1, x2, y2, label="", col=GRIS, double=False, dx=0, dy=3):
    import math
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=1.1))

    def pointe(xa, ya, xb, yb):
        a = math.atan2(yb - ya, xb - xa)
        s = 5
        d.add(Polygon([xb, yb, xb - s * math.cos(a - 0.45), yb - s * math.sin(a - 0.45),
                       xb - s * math.cos(a + 0.45), yb - s * math.sin(a + 0.45)], fillColor=col, strokeColor=col))

    pointe(x1, y1, x2, y2)
    if double:
        pointe(x2, y2, x1, y1)
    if label:
        d.add(String((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, label, fontName="DV-I", fontSize=6.6, textAnchor="middle", fillColor=col))


# ---------------------------------------------------------------- document
class Doc(BaseDocTemplate):
    def __init__(self, fichier, titre, sous_titre):
        super().__init__(fichier, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm,
                         bottomMargin=2 * cm, title=titre, author="RURALINK")
        self.titre_court = titre
        self.sous_titre = sous_titre
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="n")
        self.addPageTemplates([PageTemplate(id="couv", frames=[fr], onPage=self._couv),
                               PageTemplate(id="std", frames=[fr], onPage=self._pied)])

    def _couv(self, c, d):
        c.saveState()
        c.setFillColor(VERT)
        c.rect(0, A4[1] - 9.5 * cm, A4[0], 9.5 * cm, stroke=0, fill=1)
        logo = os.path.join(os.path.dirname(__file__), "..", "assets", "logo.jpg")
        if os.path.exists(logo):
            try:
                c.drawImage(logo, 2.2 * cm, A4[1] - 6.6 * cm, 3.4 * cm, 3.4 * cm, preserveAspectRatio=True, mask="auto")
            except Exception:
                pass
        c.setFillColor(colors.white)
        c.setFont("DV-B", 30)
        c.drawString(6.3 * cm, A4[1] - 4.9 * cm, "RURALINK")
        c.setFont("DV", 13)
        c.drawString(6.3 * cm, A4[1] - 5.9 * cm, self.titre_court)
        c.setFont("DV", 9.5)
        c.drawString(6.3 * cm, A4[1] - 6.8 * cm, self.sous_titre)
        c.restoreState()

    def _pied(self, c, d):
        c.saveState()
        c.setStrokeColor(BORD)
        c.line(self.leftMargin, 1.6 * cm, A4[0] - self.rightMargin, 1.6 * cm)
        c.setFont("DV", 7.5)
        c.setFillColor(GRIS)
        c.drawString(self.leftMargin, 1.15 * cm, "RURALINK — " + self.titre_court)
        c.drawRightString(A4[0] - self.rightMargin, 1.15 * cm, f"Page {d.page - 1}")
        c.restoreState()

    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph):
            n = fl.style.name
            if n in ("h1", "h2"):
                t = fl.getPlainText()
                key = f"b{self.seq.nextf('toc')}"
                self.canv.bookmarkPage(key)
                self.notify("TOCEntry", (0 if n == "h1" else 1, t, self.page - 1, key))


def toc():
    t = TableOfContents()
    t.levelStyles = [ST["toc1"], ST["toc2"]]
    t.dotsMinLevel = 0
    return t


def construire(doc, histoire):
    from reportlab.platypus import NextPageTemplate
    doc.multiBuild(histoire)

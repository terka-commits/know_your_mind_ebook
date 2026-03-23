from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
import base64, io
from PIL import Image as PILImage
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether, CondPageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, NextPageTemplate
from reportlab.platypus import Flowable

# ─── WARM ORGANIC PALETTE ───────────────────────────────────
INK          = colors.HexColor("#2C2420")
PAPER        = colors.HexColor("#FDFAF5")
CREAM        = colors.HexColor("#F5EFE4")
SAND         = colors.HexColor("#EDE5D8")
SAGE         = colors.HexColor("#7A9E7E")
SAGE_LIGHT   = colors.HexColor("#D6E8D7")
SAGE_BG      = colors.HexColor("#EBF2EB")
FOG          = colors.HexColor("#B8AFA6")
RULE_COLOR   = colors.HexColor("#E0D9CF")
WHITE        = colors.white
COVER_BG     = colors.HexColor("#3A3028")

# Per-type soft palette
T_ROSE       = colors.HexColor("#C9847A"); T_ROSE_BG   = colors.HexColor("#F9EDEB")
T_SAGE       = colors.HexColor("#7A9E7E"); T_SAGE_BG2  = colors.HexColor("#EBF2EB")
T_CLAY       = colors.HexColor("#C4956A"); T_CLAY_BG   = colors.HexColor("#F8EFE6")
T_GOLD       = colors.HexColor("#B8963E"); T_GOLD_BG   = colors.HexColor("#F6EDD8")
T_LAV        = colors.HexColor("#8E7BAF"); T_LAV_BG    = colors.HexColor("#EEEAF5")
T_TEAL       = colors.HexColor("#5D8A8A"); T_TEAL_BG   = colors.HexColor("#E5EFEF")

W, H = A4
ML, MR, MT, MB = 22*mm, 22*mm, 24*mm, 22*mm
CW = W - ML - MR  # content width

# Load logo for watermark
_LOGO_PATH = '/home/claude/logo_transparent.png'

def draw_branding(canv, doc):
    """Draw ThinkYourType branding on every inner page"""
    # Skip cover (page 1) and back cover (last page)
    if doc.page <= 1:
        return
    canv.saveState()
    # Bottom right: small logo + shop name
    logo_size = 18*mm
    logo_x = W - MR - logo_size
    logo_y = MB - 14*mm
    try:
        canv.drawImage(_LOGO_PATH, logo_x, logo_y + 2*mm,
                       width=logo_size, height=logo_size,
                       preserveAspectRatio=True, mask='auto')
    except:
        pass
    canv.setFont("Helvetica", 7)
    canv.setFillColor(colors.HexColor("#C0B8AC"))
    canv.drawRightString(logo_x - 3*mm, logo_y + 5*mm, "ThinkYourType")

    # Subtle diagonal watermark text in center (very light)
    canv.setFillColor(colors.HexColor("#2C2420"))
    canv.setFillAlpha(0.03)
    canv.setFont("Helvetica", 36)
    canv.saveState()
    canv.translate(W/2, H/2)
    canv.rotate(35)
    canv.drawCentredString(0, 0, "ThinkYourType")
    canv.drawCentredString(0, 60, "ThinkYourType")
    canv.drawCentredString(0, -60, "ThinkYourType")
    canv.restoreState()
    canv.setFillAlpha(1.0)
    canv.restoreState()

# ─── PAGE BACKGROUNDS ───────────────────────────────────────
def cover_cb(canv, doc):
    canv.saveState()
    if doc.page == 1:
        canv.setFillColor(COVER_BG)
        canv.rect(0, 0, W, H, fill=1, stroke=0)
        canv.setFillColor(colors.HexColor("#4A3C34"))
        canv.circle(W, H, 110*mm, fill=1, stroke=0)
        canv.setFillColor(colors.HexColor("#3A3028"))
        canv.circle(W, H, 80*mm, fill=1, stroke=0)
        canv.setFillColor(SAGE)
        canv.rect(0, 0, 5*mm, H, fill=1, stroke=0)
    else:
        # page 2 = light inner style
        canv.setFillColor(PAPER)
        canv.rect(0, 0, W, H, fill=1, stroke=0)
        canv.setStrokeColor(RULE_COLOR)
        canv.setLineWidth(0.5)
        canv.line(ML, H - MT + 5*mm, W - MR, H - MT + 5*mm)
        canv.setFillColor(FOG)
        canv.setFont("Helvetica", 8)
        canv.drawCentredString(W/2, MB - 10*mm, str(doc.page))
    canv.restoreState()

def inner_cb(canv, doc):
    canv.saveState()
    canv.setFillColor(PAPER)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    # thin top rule
    canv.setStrokeColor(RULE_COLOR)
    canv.setLineWidth(0.5)
    canv.line(ML, H - MT + 5*mm, W - MR, H - MT + 5*mm)
    # page number
    canv.setFillColor(FOG)
    canv.setFont("Helvetica", 8)
    canv.drawCentredString(W/2, MB - 10*mm, str(doc.page))
    canv.restoreState()
    draw_branding(canv, doc)

def type_chapter_cb(canv, doc):
    """Soft tinted chapter opener — no dark blocks"""
    canv.saveState()
    canv.setFillColor(PAPER)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    # left colour strip using stored type colour
    col = getattr(doc, '_chapter_color', SAGE)
    bg  = getattr(doc, '_chapter_bg',    SAGE_BG)
    canv.setFillColor(bg)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(col)
    canv.rect(0, 0, 5*mm, H, fill=1, stroke=0)
    canv.setFillColor(FOG)
    canv.setFont("Helvetica", 8)
    canv.drawCentredString(W/2, MB - 10*mm, str(doc.page))
    canv.restoreState()
    draw_branding(canv, doc)

def back_cb(canv, doc):
    canv.saveState()
    canv.setFillColor(COVER_BG)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(SAGE)
    canv.rect(0, 0, 5*mm, H, fill=1, stroke=0)
    canv.restoreState()

# ─── STYLES ─────────────────────────────────────────────────
def S():
    s = {}

    def ps(name, **kw):
        defaults = dict(fontName='Helvetica', fontSize=10, textColor=INK,
                        leading=16, spaceAfter=3*mm, firstLineIndent=0)
        defaults.update(kw)
        s[name] = ParagraphStyle(name, **defaults)

    # Cover
    ps('cov_label',  fontName='Helvetica', fontSize=8,  textColor=SAGE,
       leading=11, spaceAfter=10*mm, letterSpacing=2.5)
    ps('cov_title',  fontName='Helvetica-Bold', fontSize=54, textColor=WHITE,
       leading=56, spaceAfter=0, letterSpacing=-0.5)
    ps('cov_title2', fontName='Helvetica-BoldOblique', fontSize=54, textColor=SAGE,
       leading=56, spaceAfter=6*mm, letterSpacing=-0.5)
    ps('cov_sub',    fontName='Helvetica', fontSize=12, textColor=colors.white,
       leading=19, spaceAfter=8*mm, alignment=TA_LEFT)
    ps('cov_item',   fontName='Helvetica', fontSize=9,  textColor=colors.white,
       leading=15, spaceAfter=1*mm)
    ps('cov_ed',     fontName='Helvetica', fontSize=8,  textColor=colors.white,
       leading=13, alignment=TA_RIGHT, spaceAfter=0)

    # Eyebrows
    ps('eyebrow',    fontName='Helvetica', fontSize=8, textColor=SAGE,
       leading=11, spaceAfter=3*mm, letterSpacing=2.2)
    ps('eyebrow_sm', fontName='Helvetica', fontSize=7.5, textColor=FOG,
       leading=10, spaceAfter=2*mm, letterSpacing=2)

    # Headings
    ps('h1',   fontName='Helvetica-Bold',   fontSize=30, textColor=INK,  leading=34, spaceAfter=4*mm, spaceBefore=2*mm)
    ps('h1_lt',fontName='Helvetica-Bold',   fontSize=30, textColor=INK,  leading=34, spaceAfter=4*mm)
    ps('h2',   fontName='Helvetica-Bold',   fontSize=17, textColor=INK,  leading=21, spaceAfter=3*mm, spaceBefore=5*mm)
    ps('h3',   fontName='Helvetica-Bold',   fontSize=13, textColor=INK,  leading=17, spaceAfter=2*mm, spaceBefore=3*mm)
    ps('h3_c', fontName='Helvetica-Bold',   fontSize=12, textColor=SAGE, leading=16, spaceAfter=2*mm, spaceBefore=3*mm)

    # Body
    ps('body',   alignment=TA_JUSTIFY, leading=17, spaceAfter=3*mm)
    ps('body_m', alignment=TA_JUSTIFY, leading=17, spaceAfter=3*mm,
       textColor=colors.HexColor("#6A6058"))
    ps('body_sm',fontSize=9, leading=14, spaceAfter=2*mm,
       textColor=colors.HexColor("#6A6058"), alignment=TA_JUSTIFY)

    # Quote
    ps('quote',  fontName='Helvetica-Oblique', fontSize=12, textColor=INK,
       leading=19, spaceAfter=2*mm, leftIndent=4*mm)
    ps('cite',   fontName='Helvetica', fontSize=8, textColor=FOG,
       leading=11, leftIndent=4*mm, spaceAfter=0)

    # List
    ps('li',   leading=15, spaceAfter=2*mm, leftIndent=6*mm, firstLineIndent=-6*mm)
    ps('li_sm',fontSize=9.5, leading=14, spaceAfter=1.5*mm,
       leftIndent=6*mm, firstLineIndent=-6*mm, textColor=colors.HexColor("#4A4038"))

    # Question
    ps('q_label', fontName='Helvetica', fontSize=7.5, textColor=FOG,
       leading=10, spaceAfter=2*mm, letterSpacing=2)
    ps('q_text',  fontName='Helvetica-Bold', fontSize=11, textColor=INK,
       leading=16, spaceAfter=3*mm)
    ps('q_opt',   fontSize=10, leading=14, spaceAfter=2*mm,
       leftIndent=5*mm, firstLineIndent=-5*mm)
    ps('ans',     fontName='Helvetica-Oblique', fontSize=8.5,
       textColor=FOG, leading=11, spaceAfter=5*mm)

    # Misc
    ps('note',    fontName='Helvetica-Oblique', fontSize=8.5,
       textColor=colors.HexColor("#9A9288"), leading=13, spaceAfter=2*mm)
    ps('back_tag',fontName='Helvetica-BoldOblique', fontSize=28, textColor=WHITE,
       leading=33, spaceAfter=4*mm)
    ps('back_b',  fontName='Helvetica', fontSize=11,
       textColor=colors.HexColor("#988880"), leading=18, spaceAfter=3*mm)
    ps('back_li', fontName='Helvetica', fontSize=10,
       textColor=colors.HexColor("#706860"), leading=16, spaceAfter=1*mm,
       leftIndent=5*mm, firstLineIndent=-5*mm)
    ps('price',   fontName='Helvetica-Bold', fontSize=38, textColor=WHITE,
       leading=40, spaceAfter=1*mm)
    ps('price_s', fontName='Helvetica', fontSize=9,
       textColor=colors.HexColor("#706860"), leading=13)

    return s

# ─── HELPERS ────────────────────────────────────────────────
def sp(n=3): return Spacer(1, n*mm)
def rule(col=RULE_COLOR, t=0.5): return HRFlowable(width="100%", thickness=t, color=col, spaceAfter=3*mm, spaceBefore=1*mm)

class SoftBox(Flowable):
    """Rounded-feel box with left accent line — soft wellness style"""
    def __init__(self, paras, accent, bg, width, pad=5*mm):
        Flowable.__init__(self)
        self.paras = paras
        self.accent = accent
        self.bg = bg
        self.bw = width
        self.pad = pad

    def wrap(self, aw, ah):
        iw = self.bw - 3 - self.pad * 2
        h = self.pad
        for p in self.paras:
            _, ph = p.wrap(iw, ah)
            h += ph + p.style.spaceAfter
        h += self.pad
        self.height = h
        self.width  = self.bw
        return self.bw, h

    def draw(self):
        c = self.canv
        h = self.height
        c.setFillColor(self.bg)
        c.roundRect(3, 0, self.bw - 3, h, 2, fill=1, stroke=0)
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 3, h, 1, fill=1, stroke=0)
        y = h - self.pad
        iw = self.bw - 3 - self.pad * 2
        for p in self.paras:
            _, ph = p.wrap(iw, h)
            y -= ph
            p.drawOn(c, 3 + self.pad, y)
            y -= p.style.spaceAfter

class DotRow(Flowable):
    """Visual type indicator dots"""
    def __init__(self, types_active, type_colors, width):
        Flowable.__init__(self)
        self.types  = types_active
        self.tcolors = type_colors
        self.width  = width
        self.height = 8*mm

    def draw(self):
        c = self.canv
        x = 0
        for label, col, active in self.types:
            c.setFillColor(col if active else RULE_COLOR)
            c.circle(x + 3, 3, 3, fill=1, stroke=0)
            c.setFillColor(INK if active else FOG)
            c.setFont("Helvetica", 7.5)
            c.drawString(x + 9, 1, label)
            x += 30*mm

# ─── BUILD ──────────────────────────────────────────────────
def build():
    out = "/home/claude/know_your_mind_v2.pdf"
    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
        title="Know Your Mind — A Self-Diagnostic Workbook",
        author="ThinkYourType",
        subject="Cognitive psychology, thinking styles, self-development",
        keywords="cognitive style, thinking types, self-discovery, analytical, associative, intuitive, AI era",
        creator="ThinkYourType",
        producer="ThinkYourType")
    doc._chapter_color = SAGE
    doc._chapter_bg    = SAGE_BG

    cover_frame  = Frame(0, 0, W, H, leftPadding=24*mm, rightPadding=22*mm,
                         topPadding=24*mm, bottomPadding=20*mm, id='cover')
    inner_frame  = Frame(ML, MB, CW, H-MT-MB,
                         leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='inner')
    tinted_frame = Frame(ML+6*mm, MB, CW-6*mm, H-MT-MB,
                         leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='tinted')

    doc.addPageTemplates([
        PageTemplate(id='cover',   frames=[cover_frame],  onPage=cover_cb),
        PageTemplate(id='inner',   frames=[inner_frame],  onPage=inner_cb),
        PageTemplate(id='chapter', frames=[tinted_frame], onPage=type_chapter_cb),
        PageTemplate(id='back',    frames=[cover_frame],  onPage=back_cb),
    ])

    P = S()
    story = []

    # ── COVER ────────────────────────────────────────────────
    story.append(Paragraph("MIND MAP WORKBOOK  ·  VOL. 01", P['cov_label']))
    story.append(sp(10))
    story.append(Paragraph("Know", P['cov_title']))
    story.append(Paragraph("Your", P['cov_title']))
    story.append(Paragraph("Mind.", P['cov_title2']))
    story.append(HRFlowable(width=40, thickness=1.5, color=SAGE, spaceAfter=5*mm))
    story.append(Paragraph(
        "A self-diagnostic workbook grounded in cognitive psychology."
        "Discover your thinking style and use it to thrive in work, "
        "creativity, and the age of AI.", P['cov_sub']))
    story.append(sp(4))
    for t in ["— Associative Thinking", "— Conceptual Thinking",
              "— Analytical Thinking",  "— Intuitive Thinking",
              "— Divergent Thinking",   "— Systems Thinking"]:
        story.append(Paragraph(t, P['cov_item']))
    story.append(sp(6))
    story.append(Paragraph("Digital Workbook  ·  PDF  ·  English Edition", P['cov_ed']))
    story.append(sp(2))
    story.append(Paragraph(
        "© 2026 Mind Map Workbooks. All rights reserved.",
        ParagraphStyle('copyright', fontName='Helvetica', fontSize=7,
                       textColor=colors.HexColor("#504840"), leading=11,
                       spaceAfter=0, alignment=TA_LEFT)))
    story.append(PageBreak())

    # ── INNER PAGES ──────────────────────────────────────────
    story.append(NextPageTemplate('inner'))

    # TABLE OF CONTENTS — page 2
    story.append(sp(4))
    story.append(Paragraph("CONTENTS", P['eyebrow']))
    story.append(rule(SAGE, 1))
    story.append(sp(3))

    toc_entries = [
        ("Introduction",   "Why your thinking style matters now",              "03"),
        ("Part One",       "What is a cognitive style?",                       "04"),
        ("Part Two",       "Self-Diagnostic Test (18 questions)",            "05"),
        ("",               "Section A: How you process information",           "05"),
        ("",               "Section B: How you solve problems",                "07"),
        ("",               "Section C: How you work with people",              "09"),
        ("",               "Final scoring guide",                              "11"),
        ("Part Three",     "The Six Thinking Styles",                          "12"),
        ("",               "Type 01: Analytical / Convergent Thinking",       "13"),
        ("",               "Type 02: Conceptual / Abstract Thinking",         "15"),
        ("",               "Type 03: Associative Thinking",                   "17"),
        ("",               "Type 04: Intuitive Thinking",                     "19"),
        ("",               "Type 05: Divergent / Creative Thinking",          "21"),
        ("",               "Type 06: Systems Thinking",                       "23"),
        ("Part Four",      "How to use your profile",                          "25"),
        ("",               "AI resilience by thinking style",                  "25"),
        ("",               "Developing weaker styles: exercises",             "26"),
        ("",               "Cognitive diversity in teams",                     "26"),
        ("Action Plan",    "30-Day overview. All types",                      "27"),
        ("",               "Personalised 30-day tracks by thinking style",     "28"),
    ]

    for section, title, page in toc_entries:
        is_sec = section != ""
        row_data = [[
            Paragraph(section if section else "", ParagraphStyle('toc_sec',
                fontName='Helvetica-Bold' if is_sec else 'Helvetica',
                fontSize=8 if is_sec else 8, textColor=SAGE if is_sec else FOG,
                leading=11, spaceAfter=0, letterSpacing=1.5 if is_sec else 0)),
            Paragraph(title, ParagraphStyle('toc_title',
                fontName='Helvetica-Bold' if is_sec else 'Helvetica',
                fontSize=10 if is_sec else 9.5,
                textColor=INK if is_sec else colors.HexColor("#5A5048"),
                leading=14, spaceAfter=0)),
            Paragraph(page, ParagraphStyle('toc_pg',
                fontName='Helvetica', fontSize=9, textColor=FOG,
                leading=14, spaceAfter=0, alignment=TA_RIGHT)),
        ]]
        rt = Table(row_data, colWidths=[30*mm, CW-48*mm, 12*mm], spaceBefore=0, spaceAfter=0)
        rt.setStyle(TableStyle([
            ('PADDING',    (0,0), (-1,-1), 3),
            ('TOPPADDING', (0,0), (-1,-1), 5 if is_sec else 3),
            ('LINEABOVE',  (0,0), (-1,0),  0.3, RULE_COLOR if is_sec else WHITE),
            ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(rt)

    story.append(sp(6))
    story.append(SoftBox([
        Paragraph("HOW TO USE THIS WORKBOOK", P['eyebrow_sm']),
        Paragraph(
            "Start with the Self-Diagnostic Test in Part Two. Once you have your result, "
            "go directly to your type in Part Three. Then follow your personalised 30-day "
            "track at the end. You can read other types any time; you will recognise pieces "
            "of yourself in several.", P['body']),
    ], SAGE, SAGE_BG, CW))
    story.append(PageBreak())

    # INTRO
    story.append(Paragraph("INTRODUCTION", P['eyebrow']))
    story.append(Paragraph("Why your thinking style matters now", P['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Most people go through school, start a job, and then wonder why certain things "
        "feel hard, despite being smart and trying. Why does detailed data work feel "
        "draining? Why is it difficult to explain things step by step when you understand "
        "everything at once?", P['body']))
    story.append(Paragraph(
        "The answer isn't intelligence. It's <b>how we think</b>, and whether we know it "
        "about ourselves.", P['body']))
    story.append(sp(2))
    story.append(SoftBox([
        Paragraph("A NOTE FROM COGNITIVE PSYCHOLOGY", P['eyebrow_sm']),
        Paragraph(
            '"You cannot change how you think overnight. But once you understand it, '
            'you can begin to use it deliberately."', P['quote']),
        Paragraph("— Based on Eysenck & Keane, Cognitive Psychology (2008)", P['cite']),
    ], SAGE, SAGE_BG, CW))
    story.append(sp(4))
    story.append(Paragraph("What's inside this workbook", P['h3_c']))
    for item in [
        "→  18-question self-diagnostic. Discover your dominant style",
        "→  6 thinking styles grounded in psychological research",
        "→  Strengths, blind spots, and how to work with each type",
        "→  Your edge in the AI era: what stays irreplaceably human",
        "→  A personalised 30-day action plan",
    ]:
        story.append(Paragraph(item, P['li']))
    story.append(PageBreak())

    # PART 1
    story.append(Paragraph("PART ONE", P['eyebrow']))
    story.append(Paragraph("What is a cognitive style?", P['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Cognitive psychology studies how people acquire, store, process and use information. "
        "Thinking is not one single process; it is a collection of different mechanisms that "
        "each person combines differently (Eysenck & Keane, 2008).", P['body']))

    rows = [
        ["Process", "What it means", "Natural for"],
        ["Problem solving",      "Finding a path from initial to goal state",     "Analysts, engineers"],
        ["Creativity & discovery","Combining new ideas (Wallas, 1926)",            "Designers, founders"],
        ["Deductive reasoning",  "Drawing conclusions from premises",             "Scientists, lawyers"],
        ["Intuitive judgement",  "Fast pattern-matching (Kahneman System 1)",    "Leaders, creatives"],
    ]
    t = Table(rows, colWidths=[42*mm, 82*mm, 42*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), SAND),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 9),
        ('FONTNAME',      (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',     (0,0), (-1,-1), INK),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [PAPER, CREAM]),
        ('LINEBELOW',     (0,0), (-1,0), 0.5, RULE_COLOR),
        ('LINEBELOW',     (0,1), (-1,-2), 0.3, RULE_COLOR),
        ('PADDING',       (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('LEADING',       (0,0), (-1,-1), 13),
        ('BOX',           (0,0), (-1,-1), 0.5, RULE_COLOR),
    ]))
    story.append(t)
    story.append(sp(4))
    story.append(SoftBox([
        Paragraph("IMPORTANT DISTINCTION", P['eyebrow_sm']),
        Paragraph(
            "Your cognitive style is <b>not a measure of intelligence</b>. Two equally "
            "intelligent people can have completely different cognitive styles, and will "
            "excel in different areas and need different approaches to learning and work.",
            P['body']),
    ], SAGE, SAGE_BG, CW))
    story.append(sp(3))
    story.append(Paragraph(
        "In the AI era, machines are taking over tasks that were once in the domain of "
        "analytical and algorithmic thinking. What remains valuable in humans are precisely "
        "the styles that are hardest for AI: associative linking, conceptual modelling, "
        "intuitive decision-making, and systems thinking. <b>Knowing your style means knowing "
        "your competitive advantage.</b>", P['body']))
    story.append(PageBreak())

    # PART 2 — DIAGNOSTIC
    story.append(Paragraph("PART TWO", P['eyebrow']))
    story.append(Paragraph("Self-Diagnostic Test", P['h1']))
    story.append(rule())
    story.append(SoftBox([
        Paragraph("HOW TO USE THIS TEST", P['eyebrow_sm']),
        Paragraph(
            "For each question, circle the TWO answers that feel most true for you — not what you "
            "think you should answer. Each option is labelled with a 2-letter abbreviation of a "
            "thinking style. At the end, count how many times you circled each style. "
            "Your highest score is your dominant type. Your second-highest is your secondary style.",
            P['body']),
    ], SAGE, SAGE_BG, CW))
    story.append(sp(3))

    # Legend box
    legend_rows = [
        ["AN", "Analytical", "KO", "Conceptual"],
        ["AS", "Associative", "IN", "Intuitive"],
        ["DI", "Divergent", "SY", "Systems"],
    ]
    leg_t = Table(legend_rows, colWidths=[14*mm, 60*mm, 14*mm, 60*mm])
    leg_t.setStyle(TableStyle([
        ('FONTNAME',  (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE',  (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (-1,-1), INK),
        ('FONTNAME',  (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME',  (2,0), (2,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (0,-1), T_ROSE),
        ('TEXTCOLOR', (2,0), (2,-1), T_SAGE),
        ('BACKGROUND',(0,0), (-1,-1), CREAM),
        ('ROWBACKGROUNDS',(0,0),(-1,-1),[CREAM, SAND]),
        ('PADDING',   (0,0), (-1,-1), 7),
        ('BOX',       (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.3, RULE_COLOR),
    ]))
    story.append(leg_t)
    story.append(sp(4))

    def q_block(num, total, text, opts, ST):
        story.append(Paragraph(f"QUESTION {num} OF {total}", ST['q_label']))
        story.append(Paragraph(text, ST['q_text']))
        for o in opts:
            story.append(Paragraph(o, ST['q_opt']))
        story.append(Paragraph("My top 2: _______  and  _______", ST['ans']))
        story.append(rule(RULE_COLOR, 0.3))

    # Section A
    story.append(Paragraph("SECTION A: How you process information", P['eyebrow']))
    story.append(rule(SAGE, 0.8))
    qa = [
        ("01","18","When you face a new problem, what do you do first?",
         ["AN)  Break it down into parts and work step by step",
          "KO)  Look at the big picture and search for patterns",
          "IN)   Feel what the right solution is, then find reasons",
          "AS)  Look for an analogy: what does this remind me of?"]),
        ("02","18","How do you learn new things best?",
         ["AN)  Reading structured material, step by step",
          "KO)  Grasping the overall concept first, then details",
          "DI)   Practice and experimentation, learning by doing",
          "AS)  Explaining to someone else, or finding examples"]),
        ("03","18","When explaining something complex, what do you do naturally?",
         ["AN)  Proceed logically: point 1, point 2, point 3",
          "AS)  Say 'it's like...' and use comparisons",
          "DI)   Draw or gesture; I visualise",
          "KO)  Start with a metaphor or a story"]),
        ("04","18","How do you typically work with information?",
         ["AN)  Systematically, through everything, then a conclusion",
          "SY)   I look for structure, patterns and interdependencies",
          "IN)   I often sense the conclusion, then look for evidence",
          "AS)  I jump to what feels most relevant and connect it"]),
        ("05","18","When do your best ideas tend to arrive?",
         ["AN)  During structured work, going through a problem",
          "DI)   Suddenly, in the shower, before sleep, on a walk",
          "IN)   When I talk through the problem with someone",
          "AS)  While reading or watching something unrelated"]),
        ("06","18","What causes you more difficulty?",
         ["DI)   Open-ended creativity with no structure",
          "AN)  Precisely following procedures step by step",
          "IN)   Working with data and numbers in detail",
          "SY)   Making quick decisions without seeing the full picture"]),
    ]
    for num, total, text, opts in qa:
        q_block(num, total, text, opts, P)

    # Section A score box
    score_a_rows = [
        ["Style", "AN\nAnalytical", "KO\nConceptual", "AS\nAssociative", "IN\nIntuitive", "DI\nDivergent", "SY\nSystems"],
        ["Section A", "___", "___", "___", "___", "___", "___"],
    ]
    sa_t = Table(score_a_rows, colWidths=[24*mm]+[((CW-24*mm)/6)]*6)
    sa_t.setStyle(TableStyle([
        ('BACKGROUND',  (0,0), (-1,0), SAND),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 8.5),
        ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',   (0,0), (-1,-1), INK),
        ('BACKGROUND',  (0,1), (-1,-1), PAPER),
        ('BOX',         (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',   (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('ALIGN',       (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 14*mm),
    ]))
    story.append(sa_t)
    story.append(PageBreak())

    # Section B
    story.append(Paragraph("SECTION B: How you solve problems", P['eyebrow']))
    story.append(rule(SAGE, 0.8))
    qb = [
        ("07","18","You face a complex decision. How do you proceed?",
         ["AN)  List pros and cons and compare systematically",
          "SY)   Think about long-term impact and system-wide consequences",
          "IN)   Feel which choice is right, then rationalise it",
          "AS)  Look for whether someone has solved this before"]),
        ("08","18","You receive a vague brief with no clear instructions. How do you react?",
         ["AN)  It frustrates me. I need clarity on what's expected",
          "KO)  I like it; I see space for building my own framework",
          "DI)   I start spontaneously and see where it goes",
          "AS)  I reframe the brief and come with my own interpretation"]),
        ("09","18","You hit a dead end while solving a problem. What do you do?",
         ["AN)  Go back to the start and review my process",
          "IN)   Step away and take a break. The solution will come",
          "DI)   Try a completely different, even radical approach",
          "KO)  Zoom out and look at the problem from a higher level"]),
        ("10","18","How do you work with uncertainty?",
         ["AN)  I gather more data before I decide",
          "SY)   I map dependencies and consider second-order effects",
          "IN)   I rely on gut feeling. I just know",
          "DI)   I experiment and iterate until something works"]),
        ("11","18","How do you respond to new rules or systems?",
         ["AN)  I want to understand the logic behind them first",
          "SY)   I see how they interact with everything else",
          "DI)   I test them in practice. Does it work or not?",
          "AS)  I look for parallels with things I already know"]),
        ("12","18","Which type of work do you naturally enjoy most?",
         ["AN)  Analysis, structuring, optimisation, logical procedures",
          "KO)  Strategy, vision, conceptualisation, big picture",
          "DI)   Creation, experiment, innovation, brainstorming",
          "SY)   Mapping complexity, feedback loops, long-term planning"]),
    ]
    for num, total, text, opts in qb:
        q_block(num, total, text, opts, P)

    score_b_rows = [
        ["Style", "AN\nAnalytical", "KO\nConceptual", "AS\nAssociative", "IN\nIntuitive", "DI\nDivergent", "SY\nSystems"],
        ["Section B", "___", "___", "___", "___", "___", "___"],
    ]
    sb_t = Table(score_b_rows, colWidths=[24*mm]+[((CW-24*mm)/6)]*6)
    sb_t.setStyle(TableStyle([
        ('BACKGROUND',  (0,0), (-1,0), SAND),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 8.5),
        ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',   (0,0), (-1,-1), INK),
        ('BACKGROUND',  (0,1), (-1,-1), PAPER),
        ('BOX',         (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',   (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('ALIGN',       (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 14*mm),
    ]))
    story.append(sb_t)
    story.append(PageBreak())

    # Section C
    story.append(Paragraph("SECTION C: How you work with people", P['eyebrow']))
    story.append(rule(SAGE, 0.8))
    qc = [
        ("13","18","How do you prefer to receive new information?",
         ["AN)  Structured: a lecture, article, or outline",
          "KO)  Conceptually: the overall framework first",
          "DI)   Visually: graphs, diagrams, maps, videos",
          "AS)  Through stories, examples, metaphors, analogies"]),
        ("14","18","In a team project, you naturally take the role of:",
         ["AN)  The one who plans in detail and monitors progress",
          "KO)  The one who proposes the vision and strategy",
          "DI)   The one who brings unconventional ideas",
          "SY)   The one who maps the big picture and consequences"]),
        ("15","18","What most irritates you about colleagues?",
         ["AN)  Chaos, not following procedures, being unsystematic",
          "SY)   Short-sightedness, ignoring second-order consequences",
          "DI)   Rigidity and resistance to new approaches",
          "AS)  Inability to see connections between things"]),
        ("16","18","How do you learn new skills most effectively?",
         ["KO)  Theory first: understand the concept, then apply it",
          "DI)   Practice first: try it, then understand why it works",
          "IN)   Observation: I learn by watching and feeling it out",
          "AS)  Deconstruction: I take it apart and rebuild it"]),
        ("17","18","How do you respond to criticism of your work?",
         ["AN)  I want specific, factual comments with arguments",
          "SY)   I want to understand the broader systemic impact",
          "DI)   I take it as input for iteration, and keep going",
          "IN)   I sense whether the feedback feels right or off"]),
        ("18","18","Which description fits you best?",
         ["AN)  Systematic, precise, logical, evidence-driven",
          "KO)  Strategic, visionary, conceptual, abstract",
          "DI)   Creative, experimental, spontaneous, generative",
          "SY)   Holistic, long-term, complexity-aware, interconnected"]),
    ]
    for num, total, text, opts in qc:
        q_block(num, total, text, opts, P)

    score_c_rows = [
        ["Style", "AN\nAnalytical", "KO\nConceptual", "AS\nAssociative", "IN\nIntuitive", "DI\nDivergent", "SY\nSystems"],
        ["Section C", "___", "___", "___", "___", "___", "___"],
    ]
    sc_t = Table(score_c_rows, colWidths=[24*mm]+[((CW-24*mm)/6)]*6)
    sc_t.setStyle(TableStyle([
        ('BACKGROUND',  (0,0), (-1,0), SAND),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 8.5),
        ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',   (0,0), (-1,-1), INK),
        ('BACKGROUND',  (0,1), (-1,-1), PAPER),
        ('BOX',         (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',   (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('ALIGN',       (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 14*mm),
    ]))
    story.append(sc_t)
    story.append(sp(5))

    # Final scoring
    story.append(Paragraph("FINAL SCORING", P['eyebrow']))
    story.append(Paragraph("Add your tallies from all 3 sections for each style:", P['h3']))
    story.append(sp(2))
    final_rows = [
        ["Style", "Section A", "Section B", "Section C", "TOTAL", "Your result"],
        ["AN  Analytical",   "___", "___", "___", "___ / 12", ""],
        ["KO  Conceptual",   "___", "___", "___", "___ / 12", ""],
        ["AS  Associative",  "___", "___", "___", "___ / 12", ""],
        ["IN  Intuitive",    "___", "___", "___", "___ / 6", ""],
        ["DI  Divergent",    "___", "___", "___", "___ / 6", ""],
        ["SY  Systems",      "___", "___", "___", "___ / 6", ""],
    ]
    ft = Table(final_rows, colWidths=[44*mm, 24*mm, 24*mm, 24*mm, 26*mm, CW-142*mm])
    ft.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), INK),
        ('TEXTCOLOR',     (0,0), (-1,0), PAPER),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 9),
        ('FONTNAME',      (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',     (0,1), (-1,-1), INK),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [PAPER, CREAM]),
        ('BOX',           (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',     (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('ALIGN',         (1,0), (-2,-1), 'CENTER'),
        ('PADDING',       (0,0), (-1,-1), 7),
        ('ROWHEIGHT',     (1,1), (-1,-1), 13*mm),
        ('FONTNAME',      (4,1), (4,-1), 'Helvetica-Bold'),
    ]))
    story.append(ft)
    story.append(sp(3))
    story.append(Paragraph(
        "Your dominant style has the highest total. Your secondary style is the next highest. "
        "Both matter. Go to Part Three and read both profiles in full.",
        P['note']))
    story.append(PageBreak())

    # PART 3 — TYPES
    story.append(Paragraph("PART THREE", P['eyebrow']))
    story.append(Paragraph("The Six Thinking Styles", P['h1']))
    story.append(rule())

    # Explanatory paragraph
    story.append(Paragraph(
        "Cognitive psychology identifies several distinct ways people process information, "
        "solve problems and generate ideas. These are not personality types or fixed labels. "
        "They describe how your mind naturally approaches the world: where it finds energy, "
        "where it struggles, and what it needs to do its best work.",
        P['body']))
    story.append(Paragraph(
        "Each profile below is grounded in research. Read your dominant type in full, "
        "then skim the others. You will recognise pieces of yourself in several.",
        P['body_m']))
    story.append(sp(3))

    # Quote
    story.append(SoftBox([
        Paragraph("A NOTE ON LABELS", P['eyebrow_sm']),
        Paragraph(
            '"Knowing yourself is the beginning of all wisdom." The same applies here: '
            'understanding how you think is not about limiting yourself. '
            'It is about working with your nature rather than against it.',
            P['quote']),
        Paragraph("— Adapted from Aristotle", P['cite']),
    ], SAGE, SAGE_BG, CW))
    story.append(sp(4))

    # Overview tile grid
    def make_tile(ltr, name, desc, accent):
        return Paragraph(
            f"<font color='#{accent[1:]}'><b>{ltr}</b></font><br/><br/>"
            f"<font size='12'><b>{name}</b></font><br/><br/>"
            f"<font size='8' color='#6A6058'>{desc}</font>",
            ParagraphStyle('tile', fontName='Helvetica', fontSize=10,
                           textColor=INK, leading=15, spaceAfter=0))

    tw = (CW - 4*mm) / 3

    # Row 1
    row1 = Table([[
        make_tile("AN", "Analytical",  "Systematic · Precise · Evidence-based",  "#C9847A"),
        make_tile("KO", "Conceptual",  "Strategic · Abstract · Framework-driven", "#7A9E7E"),
        make_tile("AS", "Associative", "Creative · Cross-domain · Idea-rich",     "#C4956A"),
    ]], colWidths=[tw, tw, tw], rowHeights=26*mm)
    row1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), T_ROSE_BG),
        ('BACKGROUND', (1,0), (1,0), T_SAGE_BG2),
        ('BACKGROUND', (2,0), (2,0), T_CLAY_BG),
        ('BOX',        (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',  (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('PADDING',    (0,0), (-1,-1), 9),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(row1)
    story.append(sp(1))

    # Row 2
    row2 = Table([[
        make_tile("IN", "Intuitive", "Fast · Pattern-sensing · Empathic",   "#B8963E"),
        make_tile("DI", "Divergent", "Inventive · Flexible · Generative",   "#8E7BAF"),
        make_tile("SY", "Systems",   "Holistic · Complex · Long-term",      "#5D8A8A"),
    ]], colWidths=[tw, tw, tw], rowHeights=26*mm)
    row2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), T_GOLD_BG),
        ('BACKGROUND', (1,0), (1,0), T_LAV_BG),
        ('BACKGROUND', (2,0), (2,0), T_TEAL_BG),
        ('BOX',        (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('INNERGRID',  (0,0), (-1,-1), 0.3, RULE_COLOR),
        ('PADDING',    (0,0), (-1,-1), 9),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(row2)
    story.append(sp(3))

    story.append(Paragraph(
        "The test in Part Two shows your dominant style (highest score) and your secondary "
        "style (second-highest). Most people are a strong mix of two — read both profiles "
        "in Part Three.",
        P['body_m']))
    story.append(sp(4))

    # Reflection question
    story.append(SoftBox([
        Paragraph("BEFORE YOU CONTINUE", P['eyebrow_sm']),
        Paragraph(
            "Take a moment before reading on. Which of the six types above felt familiar "
            "when you read it? Which one surprised you? Note your instinctive reaction here:",
            P['body']),
        Paragraph(
            "My first impression: ___________________________________________________",
            P['note']),
        Paragraph(
            "What surprised me: _____________________________________________________",
            P['note']),
    ], T_GOLD, T_GOLD_BG, CW))
    story.append(sp(1))

    types_data = [
        {
            "num": "01", "name": "Analytical / Convergent Thinking",
            "letter": "A", "col": T_ROSE, "bg": T_ROSE_BG,
            "quote": ("It is a capital mistake to theorise before one has data.", "Arthur Conan Doyle — Sherlock Holmes"),            ParagraphStyle('bc_col2', fontName='Helvetica', fontSize=8.5,
                           textColor=colors.HexColor("#A09080"), leading=14, spaceAfter=0)),
            "context": ("In practice, analytical thinkers are the people who notice the error in the spreadsheet, ask the question nobody else thought to ask, and deliver work others can actually rely on. They thrive in environments where precision matters. If this is your dominant style, your value is not just in what you produce, but in the quality standards you hold. The world needs people who will not let a flawed assumption slide."),
    ]]
    bc_t = Table(rows, colWidths=[CW/2, CW/2])
    bc_t.setStyle(TableStyle([
        ('VALIGN',  (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(bc_t)
    story.append(sp(4))
    story.append(Paragraph("© 2026 Mind Map Workbooks. All rights reserved.",
        ParagraphStyle('bc_copy', fontName='Helvetica', fontSize=7.5,
                       textColor=colors.HexColor("#A09080"), leading=11, spaceAfter=2*mm)))
    story.append(Paragraph(
        "Licensed for personal use only. Reproduction, resale or distribution "
        "without written permission is prohibited.",
        ParagraphStyle('bc_lic', fontName='Helvetica', fontSize=7.5,
                       textColor=colors.HexColor("#A09080"), leading=11, spaceAfter=2*mm)))
    story.append(Paragraph(
        "This workbook is intended for self-development purposes only and does not "
        "constitute professional psychological advice. If you have concerns about "
        "your mental health, please consult a qualified professional.",
        ParagraphStyle('bc_disc', fontName='Helvetica-Oblique', fontSize=7.5,
                       textColor=colors.HexColor("#A09080"), leading=11, spaceAfter=0)))

    doc.build(story)
    print(f"Done: {out}")

build()

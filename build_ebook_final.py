from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from pathlib import Path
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

SCRIPT_DIR = Path(__file__).resolve().parent

# Load logo for watermark when available
for _candidate in (
    SCRIPT_DIR / "logo_transparent.png",
    SCRIPT_DIR / "assets" / "logo_transparent.png",
    Path("/home/claude/logo_transparent.png"),
):
    if _candidate.exists():
        _LOGO_PATH = str(_candidate)
        break
else:
    _LOGO_PATH = None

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
    if _LOGO_PATH:
        try:
            canv.drawImage(_LOGO_PATH, logo_x, logo_y + 2*mm,
                           width=logo_size, height=logo_size,
                           preserveAspectRatio=True, mask='auto')
        except Exception:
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
       leading=10, spaceAfter=1.5*mm, letterSpacing=2)
    ps('q_text',  fontName='Helvetica-Bold', fontSize=11, textColor=INK,
       leading=16, spaceAfter=2*mm)
    ps('q_opt',   fontSize=10, leading=14, spaceAfter=1.5*mm,
       leftIndent=5*mm, firstLineIndent=-5*mm)
    ps('ans',     fontName='Helvetica-Oblique', fontSize=8.5,
       textColor=FOG, leading=11, spaceAfter=2*mm)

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

def keep_block(*flowables, min_space=32*mm):
    return [CondPageBreak(min_space), KeepTogether(list(flowables))]

def push_block(story, *flowables, min_space=32*mm):
    story.extend(keep_block(*flowables, min_space=min_space))

def keep_table(table, min_space=38*mm):
    table.repeatRows = 1
    return keep_block(table, min_space=min_space)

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
    out = SCRIPT_DIR / "know_your_mind_final.pdf"
    doc = BaseDocTemplate(str(out), pagesize=A4,
        leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
        title="Know Your Mind — A Self-Diagnostic Workbook",
        author="Tereza Trentin",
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
    story.append(Paragraph("By Tereza Trentin", P['cov_item']))
    story.append(sp(4))
    for t in ["— Associative Thinking", "— Conceptual Thinking",
              "— Analytical Thinking",  "— Intuitive Thinking",
              "— Divergent Thinking",   "— Systems Thinking"]:
        story.append(Paragraph(t, P['cov_item']))
    story.append(sp(6))
    story.append(Paragraph("Digital Workbook  ·  PDF  ·  English Edition", P['cov_ed']))
    story.append(sp(2))
    story.append(Paragraph(
        "© 2026 ThinkYourType. All rights reserved.",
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
        ("Introduction",   "Why your thinking style matters now",              "03", "intro"),
        ("Part One",       "What is a cognitive style?",                       "04", "part_one"),
        ("Part Two",       "Self-Diagnostic Test (18 questions)",              "05", "part_two"),
        ("",               "Section A: How you process information",           "06", "section_a"),
        ("",               "Section B: How you solve problems",                "08", "section_b"),
        ("",               "Section C: How you work with people",              "10", "section_c"),
        ("",               "Final scoring guide",                              "12", "final_scoring"),
        ("Part Three",     "The Six Thinking Styles",                          "13", "part_three"),
        ("",               "Type 01: Analytical / Convergent Thinking",        "14", "type_01"),
        ("",               "Type 02: Conceptual / Abstract Thinking",          "16", "type_02"),
        ("",               "Type 03: Associative Thinking",                    "18", "type_03"),
        ("",               "Type 04: Intuitive Thinking",                      "20", "type_04"),
        ("",               "Type 05: Divergent / Creative Thinking",           "22", "type_05"),
        ("",               "Type 06: Systems Thinking",                        "24", "type_06"),
        ("Part Four",      "How to use your profile",                          "26", "part_four"),
        ("",               "AI resilience by thinking style",                  "26", "profile_glance"),
        ("",               "Developing weaker styles: exercises",              "26", "flexibility"),
        ("",               "Cognitive diversity in teams",                     "27", "team_diversity"),
        ("Action Plan",    "30-Day overview. All types",                       "28", "action_plan"),
        ("",               "Personalised 30-day tracks by thinking style",     "29", "personalised_tracks"),
    ]

    for section, title, page, anchor in toc_entries:
        is_sec = section != ""
        linked_section = f"<link href='#{anchor}' color='{SAGE if is_sec else FOG}'>{section}</link>" if section else ""
        linked_title = f"<link href='#{anchor}' color='#{'2C2420' if is_sec else '5A5048'}'>{title}</link>"
        linked_page = f"<link href='#{anchor}' color='#B8AFA6'>{page}</link>"
        row_data = [[
            Paragraph(linked_section, ParagraphStyle('toc_sec',
                fontName='Helvetica-Bold' if is_sec else 'Helvetica',
                fontSize=8 if is_sec else 8, textColor=SAGE if is_sec else FOG,
                leading=11, spaceAfter=0, letterSpacing=1.5 if is_sec else 0)),
            Paragraph(linked_title, ParagraphStyle('toc_title',
                fontName='Helvetica-Bold' if is_sec else 'Helvetica',
                fontSize=10 if is_sec else 9.5,
                textColor=INK if is_sec else colors.HexColor("#5A5048"),
                leading=14, spaceAfter=0)),
            Paragraph(linked_page, ParagraphStyle('toc_pg',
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
    story.append(Paragraph("<a name='intro'/>INTRODUCTION", P['eyebrow']))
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
    story.append(Paragraph("<a name='part_one'/>PART ONE", P['eyebrow']))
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
    story.append(Paragraph("<a name='part_two'/>PART TWO", P['eyebrow']))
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
    story.extend(keep_table(leg_t, min_space=34*mm))
    story.append(sp(4))

    def q_block(num, total, text, opts, ST):
        if num == "PB":
            story.append(PageBreak())
            return
        block = [
            Paragraph(f"QUESTION {num} OF {total}", P['q_label']),
            Paragraph(text, P['q_text']),
        ]
        for o in opts:
            block.append(Paragraph(o, P['q_opt']))
        block.append(Paragraph("My top 2: _______  and  _______", P['ans']))
        block.append(rule(RULE_COLOR, 0.3))
        story.extend(keep_block(*block, min_space=52*mm))

    # Section A
    story.append(PageBreak())
    push_block(
        story,
        Paragraph("<a name='section_a'/>SECTION A: How you process information", P['eyebrow']),
        rule(SAGE, 0.8),
        min_space=18*mm,
    )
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
        ('PADDING',     (0,0), (-1,-1), 4),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 10*mm),
    ]))
    story.extend(keep_table(sa_t, min_space=28*mm))

    # Section B
    story.append(PageBreak())
    push_block(
        story,
        Paragraph("<a name='section_b'/>SECTION B: How you solve problems", P['eyebrow']),
        rule(SAGE, 0.8),
        min_space=18*mm,
    )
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
        ("PB","","",[]),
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
        ('PADDING',     (0,0), (-1,-1), 4),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 10*mm),
    ]))
    story.extend(keep_table(sb_t, min_space=28*mm))
    story.append(PageBreak())

    # Section C
    push_block(
        story,
        Paragraph("<a name='section_c'/>SECTION C: How you work with people", P['eyebrow']),
        rule(SAGE, 0.8),
        min_space=18*mm,
    )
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
        ('PADDING',     (0,0), (-1,-1), 4),
        ('LEADING',     (0,0), (-1,-1), 12),
        ('ROWHEIGHT',   (1,1), (-1,-1), 10*mm),
    ]))
    story.extend(keep_table(sc_t, min_space=28*mm))
    story.append(PageBreak())

    # Final scoring
    push_block(
        story,
        Paragraph("<a name='final_scoring'/>FINAL SCORING", P['eyebrow']),
        Paragraph("Add your tallies from all 3 sections for each style:", P['h3']),
        sp(2),
        min_space=22*mm,
    )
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
    story.extend(keep_table(ft, min_space=56*mm))
    story.append(sp(3))
    story.append(Paragraph(
        "Your dominant style has the highest total. Your secondary style is the next highest. "
        "Both matter. Go to Part Three and read both profiles in full.",
        P['note']))
    story.append(SoftBox([
        Paragraph("COMBINED PROFILES", P['q_label']),
        Paragraph(
            "If two totals are close, treat your result as a blended profile rather than forcing a single label. "
            "Most people are not one pure type. Your dominant style shows your default preference; your secondary style often shows how you expand under pressure, creativity, or collaboration.",
            P['body']),
    ], T_SAGE, SAND, CW))
    story.append(PageBreak())

    # PART 3 — TYPES
    story.append(Paragraph("<a name='part_three'/>PART THREE", P['eyebrow']))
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
    story.extend(keep_table(row1, min_space=34*mm))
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
    story.extend(keep_table(row2, min_space=34*mm))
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
            "letter": "AN", "col": T_ROSE, "bg": T_ROSE_BG,
            "quote": ("It is a capital mistake to theorise before one has data.", "Arthur Conan Doyle — Sherlock Holmes"),
            "context": ("In practice, analytical thinkers are the people who notice the error in the spreadsheet, "
                        "ask the question nobody else thought to ask, and deliver work others can rely on. "
                        "They thrive in environments where precision matters. If this is your dominant style, "
                        "your value is not just in what you produce, but in the quality standards you hold. "
                        "The world needs people who will not let a flawed assumption slide."),
            "example": ("Picture this: your team's weekly meeting keeps running over time with no clear outcomes. While others accept it as 'just how things are', you instinctively break it down — no defined agenda, key decision-makers missing, too much discussion and not enough resolution. You propose a timed agenda circulated in advance, a single stated purpose for each meeting, and a 5-minute wrap-up with named action points. The meeting shrinks from 90 minutes to 45. Nobody else analysed the problem — they just lived with it. That is the analytical mind at work: seeing what is wrong, breaking it into parts, and fixing it systematically."),
            "science": (
                "Analytical thinking — also called convergent thinking — was first formally described "
                "by psychologist J.P. Guilford in the 1950s. It refers to the cognitive process of "
                "bringing together information to arrive at a single, well-established answer. "
                "Neuroimaging studies show that convergent thinking activates the left hemisphere, "
                "particularly regions associated with focused attention and logical processing.\n\n"
                "Research shows that analytical thinking correlates strongly with crystallised "
                "intelligence (r = .50–.70). It involves linear processing, deductive reasoning, "
                "and the application of learned rules. Eysenck & Keane (2008) describe it as "
                "sequential exploration of the problem space with clearly defined steps. The strength "
                "of this style is precision and reliability — its limitation is that focused, linear "
                "processing can be detrimental to divergent creative performance (Baird et al., 2012)."
            ),
            "signs": [
                "You naturally make lists, outlines, and structures",
                "You enjoy working with data, numbers, and logic",
                "You need a clear brief before you begin",
                "You trust evidence and facts over gut feeling",
                "You like things to be controlled and predictable",
            ],
            "strengths": ["Precision and reliability", "Spotting errors and inconsistencies",
                          "Structured communication", "Strong planning and forecasting"],
            "blinds": ["Tendency toward analysis paralysis",
                       "Can miss creative or unconventional solutions",
                       "May be too rigid in genuinely new situations"],
            "ai": ("AI is your best complement for creative phases. You provide structure and "
                   "verification — AI provides ideas. Try: Suggest 10 unconventional approaches "
                   "to [problem] — then you evaluate analytically."),
            "team": ("You need creative visionaries and associative thinkers who see opportunities "
                     "you might miss. Intuitive thinkers who decide fast under uncertainty also complement you well."),
        },
        {
            "num": "02", "name": "Conceptual / Abstract Thinking",
            "letter": "KO", "col": T_SAGE, "bg": T_SAGE_BG2,
            "quote": ("I would rather have questions that cannot be answered than answers that cannot be questioned.", "Richard Feynman"),
            "context": ("Conceptual thinkers are often the ones in a meeting who say: wait, but what are we "
                        "actually trying to solve here? — reframing the entire conversation. They build mental "
                        "maps of how things connect. If this is your dominant style, you are at your best "
                        "designing frameworks, developing strategy, or translating complexity into clarity. "
                        "The challenge is learning when to come down from altitude."),
            "example": ("A conceptual thinker joins a new company and within two weeks asks: 'what problem are we actually solving?' — a question nobody has asked in years. They are not being difficult; they are doing what comes naturally: looking for the underlying model before engaging with the details. The same person can explain a complex regulatory framework to a non-expert using a single analogy, or design a training programme from first principles rather than copying what existed before. If you have ever been told you 'think too abstractly' or 'need to come back down to earth', you likely have a strong conceptual style."),
            "science": (
                "Conceptual or abstract thinking is the cognitive capacity to engage with ideas not "
                "tied to concrete objects — to reason about possibilities, hypothetical situations, "
                "and relationships between complex principles. Research identifies the medial "
                "prefrontal cortex and default mode network as key neural substrates of abstract thought.\n\n"
                "Abstract thinking enables higher-order reasoning: identifying patterns across different "
                "situations, applying principles broadly, and engaging in hypothetical thinking. "
                "Goldstein & Scheerer (1941) described the abstract attitude as a dynamic mental stance "
                "requiring cognitive flexibility — the capacity to shift perspectives when a situation "
                "demands a new approach. Eysenck & Keane (2008) describe mental models as representations "
                "that allow us to simulate situations and predict consequences."
            ),
            "signs": [
                "You see the big picture before the details",
                "You enjoy thinking about principles and theory, not just practice",
                "You switch easily between concrete and abstract",
                "You have a tendency to look for meaning behind things",
                "You enjoy building frameworks and models for understanding",
            ],
            "strengths": ["Seeing patterns and principles", "Communicating complex concepts",
                          "Strategic vision", "Connecting theory with practice"],
            "blinds": ["Can drift into excessive abstraction",
                       "May impatiently skip implementation details",
                       "Can feel frustrated when others do not see what you see"],
            "ai": ("AI is great for rapidly prototyping concepts. You design the framework — AI fills "
                   "it with content. Try: Help me develop this model: [your framework] or "
                   "What are the weaknesses of this concept?"),
            "team": ("You need analytical detail people and implementers who turn your visions into "
                     "concrete steps. Intuitive thinkers tell you what actually works in practice."),
        },
        {
            "num": "03", "name": "Associative Thinking",
            "letter": "AS", "col": T_CLAY, "bg": T_CLAY_BG,
            "quote": ("Immature poets imitate; mature poets steal. The good poet welds his theft into something unique.", "T.S. Eliot"),
            "context": ("Associative thinkers are the connectors — the people who read about biology and "
                        "immediately see implications for business, or apply a metaphor from one field to solve "
                        "a problem in another. This style is at the root of most innovation. If this is your "
                        "dominant style, your unusual combinations of ideas are not accidental — they are a "
                        "cognitive gift. The work is building structures that turn those ideas into reality."),
            "example": ("An associative thinker reads an article about ant colony behaviour and immediately sees a solution to their team's communication breakdown. Or they hear a song lyric and it unlocks the framing for a presentation they have been stuck on for days. These are not coincidences — they are the result of a mind that is constantly scanning for unexpected connections. Many of the most celebrated innovations in history came from this cross-domain leaping: Velcro from burrs on a dog's fur, the structure of DNA from X-ray crystallography, the iPhone from combining a phone, a camera, and an internet device. If your best ideas tend to arrive from left field, you are likely an associative thinker."),
            "science": (
                "Associative thinking is the cognitive ability to connect concepts stored in memory — "
                "making links between ideas that others perceive as unrelated. Research published in "
                "Trends in Cognitive Sciences (Beaty & Kenett, 2023) synthesises decades of work showing "
                "that creativity fundamentally involves associative processes: highly creative people travel "
                "further in semantic space and make larger leaps between associations.\n\n"
                "Two forms have been identified: free association (concepts spontaneously connected) and "
                "goal-directed association (concepts strategically combined). Both engage brain regions "
                "involved in semantic and episodic memory. Boden (1991, cited in Eysenck & Keane, 2008) "
                "calls it the foundation of combinational creativity — producing new combinations of "
                "familiar ideas. A 2025 study in npj Science of Learning found that associative thinking "
                "predicts learning outcomes, independent of general intelligence."
            ),
            "signs": [
                "You naturally say that reminds me of... or it is like...",
                "Ideas come at unexpected moments from unrelated stimuli",
                "You are cross-disciplinary, drawn to many areas at once",
                "You see parallels others perceive as unrelated",
                "You easily connect concepts from different fields",
            ],
            "strengths": ["Creativity and originality", "Rapid idea generation",
                          "Cross-disciplinary thinking", "Finding unconventional solutions"],
            "blinds": ["May struggle to finish — scattered projects syndrome",
                       "Can jump between ideas too quickly",
                       "Dislikes systematic, repetitive work"],
            "ai": ("AI expands your associations. You provide the initial connection — AI grows it wide. "
                   "Try: What do [A] and [B] have in common? or What unusual analogies exist for [concept]?"),
            "team": ("You need analytical thinkers and implementers who structure and complete your ideas. "
                     "Convergent thinkers who select the best ideas and execute them balance you well."),
        },
        {
            "num": "04", "name": "Intuitive Thinking",
            "letter": "IN", "col": T_GOLD, "bg": T_GOLD_BG,
            "quote": ("Have the courage to follow your heart and intuition. They somehow already know what you truly want to become.", "Steve Jobs"),
            "context": ("Intuitive thinkers often find it difficult to explain how they know something — they "
                        "just do. This is not a weakness; it is accumulated pattern recognition operating "
                        "faster than conscious thought. If this is your dominant style, your read of a "
                        "situation is often more accurate than others give you credit for. The real work is "
                        "calibrating when your gut draws on genuine experience, and when it may be reflecting "
                        "an unexamined assumption."),
            "example": ("A hiring manager interviews twenty candidates and knows within the first five minutes which two are worth pursuing — before they can fully articulate why. A doctor walks into a patient's room and immediately senses something is wrong before reviewing a single test result. An experienced entrepreneur turns down a deal that looks perfect on paper because 'something feels off' — and three months later, the company they declined collapses. This is intuitive thinking in action: pattern recognition built from thousands of prior experiences, operating faster than the conscious mind can follow. If you have ever been right in situations where you could not explain how you knew, this is your dominant style."),
            "science": (
                "Intuitive thinking corresponds to what Nobel laureate Daniel Kahneman (2011) calls "
                "System 1: fast, automatic processing based on associative memory and emotion. Kahneman "
                "drew on Stanovich & West (1999), who formally described these two cognitive modes. "
                "System 1 runs automatically and generates impressions and intuitions for the slower "
                "System 2 to endorse or override.\n\n"
                "Eysenck & Keane (2008) show how expert intuition develops through accumulated "
                "experience: chess masters, doctors, and firefighters recognise patterns in complex "
                "situations without consciously searching alternatives — because they have thousands "
                "of prior patterns stored in long-term memory. This is not guessing; it is "
                "pattern-matched expertise. The limitation is that System 1 is also the source of "
                "cognitive biases — intuition built on unexamined assumptions can mislead."
            ),
            "signs": [
                "You quickly know what is right, even without immediately explaining it",
                "You can read the atmosphere of a room, people, situations",
                "You rely on gut feeling in important decisions",
                "Looking back, your intuition was usually right",
                "You find it hard to justify every step with analysis",
            ],
            "strengths": ["Fast orientation in complex situations", "Empathy and reading people",
                          "Deciding well under uncertainty", "Natural authenticity and authority"],
            "blinds": ["Intuition can be influenced by cognitive biases",
                       "Harder to justify decisions to analytical people",
                       "Can overlook data that contradicts gut feeling"],
            "ai": ("Use AI as a second opinion. Let it verify whether your intuition holds analytically. "
                   "Try: My intuition says [X]. What are the arguments for and against?"),
            "team": ("Analytical thinkers verify your intuitive decisions with data. "
                     "Conceptual thinkers see the systemic consequences of your fast decisions."),
        },
        {
            "num": "05", "name": "Divergent / Creative Thinking",
            "letter": "DI", "col": T_LAV, "bg": T_LAV_BG,
            "quote": ("You can\'t use up creativity. The more you use, the more you have.", "Maya Angelou"),
            "context": ("Divergent thinkers ask what if we did it completely differently? — and mean it. "
                        "They generate ideas at a pace that can feel overwhelming to others, and are energised "
                        "by possibility. If this is your dominant style, your creative engine is one of your "
                        "greatest assets. The challenge is choosing which ideas to pursue and building the "
                        "discipline to see them through. Your incubation phases are not procrastination. "
                        "They are necessary."),
            "example": ("A divergent thinker is given the brief: 'we need to improve customer retention'. While others suggest loyalty cards and discount schemes, they come back with twelve completely different ideas — a community platform, a co-creation programme, a surprising unboxing experience, a referral model based on friendship rather than incentives. Most will not work. Two or three are genuinely original. That ratio is the point: divergent thinkers generate the raw material of innovation. The same mind that floods a brainstorm with ideas tends to struggle to pick one and ship it. If you have ever been told you have too many ideas, or found yourself starting things you do not finish, you know this feeling well."),
            "science": (
                "Divergent thinking — first formally described by J.P. Guilford in the 1950s — is the "
                "cognitive process of generating multiple possible solutions from a single starting "
                "point. It is the defining feature of creative cognition and the counterpart to "
                "convergent thinking. Neuroimaging research links divergent thinking to the default "
                "mode network, associated with spontaneous, unconstrained thought.\n\n"
                "Wallas (1926, cited in Eysenck & Keane, 2008) described four creative phases: "
                "preparation (intentional work), incubation (unconscious processing), illumination "
                "(the aha moment), and verification (testing the solution). Divergent thinkers "
                "naturally inhabit preparation and illumination phases. Research shows this style "
                "correlates with word fluency and unconventional thinking — and that incubation "
                "periods demonstrably improve the quality of subsequent creative output."
            ),
            "signs": [
                "You generate many ideas, even for a single problem",
                "You enjoy brainstorming, ideation, experimenting",
                "You like to break rules — what if we did it this way?",
                "Boredom and routine wear you down",
                "Best ideas come after incubation: rest, a walk, a shower",
            ],
            "strengths": ["Originality and unconventional approaches",
                          "Seeing opportunities where others see problems",
                          "Energising presence in a team", "Flexibility and adaptability"],
            "blinds": ["Implementation and following through on projects",
                       "Structured, repetitive work",
                       "Can generate too many ideas without prioritising"],
            "ai": ("AI is your implementation partner. You provide the vision — AI helps with structure. "
                   "Try: I have this idea: [X]. Help me structure it into an action plan."),
            "team": ("Analytical thinkers for execution and convergent thinkers for selecting the best "
                     "ideas. Systems thinkers see the consequences of your creative solutions."),
        },
        {
            "num": "06", "name": "Systems Thinking",
            "letter": "SY", "col": T_TEAL, "bg": T_TEAL_BG,
            "quote": ("You never change things by fighting the existing reality. Build a new model that makes the existing model obsolete.", "Buckminster Fuller"),
            "context": ("Systems thinkers are rare and increasingly valuable. In a world of short-term "
                        "thinking, the ability to perceive how decisions ripple through interconnected "
                        "structures over time is a genuine advantage. If this is your dominant style, "
                        "your instinct to zoom out is not negativity — it is foresight. The skill to "
                        "develop is communicating what you see in ways others can act on, without "
                        "losing them in complexity."),
            "example": ("A systems thinker is told their company is considering a 20% price cut to gain market share. While others focus on the short-term revenue boost, they immediately start mapping consequences: competitors will match the cut within weeks, margins compress for everyone, the market repositions downward, and the brand suffers long-term damage that takes years to undo. They are not pessimistic — they are seeing the feedback loop. The same person, asked to improve a school's performance, will not just look at test scores; they will ask about teacher wellbeing, parental involvement, classroom size, and funding cycles — because they understand that everything connects to everything else."),
            "science": (
                "Systems thinking is a cognitive approach that sees the world in terms of "
                "interrelationships and feedback loops rather than linear cause-and-effect. The concept "
                "was formalised by Barry Richmond (1987) and popularised by Peter Senge in The Fifth "
                "Discipline (1990), who defined it as a discipline for seeing wholes — a framework "
                "for seeing interrelationships rather than things, for seeing patterns of change rather "
                "than static snapshots.\n\n"
                "Donella Meadows (2008) described systems as elements coherently organised to achieve "
                "a purpose — and argued that the least obvious part is often the most crucial. Systems "
                "thinkers perceive what Meadows called leverage points: places where small changes "
                "produce large results. Researchers Sweeney & Sterman identify core systems thinking "
                "skills as understanding how behaviour arises from agent interactions over time, and "
                "discovering the feedback loops underlying observed patterns."
            ),
            "signs": [
                "You instinctively ask what will this lead to in 5 years?",
                "You see how different parts of a system influence each other",
                "Unintended consequences of decisions concern you",
                "You enjoy complex problems — the more layers, the better",
                "You naturally map stakeholders, dependencies, feedback loops",
            ],
            "strengths": ["Anticipating unintended consequences",
                          "Complex strategic thinking",
                          "Resistance to short-sighted solutions",
                          "Strong sense of the whole"],
            "blinds": ["Can be paralysed by complexity",
                       "Hard to communicate simply",
                       "May overlook simplicity when it works"],
            "ai": ("AI is great for mapping complex systems. Try: What are the second-order effects of "
                   "[X] on system [Y]? or Help me map the feedback loops in this system."),
            "team": ("Practical implementers translate your analyses into action. "
                     "Intuitive thinkers quickly see what is happening on the ground."),
        },
    ]

    for td in types_data:
        col = td["col"]

        # Type header block
        story.append(NextPageTemplate('chapter'))
        story.append(PageBreak())
        story.append(NextPageTemplate('inner'))

        # Dark chapter opener
        story.append(Paragraph(f"<a name='type_{td['num']}'/>TYPE {td['num']} OF 06", P['eyebrow']))
        story.append(Paragraph(td["name"], P['h1_lt']))
        story.append(HRFlowable(width=36, thickness=1.5, color=col, spaceAfter=4*mm))
        story.append(Paragraph(td["science"], P['body']))
        story.append(sp(4))
        story.append(SoftBox([
            Paragraph(f'"{td["quote"][0]}"', P['quote']),
            Paragraph(f"— {td['quote'][1]}", P['cite']),
        ], col, td["bg"], CW))
        story.append(sp(3))
        story.append(Paragraph(td["context"], P["body"]))
        story.append(sp(3))
        story.append(SoftBox([
            Paragraph("A REAL EXAMPLE", P['eyebrow_sm']),
            Paragraph(td["example"], P['body']),
        ], col, td["bg"], CW))
        story.append(PageBreak())

        # Inner page with details
        story.append(Paragraph(f"TYPE {td['num']} · {td['name'].upper()}", P['eyebrow']))
        story.append(rule())

        # How to recognise it
        story.append(Paragraph("How to recognise it in yourself", P['h3_c']))
        for sign in td["signs"]:
            story.append(Paragraph(f"→  {sign}", P['li']))
        story.append(sp(2))

        # Strengths + blind spots as two-column table
        s_rows = [["YOUR STRENGTHS", "YOUR BLIND SPOTS"]]
        cell_style = ParagraphStyle(
            'sb_cell',
            parent=P['body_sm'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11,
            spaceAfter=0,
            textColor=INK,
        )
        max_len = max(len(td["strengths"]), len(td["blinds"]))
        for i in range(max_len):
            l = Paragraph(f"+ {td['strengths'][i]}", cell_style) if i < len(td["strengths"]) else ""
            r = Paragraph(f"- {td['blinds'][i]}", cell_style) if i < len(td["blinds"]) else ""
            s_rows.append([l, r])

        half = (CW - 3*mm) / 2
        sb_table = Table(s_rows, colWidths=[half, half], spaceBefore=2*mm, spaceAfter=4*mm)
        sb_table.setStyle(TableStyle([
            ('BACKGROUND',  (0,0), (-1,0), col),
            ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
            ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',    (0,0), (-1,-1), 9),
            ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
            ('TEXTCOLOR',   (0,1), (-1,-1), INK),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
            ('GRID',        (0,0), (-1,-1), 0.5, RULE_COLOR),
            ('PADDING',     (0,0), (-1,-1), 6),
            ('VALIGN',      (0,0), (-1,-1), 'TOP'),
            ('LEADING',     (0,0), (-1,-1), 13),
        ]))
        story.extend(keep_table(sb_table, min_space=44*mm))

        # Working with AI
        ai_box = SoftBox([
            Paragraph("WORKING WITH AI", P['q_label']),
            Paragraph(td["ai"], P['body']),
        ], col, colors.HexColor("#F8F3EC"), CW)
        push_block(story, ai_box, min_space=26*mm)
        story.append(sp(2))

        # Who you need in your team
        team_box = SoftBox([
            Paragraph("WHO YOU NEED IN YOUR TEAM", P['q_label']),
            Paragraph(td["team"], P['body']),
        ], T_SAGE, SAND, CW)
        push_block(story, team_box, min_space=26*mm)

    # ── PART 4 — ACTION ──────────────────────────────────────
    story.append(NextPageTemplate('inner'))
    story.append(PageBreak())
    story.append(Paragraph("<a name='part_four'/>PART FOUR", P['eyebrow']))
    story.append(Paragraph("How to use your profile", P['h1']))
    story.append(rule())

    story.append(Paragraph("<a name='profile_glance'/>Your profile at a glance", P['h2']))
    profile_rows = [
        ["", "Style", "AI resistance", "Ideal work contexts"],
        ["AN", "Analytical", "Medium", "Data, engineering, science, law"],
        ["KO", "Conceptual", "High", "Strategy, education, research, consulting"],
        ["AS", "Associative", "High", "Marketing, innovation, entrepreneurship"],
        ["IN", "Intuitive", "Very high", "Leadership, crisis management, care work"],
        ["DI", "Divergent", "Medium-high", "Design, startups, creative fields"],
        ["SY", "Systems", "High", "Management, architecture, policy, IT"],
    ]
    pt = Table(profile_rows, colWidths=[12*mm, 40*mm, 38*mm, 80*mm])
    pt.setStyle(TableStyle([
        ('BACKGROUND',  (0,0), (-1,0), INK),
        ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 9),
        ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',   (0,1), (-1,-1), INK),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
        ('GRID',        (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('ALIGN',       (0,0), (0,-1), 'CENTER'),
        ('FONTNAME',    (0,1), (0,-1), 'Helvetica-Bold'),
    ]))
    story.extend(keep_table(pt, min_space=44*mm))
    story.append(sp(5))

    story.append(Paragraph("<a name='flexibility'/>Cognitive flexibility: developing weaker styles", P['h2']))
    story.append(Paragraph(
        "Cognitive flexibility — the ability to switch between styles depending on context — "
        "is a key predictor of success in complex environments. Eysenck & Keane (2008) show "
        "that experts deliberately choose between analytical and intuitive approaches based "
        "on the situation.",
        P['body']))

    exercises = [
        ("Strengthen Analytical:", "Decompose any problem into the smallest possible steps. Practise logic puzzles. Work with data — tables, statistics."),
        ("Strengthen Conceptual:", "Translate one concrete situation into a model, principle, or framework. Ask what stays true across different contexts."),
        ("Strengthen Associative:", "Remote associations technique — find as many connections as possible between two unrelated words. Read across disciplines. Write free associations."),
        ("Strengthen Intuitive:", "Make fast decisions in low-risk situations and observe results. Keep a record of your intuitive guesses and their accuracy."),
        ("Strengthen Divergent:", "Set a timer for 10 minutes and generate as many possible solutions as you can before judging any of them."),
        ("Strengthen Systems:", "Draw a system map of anything — your family, your workplace, your city. Ask 'what does this lead to?'"),
    ]
    for label, text in exercises:
        story.append(SoftBox([
            Paragraph(f"EXERCISE: {label.upper()}", P['q_label']),
            Paragraph(text, P['body']),
        ], T_GOLD, SAND, CW))
        story.append(sp(1))

    story.append(sp(4))
    story.append(Paragraph("<a name='team_diversity'/>Cognitive diversity in teams", P['h2']))
    story.append(Paragraph(
        "The strongest teams are not built from people with the same thinking style — but from "
        "people with complementary cognitive profiles. Research in cognitive psychology shows "
        "that diverse cognitive approaches lead to better outcomes when solving complex problems.",
        P['body']))

    team_rows = [
        ["Team goal", "Ideal cognitive mix"],
        ["Innovation", "Associative (ideas) + Conceptual (framework) + Analytical (verification) + Implementer"],
        ["Strategy", "Systems (whole) + Intuitive (practice) + Analytical (data) + Conceptual (vision)"],
        ["Product creation", "Divergent (creative) + Analytical (detail) + Systems (consequences) + Intuitive (user)"],
    ]
    tt = Table(team_rows, colWidths=[45*mm, 125*mm])
    tt.setStyle(TableStyle([
        ('BACKGROUND',  (0,0), (-1,0), INK),
        ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 9),
        ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',   (0,1), (-1,-1), INK),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
        ('GRID',        (0,0), (-1,-1), 0.5, RULE_COLOR),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('VALIGN',      (0,0), (-1,-1), 'TOP'),
        ('LEADING',     (0,0), (-1,-1), 13),
    ]))
    story.extend(keep_table(tt, min_space=42*mm))
    story.append(PageBreak())

    # ── 30-DAY PLAN ──────────────────────────────────────────
    story.append(Paragraph("<a name='action_plan'/>YOUR ACTION PLAN", P['eyebrow']))
    story.append(Paragraph("30 Days to Own Your Thinking", P['h1']))
    story.append(rule())

    story.append(Paragraph(
        "This plan is personalised by thinking style. Find your dominant type below "
        "and follow the track designed for you. Each quarter prepares you for the next.",
        P['body_m']))
    story.append(Paragraph(
        "The purpose of this plan is not to reinvent your personality in 30 days. It is to help you notice "
        "how your mind already works, make better use of your strengths, and deliberately stretch the styles "
        "that do not come as naturally. Go steadily rather than perfectly. Small, repeated adjustments tend "
        "to create far more lasting change than one intense burst of effort.",
        P['body_m']))
    story.append(sp(2))

    story.append(Paragraph("My profile:", P['h3']))
    story.append(SoftBox([
        Paragraph(
            "Dominant style: ___________________________<br/>"
            "Secondary style: ___________________________<br/>"
            "Growth area: ___________________________",
            P['body_m']),
    ], T_ROSE, SAND, CW, pad=3*mm))
    story.append(sp(3))
    story.append(SoftBox([
        Paragraph("HOW TO APPROACH THESE 30 DAYS", P['q_label']),
        Paragraph(
            "Use your dominant style as your starting point, not as a limitation. If a daily prompt feels easy, "
            "go deeper. If it feels awkward, that usually means you are working close to a real growth edge. "
            "You do not need to complete every line perfectly for the plan to work; consistency matters more than intensity.",
            P['body_m']),
    ], T_GOLD, T_GOLD_BG, CW, pad=3*mm))
    story.append(sp(2))

    quarter_label = ParagraphStyle(
        'quarter_label',
        parent=P['q_label'],
        fontSize=7,
        leading=9,
        spaceAfter=1*mm,
    )
    quarter_body = ParagraphStyle(
        'quarter_body',
        parent=P['body'],
        fontSize=9,
        leading=13,
        spaceAfter=1.2*mm,
    )
    quarter_body_muted = ParagraphStyle(
        'quarter_body_muted',
        parent=P['body_m'],
        fontSize=8.5,
        leading=12,
        spaceAfter=0,
    )

    # Quarter overview
    quarters = [
        ("QUARTER 1 · Days 1–7 — OBSERVE",
         "You will be prepared to: name your thinking style out loud and explain it to someone else.",
         "Spend this week as a silent observer of your own mind. Don't change anything yet."),
        ("QUARTER 2 · Days 8–14 — OPTIMISE",
         "You will be prepared to: redesign at least one part of your daily work to suit your style.",
         "Use what you observed. Restructure, communicate, protect your best thinking time."),
        ("QUARTER 3 · Days 15–21 — DEVELOP",
         "You will be prepared to: use a thinking style that doesn't come naturally — intentionally.",
         "15 minutes a day on a targeted exercise for your growth area. Uncomfortable = progress."),
        ("QUARTER 4 · Days 22–30 — CONNECT",
         "You will be prepared to: identify and engage one person whose thinking complements yours.",
         "Apply your profile to relationships, teams, and collaboration. Seek cognitive diversity."),
    ]

    for q_title, q_prepared, q_desc in quarters:
        story.append(SoftBox([
            Paragraph(q_title, quarter_label),
            Paragraph(
                f"<b>By the end you will be prepared to:</b> {q_prepared[q_prepared.find(':')+2:]}",
                quarter_body),
            Paragraph(q_desc, quarter_body_muted),
        ], T_ROSE, SAND, CW, pad=3*mm))
        story.append(sp(1))

    story.append(PageBreak())

    # ── PER-TYPE ACTION PLANS ─────────────────────────────────
    story.append(Paragraph("<a name='personalised_tracks'/>YOUR PERSONALISED TRACK", P['eyebrow']))
    story.append(Paragraph("30-Day Plan by Thinking Style", P['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Go directly to your dominant type. Each track is built specifically for how your "
        "mind works — the exercises, challenges, and milestones are tailored to your profile.",
        P['body_m']))
    story.append(sp(3))

    story.append(SoftBox([
        Paragraph("HOW TO USE THE TRACKS", P['q_label']),
        Paragraph(
            "Use your dominant style as the main track, then borrow one weekly challenge from your secondary style. "
            "That keeps the plan personalised while still building flexibility across weaker modes of thinking.",
            P['body_m']),
    ], T_GOLD, T_GOLD_BG, CW))
    story.append(sp(2))
    story.append(Paragraph(
        "You do not need to complete every exercise in a perfect sequence. The goal is to work with your natural style "
        "while gradually increasing your range. If one weekly task creates a strong insight, stay with it a little longer. "
        "Depth is often more useful than rushing to tick every box.",
        P['body_m']))
    story.append(sp(3))

    track_label = ParagraphStyle(
        'track_label',
        parent=P['q_label'],
        fontSize=7.2,
        leading=9.4,
        spaceAfter=1*mm,
    )
    track_body = ParagraphStyle(
        'track_body',
        parent=P['body'],
        fontSize=8.8,
        leading=12,
        spaceAfter=1.1*mm,
    )
    track_body_muted = ParagraphStyle(
        'track_body_muted',
        parent=P['body_m'],
        fontSize=8.5,
        leading=11.2,
        spaceAfter=1.1*mm,
    )
    track_italic = ParagraphStyle(
        'track_italic',
        parent=P['body_m'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=11.2,
        spaceAfter=1.1*mm,
    )
    track_note = ParagraphStyle(
        'track_note',
        parent=P['note'],
        fontSize=7.8,
        leading=10.3,
        spaceAfter=0,
    )

    per_type_plans = [
        {
            "name": "TYPE AN — Analytical / Convergent",
            "col": T_ROSE,
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Identify 3 situations where your analytical style created clear value — and 2 where it held you back.",
                "daily": "Each evening write one sentence: 'Today my structured thinking helped me ____. Today it made ____ harder.'",
                "challenge": "One day this week: make a decision under time pressure without a full list of pros and cons. Notice what happens.",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Have a designated 'deep analysis' block in your schedule — protected and distraction-free.",
                "daily": "Block 90 minutes of uninterrupted work. Put it in your calendar as non-negotiable. Prepare your environment the night before.",
                "challenge": "Tell one colleague: 'I work best when I have clear criteria upfront.' Practice asking for them explicitly.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Generate at least one idea per day without immediately evaluating it — just let it exist.",
                "daily": "Divergent warm-up: each morning write 5 uses for an everyday object (pen, cup, chair). No filtering allowed.",
                "challenge": "Join a brainstorm and hold back your evaluative voice for the first 10 minutes. Only generate, never critique.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Have an active working relationship with at least one associative or divergent thinker.",
                "daily": "Identify one creative or visionary person in your life. Reach out and propose a specific collaboration — even small.",
                "challenge": "In your next team meeting, ask: 'What if we completely ignored the rules here — what would we do?' Then analyse the answers.",
            },
        },
        {
            "name": "TYPE KO — Conceptual / Abstract",
            "col": T_SAGE,
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Map out where conceptual thinking gave you an advantage — and where it caused communication friction.",
                "daily": "Note one moment per day where you saw a pattern or big picture that others missed. Was it useful? Did you communicate it?",
                "challenge": "Explain one complex idea this week without using any abstractions or frameworks — only concrete examples.",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Have a regular 'big picture' thinking slot — a time where you zoom out deliberately.",
                "daily": "Schedule 30 minutes weekly (not daily) for pure conceptual thinking: no tasks, just maps, models, and connections.",
                "challenge": "Simplify one of your existing frameworks until a 12-year-old could understand it. Share it and ask for feedback.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Execute one concrete task fully — from start to finish — without handing it off or skipping implementation.",
                "daily": "Pick one idea you've had 'in theory' for a while. Spend 15 minutes each day moving it one small step toward reality.",
                "challenge": "Ask an implementer or analytical person to walk you through how they'd actually build something you've conceptualised.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Identify at least one implementer and one intuitive thinker to collaborate with on a real project.",
                "daily": "Have one honest conversation about how your thinking style lands with others. Ask: 'Is my vision useful to you — or does it feel disconnected?'",
                "challenge": "Let someone else's practical constraint shape your next concept — design within limits rather than around them.",
            },
        },
        {
            "name": "TYPE AS — Associative",
            "col": T_ROSE,
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Identify your top 3 'idea-generating triggers' — the situations, inputs, or contexts where your best connections appear.",
                "daily": "Keep a small idea log — a voice note, a notebook, a phone note. Capture every connection that appears. Don't evaluate.",
                "challenge": "Notice one time this week when you jumped to an analogy and it confused rather than clarified. What happened?",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Have a reliable 'capture + filter' system so your best ideas don't get lost and your weakest ones don't drain energy.",
                "daily": "End each day with a 5-minute review: which ideas from today are worth developing? Mark with a star. Let the rest go.",
                "challenge": "Pick one idea you've had for months and commit to finishing it before starting anything new this week.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Build one structured project plan — with deadlines, milestones, and a completion definition.",
                "daily": "15-minute daily practice: take one of your ideas and force it into a 5-step structured plan. Even if it feels constraining.",
                "challenge": "Ask an analytical thinker to help you make a plan for one of your projects. Let them lead. Follow the structure.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Have one collaborator who finishes what you start — and one who helps you pick which ideas are worth pursuing.",
                "daily": "Identify one person who has strong follow-through. Propose a specific project where they implement and you originate.",
                "challenge": "Pitch one idea to someone who thinks very differently. Listen carefully to their objections — they're not blocking you, they're data.",
            },
        },
        {
            "name": "TYPE IN — Intuitive",
            "col": T_GOLD,
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Have a first dataset: how often was your intuition right vs. wrong this week, and in what types of situations?",
                "daily": "Before any significant decision this week, write down your gut feeling first. After the outcome, check how it went.",
                "challenge": "One day this week: delay a gut-feel decision by 10 minutes and try to articulate one reason for each option. Notice if it changes anything.",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Know two contexts where your intuition is most reliable — and one where it's likely to mislead you.",
                "daily": "After each major intuitive decision, write one sentence explaining the pattern behind it: 'I felt X because I've seen Y before.'",
                "challenge": "Present one intuitive conclusion to an analytical colleague with supporting evidence. Ask them to challenge it.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Complete one task that requires working purely from data — without relying on gut feel at any step.",
                "daily": "15 minutes a day: work through a structured logic problem, a data table, or a step-by-step process. Stay in the discomfort.",
                "challenge": "Ask an analytical thinker how they approach a decision you'd normally make intuitively. Follow their process once — fully.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Identify one analytical or conceptual thinker who can help you translate your instincts into structured, shareable decisions.",
                "daily": "Before a team meeting: share your intuitive read of a situation with one colleague. Ask them to pressure-test it.",
                "challenge": "Propose a collaboration where your intuitive sensing and their analytical rigour create one decision together.",
            },
        },
        {
            "name": "TYPE DI — Divergent / Creative",
            "col": T_LAV,
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Identify the conditions under which your best creative ideas arrive — and map your personal incubation triggers.",
                "daily": "Track each day: When did the 'aha' come? What preceded it? (A walk? Music? A conversation? Boredom?) Build your pattern.",
                "challenge": "Notice one time this week when your idea generation scattered your focus rather than created value. What triggered it?",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Have a structured creative ritual — a repeatable sequence that reliably puts you in a generative state.",
                "daily": "Design and test one 'creative warm-up' routine: 10–15 minutes that you do before creative work. Repeat it every day this week.",
                "challenge": "Take one ongoing project and commit to generating zero new ideas for it this week — only develop what's already there.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Complete one project from idea to finished output — with a clear definition of 'done.'",
                "daily": "15 minutes a day: work on finishing something, not starting something. Use a timer. Stop when it rings.",
                "challenge": "Ask someone with analytical or systems thinking to help you create a completion checklist for one of your projects. Follow it.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Have one trusted collaborator who balances your creative energy with implementation rigour.",
                "daily": "Identify one person who is great at finishing, structuring, or executing. Propose a specific creative + delivery partnership.",
                "challenge": "Pitch one creative concept to a sceptical audience. Use their pushback as creative fuel — not as rejection.",
            },
        },
        {
            "name": "TYPE SY — Systems Thinking",
            "col": colors.HexColor("#1A5E4A"),
            "q1": {
                "title": "Days 1–7 · Observe",
                "prepared": "Identify two situations where systems thinking gave you foresight others lacked — and one where it caused over-complexity.",
                "daily": "Each day: draw a tiny system map of something in your life (a project, a relationship, a problem). Just boxes and arrows. 5 minutes.",
                "challenge": "Explain one complex system you understand to someone who doesn't think systemically. Observe where they get lost.",
            },
            "q2": {
                "title": "Days 8–14 · Optimise",
                "prepared": "Have a clear protocol for when to apply systems thinking — and when to deliberately simplify.",
                "daily": "Before any analysis: ask yourself 'Is the complexity I'm adding here useful to others — or just to me?' Write your answer.",
                "challenge": "Give one recommendation this week in a single sentence, without mentioning feedback loops, second-order effects, or dependencies.",
            },
            "q3": {
                "title": "Days 15–21 · Develop",
                "prepared": "Execute one concrete, short-cycle action without mapping all consequences first.",
                "daily": "15 minutes a day: practise fast, imperfect action. Set a 3-minute timer, make a decision, act on it. No systems map allowed.",
                "challenge": "Ask an intuitive thinker what their gut says about a situation you've been over-analysing. Follow their instinct once.",
            },
            "q4": {
                "title": "Days 22–30 · Connect",
                "prepared": "Identify one implementer and one intuitive person to ground your systems thinking in reality.",
                "daily": "Share one of your system maps with someone operational. Ask: 'What's missing from the ground level here?'",
                "challenge": "Co-create a decision with someone who thinks very short-term. Find the value in their perspective before pushing back.",
            },
        },
    ]

    for pt in per_type_plans:
        story.append(PageBreak())
        story.append(Paragraph(f"30-DAY TRACK: {pt['name'].upper()}", P['eyebrow']))
        story.append(rule(pt['col'], 1))
        story.append(sp(1))

        for q_key, q_label, q_color in [
            ('q1', 'QUARTER 1 · Days 1–7 · OBSERVE', T_ROSE),
            ('q2', 'QUARTER 2 · Days 8–14 · OPTIMISE', T_SAGE),
            ('q3', 'QUARTER 3 · Days 15–21 · DEVELOP', T_ROSE),
            ('q4', 'QUARTER 4 · Days 22–30 · CONNECT', T_LAV),
        ]:
            q = pt[q_key]
            story.append(SoftBox([
                Paragraph(q_label, track_label),
                Paragraph(
                    f"<b>By end of this quarter you will be prepared to:</b><br/>{q['prepared']}",
                    track_body),
                Paragraph(
                    f"<b>Daily practice:</b> {q['daily']}",
                    track_body_muted),
                Paragraph(
                    f"<b>Weekly challenge:</b> {q['challenge']}",
                    track_italic),
                Paragraph(
                    "My reflection: _________________________________________________",
                    track_note),
            ], q_color, SAND, CW, pad=2.7*mm))
            story.append(sp(1.8))

    # ── BACK COVER ───────────────────────────────────────────
    story.append(NextPageTemplate('back'))
    story.append(PageBreak())
    story.append(Paragraph("Know your mind.", P['back_tag']))
    story.append(Paragraph("<i>Own</i> your future.", P['back_tag']))
    story.append(sp(4))
    story.append(Paragraph(
        "A practical workbook grounded in cognitive psychology — for anyone who wants to "
        "understand how they think, why it matters, and how to use it as an advantage "
        "in work, creativity, and life.",
        P['back_b']))
    story.append(sp(6))

    story.append(Paragraph("WHAT'S INSIDE · EXPANDED EDITION", ParagraphStyle('bc_label',
        fontName='Helvetica', fontSize=8, textColor=T_GOLD,
        leading=11, letterSpacing=2, spaceAfter=3*mm)))
    items = [
        "6 cognitive thinking styles from psychological research",
        "18-question self-diagnostic test with scoring guide",
        "Personal profile pages with results space",
        "Strengths, blind spots, and growth areas per type",
        "AI era application — your irreplaceable edge",
        "Team cognitive diversity guide",
        "30-day action plan with weekly exercises",
        "Research-informed explanations woven throughout",
    ]
    for item in items:
        story.append(Paragraph(f"✓  {item}", P['back_li']))

    story.append(sp(10))
    story.append(Paragraph("By Tereza Trentin", P['price_s']))
    story.append(Paragraph("© 2026 ThinkYourType. All rights reserved.", P['price_s']))

    # Build
    doc.build(story)
    print(f"Done: {out}")

build()

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
from reportlab.platypus import Flowable
import reportlab.lib.colors as rlcolors

# ─── PALETTE ────────────────────────────────────────────────
INK        = colors.HexColor("#16130F")
PAPER      = colors.HexColor("#FAF7F2")
SAND       = colors.HexColor("#F0E8D8")
TERRACOTTA = colors.HexColor("#B8471E")
FOREST     = colors.HexColor("#2D5016")
AMBER      = colors.HexColor("#9B7210")
STEEL      = colors.HexColor("#2E4A5A")
PURPLE     = colors.HexColor("#5B3F7A")
FOG        = colors.HexColor("#C0B8AC")
LIGHT_FOG  = colors.HexColor("#E4DED6")
WHITE      = colors.white

W, H = A4
MARGIN_L = 20*mm
MARGIN_R = 20*mm
MARGIN_T = 22*mm
MARGIN_B = 20*mm

TYPE_COLORS = {
    "Analytické":    STEEL,
    "Konceptuální":  FOREST,
    "Asociativní":   TERRACOTTA,
    "Intuitivní":    AMBER,
    "Divergentní":   PURPLE,
    "Systémové":     colors.HexColor("#1A5E4A"),
}

# ─── PAGE CANVAS CALLBACKS ──────────────────────────────────
def cover_page_cb(canv, doc):
    canv.saveState()
    # dark background
    canv.setFillColor(INK)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    # terracotta corner triangle
    p = canv.beginPath()
    p.moveTo(W, H); p.lineTo(W-90*mm, H); p.lineTo(W, H-90*mm)
    p.close()
    canv.setFillColor(TERRACOTTA)
    canv.drawPath(p, fill=1, stroke=0)
    # amber bottom line
    canv.setFillColor(AMBER)
    canv.rect(0, 0, W*0.6, 2, fill=1, stroke=0)
    # subtle horizontal rules (texture)
    canv.setStrokeColor(colors.HexColor("#FFFFFF"))
    canv.setStrokeAlpha(0.03)
    for y in range(0, int(H), 10):
        canv.line(0, y, W, y)
    canv.restoreState()

def inner_page_cb(canv, doc):
    canv.saveState()
    canv.setFillColor(PAPER)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    # top rule
    canv.setFillColor(LIGHT_FOG)
    canv.rect(MARGIN_L, H - MARGIN_T + 4*mm, W - MARGIN_L - MARGIN_R, 0.5, fill=1, stroke=0)
    # bottom rule + page number
    canv.setFillColor(LIGHT_FOG)
    canv.rect(MARGIN_L, MARGIN_B - 6*mm, W - MARGIN_L - MARGIN_R, 0.5, fill=1, stroke=0)
    canv.setFillColor(FOG)
    canv.setFont("Helvetica", 8)
    canv.drawCentredString(W/2, MARGIN_B - 11*mm, str(doc.page))
    canv.restoreState()

def dark_page_cb(canv, doc):
    canv.saveState()
    canv.setFillColor(INK)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(colors.HexColor("#2A2520"))
    canv.setFont("Helvetica", 8)
    canv.setFillColor(colors.HexColor("#504840"))
    canv.drawCentredString(W/2, MARGIN_B - 11*mm, str(doc.page))
    canv.restoreState()

def back_cover_cb(canv, doc):
    canv.saveState()
    canv.setFillColor(INK)
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(TERRACOTTA)
    canv.rect(0, H-6, W, 6, fill=1, stroke=0)
    canv.restoreState()

# ─── STYLES ─────────────────────────────────────────────────
def make_styles():
    s = {}

    # Cover
    s['cover_eyebrow'] = ParagraphStyle('cover_eyebrow',
        fontName='Helvetica', fontSize=8, textColor=AMBER,
        spaceAfter=14*mm, leading=12,
        leftIndent=0, firstLineIndent=0,
        wordWrap='LTR')

    s['cover_title'] = ParagraphStyle('cover_title',
        fontName='Helvetica-Bold', fontSize=58, textColor=WHITE,
        leading=58, spaceAfter=4*mm, letterSpacing=-1)

    s['cover_title_em'] = ParagraphStyle('cover_title_em',
        fontName='Helvetica-BoldOblique', fontSize=58, textColor=TERRACOTTA,
        leading=58, spaceAfter=6*mm, letterSpacing=-1)

    s['cover_rule_text'] = ParagraphStyle('cover_rule',
        fontName='Helvetica', fontSize=11, textColor=colors.HexColor("#FFFFFF80"),
        leading=18, spaceAfter=2*mm, firstLineIndent=0)

    s['cover_type'] = ParagraphStyle('cover_type',
        fontName='Helvetica', fontSize=9, textColor=colors.HexColor("#FFFFFF55"),
        leading=15, firstLineIndent=0)

    s['cover_edition'] = ParagraphStyle('cover_edition',
        fontName='Helvetica', fontSize=8, textColor=colors.HexColor("#FFFFFF33"),
        leading=13, alignment=TA_RIGHT)

    # Section / chapter labels
    s['eyebrow'] = ParagraphStyle('eyebrow',
        fontName='Helvetica', fontSize=8, textColor=TERRACOTTA,
        spaceAfter=3*mm, leading=11, letterSpacing=2)

    s['eyebrow_forest'] = ParagraphStyle('eyebrow_forest',
        fontName='Helvetica', fontSize=8, textColor=FOREST,
        spaceAfter=3*mm, leading=11, letterSpacing=2)

    s['eyebrow_white'] = ParagraphStyle('eyebrow_white',
        fontName='Helvetica', fontSize=8, textColor=AMBER,
        spaceAfter=3*mm, leading=11, letterSpacing=2)

    # Headings
    s['h1'] = ParagraphStyle('h1',
        fontName='Helvetica-Bold', fontSize=32, textColor=INK,
        leading=36, spaceAfter=5*mm, spaceBefore=2*mm)

    s['h1_white'] = ParagraphStyle('h1_white',
        fontName='Helvetica-Bold', fontSize=30, textColor=WHITE,
        leading=34, spaceAfter=4*mm)

    s['h2'] = ParagraphStyle('h2',
        fontName='Helvetica-Bold', fontSize=18, textColor=INK,
        leading=22, spaceAfter=3*mm, spaceBefore=4*mm)

    s['h2_white'] = ParagraphStyle('h2_white',
        fontName='Helvetica-Bold', fontSize=18, textColor=WHITE,
        leading=22, spaceAfter=3*mm, spaceBefore=4*mm)

    s['h3'] = ParagraphStyle('h3',
        fontName='Helvetica-Bold', fontSize=13, textColor=INK,
        leading=17, spaceAfter=2*mm, spaceBefore=3*mm)

    s['h3_color'] = ParagraphStyle('h3_color',
        fontName='Helvetica-Bold', fontSize=13, textColor=TERRACOTTA,
        leading=17, spaceAfter=2*mm, spaceBefore=3*mm)

    # Body
    s['body'] = ParagraphStyle('body',
        fontName='Helvetica', fontSize=10, textColor=INK,
        leading=16, spaceAfter=3*mm, alignment=TA_JUSTIFY)

    s['body_white'] = ParagraphStyle('body_white',
        fontName='Helvetica', fontSize=10, textColor=colors.HexColor("#FFFFFF99"),
        leading=16, spaceAfter=3*mm, alignment=TA_JUSTIFY)

    s['body_muted'] = ParagraphStyle('body_muted',
        fontName='Helvetica', fontSize=10, textColor=colors.HexColor("#6A6058"),
        leading=16, spaceAfter=3*mm, alignment=TA_JUSTIFY)

    s['body_sand'] = ParagraphStyle('body_sand',
        fontName='Helvetica', fontSize=10, textColor=INK,
        leading=16, spaceAfter=3*mm, alignment=TA_JUSTIFY,
        backColor=SAND)

    # Quote
    s['pull_quote'] = ParagraphStyle('pull_quote',
        fontName='Helvetica-Oblique', fontSize=12, textColor=INK,
        leading=19, spaceAfter=2*mm, spaceBefore=2*mm,
        leftIndent=4*mm)

    s['pull_cite'] = ParagraphStyle('pull_cite',
        fontName='Helvetica', fontSize=8, textColor=FOG,
        leading=11, leftIndent=4*mm)

    # List
    s['list_item'] = ParagraphStyle('list_item',
        fontName='Helvetica', fontSize=10, textColor=INK,
        leading=15, spaceAfter=1.5*mm, leftIndent=5*mm, firstLineIndent=-5*mm)

    s['list_item_white'] = ParagraphStyle('list_item_white',
        fontName='Helvetica', fontSize=10, textColor=colors.HexColor("#FFFFFF99"),
        leading=15, spaceAfter=1.5*mm, leftIndent=5*mm, firstLineIndent=-5*mm)

    # Question
    s['q_num'] = ParagraphStyle('q_num',
        fontName='Helvetica', fontSize=8, textColor=TERRACOTTA,
        leading=11, spaceAfter=2*mm, letterSpacing=1.5)

    s['q_text'] = ParagraphStyle('q_text',
        fontName='Helvetica-Bold', fontSize=11, textColor=INK,
        leading=16, spaceAfter=3*mm)

    s['q_option'] = ParagraphStyle('q_option',
        fontName='Helvetica', fontSize=10, textColor=INK,
        leading=14, spaceAfter=2*mm, leftIndent=5*mm, firstLineIndent=-5*mm)

    # Caption / footnote
    s['footnote'] = ParagraphStyle('footnote',
        fontName='Helvetica', fontSize=8, textColor=FOG,
        leading=11, spaceAfter=1*mm)

    s['footnote_italic'] = ParagraphStyle('footnote_italic',
        fontName='Helvetica-Oblique', fontSize=8.5, textColor=colors.HexColor("#8A8178"),
        leading=13, spaceAfter=2*mm)

    # Back cover
    s['back_tagline'] = ParagraphStyle('back_tagline',
        fontName='Helvetica-BoldOblique', fontSize=30, textColor=WHITE,
        leading=36, spaceAfter=5*mm)

    s['back_body'] = ParagraphStyle('back_body',
        fontName='Helvetica', fontSize=11, textColor=colors.HexColor("#FFFFFF66"),
        leading=18, spaceAfter=4*mm)

    s['back_item'] = ParagraphStyle('back_item',
        fontName='Helvetica', fontSize=10, textColor=colors.HexColor("#FFFFFF55"),
        leading=16, spaceAfter=1*mm, leftIndent=5*mm, firstLineIndent=-5*mm)

    s['price'] = ParagraphStyle('price',
        fontName='Helvetica-Bold', fontSize=42, textColor=WHITE,
        leading=46)

    s['price_label'] = ParagraphStyle('price_label',
        fontName='Helvetica', fontSize=9, textColor=colors.HexColor("#FFFFFF44"),
        leading=14)

    return s

# ─── HELPER FLOWABLES ───────────────────────────────────────
class ColorRect(Flowable):
    def __init__(self, width, height, fill_color, radius=0):
        Flowable.__init__(self)
        self.width = width
        self.height = height
        self.fill_color = fill_color
        self.radius = radius

    def draw(self):
        self.canv.setFillColor(self.fill_color)
        if self.radius:
            self.canv.roundRect(0, 0, self.width, self.height, self.radius, fill=1, stroke=0)
        else:
            self.canv.rect(0, 0, self.width, self.height, fill=1, stroke=0)

class LeftBorderBox(Flowable):
    """Box with colored left border"""
    def __init__(self, content_paragraphs, border_color, bg_color, width, padding=4*mm):
        Flowable.__init__(self)
        self.content = content_paragraphs
        self.border_color = border_color
        self.bg_color = bg_color
        self.box_width = width
        self.pad = padding
        self._height = None

    def wrap(self, availW, availH):
        inner_w = self.box_width - 3 - self.pad*2
        total_h = self.pad
        for p in self.content:
            w, h = p.wrap(inner_w, availH)
            total_h += h + p.style.spaceAfter
        total_h += self.pad
        self._height = total_h
        self.width = self.box_width
        self.height = total_h
        return self.box_width, total_h

    def draw(self):
        c = self.canv
        h = self._height
        # bg
        c.setFillColor(self.bg_color)
        c.rect(3, 0, self.box_width - 3, h, fill=1, stroke=0)
        # border
        c.setFillColor(self.border_color)
        c.rect(0, 0, 3, h, fill=1, stroke=0)
        # content
        y = h - self.pad
        inner_w = self.box_width - 3 - self.pad*2
        for p in self.content:
            pw, ph = p.wrap(inner_w, h)
            y -= ph
            p.drawOn(c, 3 + self.pad, y)
            y -= p.style.spaceAfter

def rule(color=LIGHT_FOG, thickness=0.5):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=3*mm, spaceBefore=1*mm)

def sp(n=3):
    return Spacer(1, n*mm)

# ─── BUILD DOCUMENT ─────────────────────────────────────────
def build():
    output = "/home/claude/know_your_mind_workbook.pdf"
    doc = BaseDocTemplate(output, pagesize=A4,
        leftMargin=MARGIN_L, rightMargin=MARGIN_R,
        topMargin=MARGIN_T, bottomMargin=MARGIN_B)

    content_w = W - MARGIN_L - MARGIN_R

    # Frames
    cover_frame   = Frame(0, 0, W, H, leftPadding=20*mm, rightPadding=20*mm,
                          topPadding=18*mm, bottomPadding=18*mm, id='cover')
    inner_frame   = Frame(MARGIN_L, MARGIN_B, content_w, H-MARGIN_T-MARGIN_B,
                          leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='inner')
    dark_frame    = Frame(MARGIN_L, MARGIN_B, content_w, H-MARGIN_T-MARGIN_B,
                          leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='dark')

    doc.addPageTemplates([
        PageTemplate(id='cover',    frames=[cover_frame],  onPage=cover_page_cb),
        PageTemplate(id='inner',    frames=[inner_frame],  onPage=inner_page_cb),
        PageTemplate(id='dark',     frames=[dark_frame],   onPage=dark_page_cb),
        PageTemplate(id='backcover',frames=[cover_frame],  onPage=back_cover_cb),
    ])

    ST = make_styles()
    story = []

    # ── COVER ───────────────────────────────────────────────
    story.append(Paragraph("MIND MAP WORKBOOK · VOL. 01", ST['cover_eyebrow']))
    story.append(sp(8))
    story.append(Paragraph("Know", ST['cover_title']))
    story.append(Paragraph("Your", ST['cover_title']))
    story.append(Paragraph("Mind.", ST['cover_title_em']))
    story.append(sp(4))
    story.append(HRFlowable(width=48, thickness=2, color=TERRACOTTA, spaceAfter=5*mm))
    story.append(Paragraph(
        "A self-diagnostic workbook grounded in cognitive psychology — "
        "discover your thinking style and use it to thrive in work, "
        "creativity, and the age of AI.",
        ST['cover_rule_text']))
    story.append(sp(6))
    for t in ["— Associative Thinking", "— Conceptual Thinking",
              "— Analytical Thinking", "— Intuitive Thinking",
              "— Divergent Thinking", "— Systems Thinking"]:
        story.append(Paragraph(t, ST['cover_type']))
    story.append(sp(8))
    story.append(Paragraph("Digital Workbook · PDF · 80 pages · English Edition", ST['cover_edition']))
    story.append(PageBreak())

    # ── SWITCH TO INNER TEMPLATE ────────────────────────────
    from reportlab.platypus import NextPageTemplate
    story.append(NextPageTemplate('inner'))
    story.append(PageBreak())

    # ── INTRO ────────────────────────────────────────────────
    story.append(Paragraph("INTRODUCTION", ST['eyebrow']))
    story.append(Paragraph("Why your thinking style matters now", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Most people go through school, start a job, and then wonder why certain things "
        "feel hard — despite being smart and trying. Why does detailed data work feel "
        "draining? Why is it difficult to explain things step by step when you understand "
        "everything at once? Why does working with certain people feel like a battle, "
        "even when everyone means well?",
        ST['body']))
    story.append(Paragraph(
        "The answer isn't intelligence. It's <b>how we think</b> — and whether we know it about ourselves.",
        ST['body']))

    box1 = LeftBorderBox([
        Paragraph("KEY INSIGHT", ST['q_num']),
        Paragraph(
            '"You cannot change how you think overnight. But once you understand it, '
            'you can begin to use it deliberately."',
            ST['pull_quote']),
        Paragraph("— Cognitive Psychology Research (Eysenck & Keane, 2008)", ST['pull_cite']),
    ], TERRACOTTA, SAND, content_w)
    story.append(box1)
    story.append(sp(4))

    story.append(Paragraph(
        "Cognitive psychology shows us that people do not process information in the same way. "
        "The way we perceive, filter, interpret and connect information is characteristic for "
        "each person and relatively stable over time. This is what we call a <b>cognitive style</b>.",
        ST['body']))
    story.append(Paragraph(
        "The problem arises when we don't know our natural style — and work in conditions "
        "that conflict with it, or look for collaborators without knowing what we actually need.",
        ST['body']))

    story.append(sp(3))
    story.append(Paragraph("WHAT'S INSIDE THIS WORKBOOK", ST['eyebrow_forest']))
    for item in [
        "→  18-question self-diagnostic test — discover your dominant style",
        "→  6 cognitive thinking styles based on psychological research",
        "→  Practical tips: how to work, learn and collaborate by your type",
        "→  Your edge in the AI era — what remains irreplaceably human",
        "→  A 30-day action plan to start using your profile today",
    ]:
        story.append(Paragraph(item, ST['list_item']))

    story.append(PageBreak())

    # ── PART 1 ───────────────────────────────────────────────
    story.append(Paragraph("PART ONE", ST['eyebrow']))
    story.append(Paragraph("What is a cognitive style?", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Cognitive psychology (Eysenck & Keane, 2008) is the study of how people acquire, "
        "store, process and use information. Thinking is not one single process — it is a "
        "collection of different mechanisms that each person combines differently.",
        ST['body']))

    story.append(Paragraph("Four core types of mental processing", ST['h2']))
    rows = [
        ["Process", "What it means", "Who it favours"],
        ["Problem solving", "Finding a path from initial to goal state", "Analysts, engineers"],
        ["Creativity & discovery", "Combining new ideas (Wallas, 1926)", "Designers, founders"],
        ["Deductive reasoning", "Drawing conclusions from premises", "Scientists, lawyers"],
        ["Intuitive judgement", "Fast pattern-matching (Kahneman Sys. 1)", "Leaders, creatives"],
    ]
    t = Table(rows, colWidths=[45*mm, 80*mm, 45*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), INK),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 9),
        ('FONTNAME',   (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',  (0,1), (-1,-1), INK),
        ('BACKGROUND', (0,1), (-1,-1), PAPER),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
        ('GRID',       (0,0), (-1,-1), 0.5, LIGHT_FOG),
        ('PADDING',    (0,0), (-1,-1), 5),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('LEADING',    (0,0), (-1,-1), 13),
    ]))
    story.append(t)
    story.append(sp(4))

    story.append(Paragraph(
        "Important: Eysenck & Keane note that in everyday thinking, we use "
        '"a mixture of all these types" — but each person has a more natural '
        "access to some than others. That preference is your cognitive style.",
        ST['body_muted']))

    story.append(Paragraph("Cognitive style ≠ Intelligence", ST['h2']))
    story.append(Paragraph(
        "Your cognitive style is <b>not a measure of how smart you are</b>. "
        "Intelligence measures performance capacity; cognitive style describes how "
        "you process. Two equally intelligent people can have completely different "
        "cognitive styles — and will therefore excel in different areas and need "
        "different approaches to learning and work.",
        ST['body']))

    story.append(sp(3))
    box2 = LeftBorderBox([
        Paragraph("WHY IT MATTERS MORE THAN EVER", ST['q_num']),
        Paragraph(
            "In the AI era, machines are taking over tasks that were once in the domain "
            "of analytical and algorithmic thinking — data processing, information retrieval, "
            "text structuring. What remains valuable in humans are precisely the styles that "
            "are hardest for AI: associative linking, conceptual modelling, intuitive "
            "decision-making under uncertainty, and systems thinking.",
            ST['body']),
        Paragraph(
            "Knowing your style = knowing your competitive advantage.",
            ParagraphStyle('bold_body', parent=ST['body'], fontName='Helvetica-Bold',
                           textColor=TERRACOTTA, spaceAfter=2*mm)),
    ], TERRACOTTA, SAND, content_w)
    story.append(box2)
    story.append(PageBreak())

    # ── PART 2 — DIAGNOSTIC ──────────────────────────────────
    story.append(NextPageTemplate('inner'))
    story.append(Paragraph("PART TWO", ST['eyebrow']))
    story.append(Paragraph("Self-Diagnostic Test", ST['h1']))
    story.append(rule())

    box_inst = LeftBorderBox([
        Paragraph("HOW TO USE THIS TEST", ST['q_num']),
        Paragraph(
            "Answer instinctively — go with your first response. There are no right or wrong "
            "answers. The test has 18 questions in 3 sections of 6. At the end of each section "
            "you'll tally your score to reveal your profile.",
            ST['body']),
    ], AMBER, SAND, content_w)
    story.append(box_inst)
    story.append(sp(5))

    # Section A
    story.append(Paragraph("SECTION A — How you process information", ST['eyebrow_forest']))
    story.append(rule(LIGHT_FOG))

    questions_a = [
        ("01", "When you face a new problem, what do you do first?",
         ["A)  I break it down into parts and work step by step",
          "B)  I look at the big picture first and search for patterns",
          "C)  I feel what the right solution is, then find reasons",
          "D)  I look for an analogy — what does this remind me of?"]),
        ("02", "How do you learn new things best?",
         ["A)  Reading structured material, step by step",
          "B)  Grasping the overall concept first, then the details",
          "C)  Through practice and experimentation — learning by doing",
          "D)  By explaining it to someone else or finding examples"]),
        ("03", "When explaining something complex, what do you do naturally?",
         ["A)  Proceed logically: point 1, point 2, point 3",
          "B)  Start with a metaphor or a story",
          "C)  Draw or gesture — I visualise",
          "D)  Say 'it's like...' and use comparisons"]),
        ("04", "How do you typically work with information?",
         ["A)  Systematically — I go through everything, then draw a conclusion",
          "B)  I jump to what feels relevant to me",
          "C)  I often know the conclusion first, then look for evidence",
          "D)  I look for structure and categories"]),
        ("05", "When do your best ideas tend to arrive?",
         ["A)  During structured work, when I systematically go through a problem",
          "B)  Suddenly — in the shower, before sleep, on a walk",
          "C)  When I talk through the problem with someone",
          "D)  While reading or watching something unrelated"]),
        ("06", "What causes you more difficulty?",
         ["A)  Open-ended creativity with no structure",
          "B)  Precisely following procedures step by step",
          "C)  Working with data and numbers in detail",
          "D)  Making quick decisions without enough information"]),
    ]

    for qnum, qtext, opts in questions_a:
        story.append(Paragraph(f"QUESTION {qnum} OF 18", ST['q_num']))
        story.append(Paragraph(qtext, ST['q_text']))
        for opt in opts:
            story.append(Paragraph(opt, ST['q_option']))
        # write line
        story.append(Paragraph(
            "Your answer: ___________",
            ParagraphStyle('ans', fontName='Helvetica', fontSize=8.5,
                           textColor=FOG, leading=11, spaceAfter=4*mm, spaceBefore=1*mm)))
        story.append(rule(LIGHT_FOG, 0.3))

    story.append(sp(2))
    score_box_a = LeftBorderBox([
        Paragraph("SECTION A SCORE", ST['q_num']),
        Paragraph(
            "Count your A, B, C, D answers:   "
            "A: ___   B: ___   C: ___   D: ___",
            ST['body_muted']),
        Paragraph(
            "Mostly A → Analytical   |   Mostly B → Conceptual/Holistic   |   "
            "Mostly C → Intuitive   |   Mostly D → Associative",
            ST['footnote_italic']),
    ], FOREST, SAND, content_w)
    story.append(score_box_a)
    story.append(PageBreak())

    # Section B
    story.append(Paragraph("SECTION B — How you solve problems", ST['eyebrow_forest']))
    story.append(rule(LIGHT_FOG))

    questions_b = [
        ("07", "You face a complex decision. How do you proceed?",
         ["A)  I list pros and cons and compare options systematically",
          "B)  I think about the impact in 5 years — I see the big picture",
          "C)  I feel which choice is right, then rationalise it",
          "D)  I look for whether someone has solved this before"]),
        ("08", "You receive a vague brief with no clear instructions. How do you react?",
         ["A)  It frustrates me — I need clarity on what's expected",
          "B)  I like it — I see space for my own solution",
          "C)  I start spontaneously and see where it goes",
          "D)  I reframe the brief — I come with my own interpretation"]),
        ("09", "You hit a dead end while solving a problem. What do you do?",
         ["A)  Go back to the start and review my process",
          "B)  Step away and take a break — the solution will come",
          "C)  Try a completely different approach, even a radical one",
          "D)  Tell someone about it — talking helps me think"]),
        ("10", "How do you work with uncertainty?",
         ["A)  I gather more data before I decide",
          "B)  I'm comfortable deciding with incomplete information",
          "C)  I rely on gut feeling — 'I just know'",
          "D)  I look for rules and patterns that guide me"]),
        ("11", "How do you respond to new rules or systems?",
         ["A)  I first want to understand the logic behind them",
          "B)  I see them in the context of the bigger picture",
          "C)  I test them in practice — does it work or not?",
          "D)  I look for parallels with things I already know"]),
        ("12", "Which type of work do you naturally enjoy most?",
         ["A)  Analysis, structuring, optimisation, logical procedures",
          "B)  Strategy, vision, conceptualisation, big picture thinking",
          "C)  Creation, experiment, innovation, brainstorming",
          "D)  Synthesis, connecting domains, finding patterns"]),
    ]

    for qnum, qtext, opts in questions_b:
        story.append(Paragraph(f"QUESTION {qnum} OF 18", ST['q_num']))
        story.append(Paragraph(qtext, ST['q_text']))
        for opt in opts:
            story.append(Paragraph(opt, ST['q_option']))
        story.append(Paragraph("Your answer: ___________",
            ParagraphStyle('ans', fontName='Helvetica', fontSize=8.5,
                           textColor=FOG, leading=11, spaceAfter=4*mm, spaceBefore=1*mm)))
        story.append(rule(LIGHT_FOG, 0.3))

    story.append(sp(2))
    score_box_b = LeftBorderBox([
        Paragraph("SECTION B SCORE", ST['q_num']),
        Paragraph(
            "Count your A, B, C, D answers:   "
            "A: ___   B: ___   C: ___   D: ___",
            ST['body_muted']),
        Paragraph(
            "Mostly A → Analytical   |   Mostly B → Conceptual/Systems   |   "
            "Mostly C → Divergent/Creative   |   Mostly D → Associative",
            ST['footnote_italic']),
    ], FOREST, SAND, content_w)
    story.append(score_box_b)
    story.append(PageBreak())

    # Section C
    story.append(Paragraph("SECTION C — How you work with people and information", ST['eyebrow_forest']))
    story.append(rule(LIGHT_FOG))

    questions_c = [
        ("13", "How do you prefer to receive new information?",
         ["A)  Structured — a lecture, article, or outline",
          "B)  Conceptually — the overall framework first, then details",
          "C)  Visually — graphs, diagrams, maps, videos",
          "D)  Through stories, examples, metaphors, analogies"]),
        ("14", "In a team project, you naturally take the role of:",
         ["A)  The one who plans in detail and monitors progress",
          "B)  The one who proposes the vision and strategy",
          "C)  The one who brings unconventional ideas",
          "D)  The one who connects people and perspectives"]),
        ("15", "What most irritates you about colleagues?",
         ["A)  Chaos, not following procedures, being unsystematic",
          "B)  Short-sightedness, focusing only on detail, no vision",
          "C)  Rigidity, resistance to new approaches",
          "D)  Inability to see connections between things"]),
        ("16", "How do you learn new skills most effectively?",
         ["A)  Theory then practice: understand why, then try",
          "B)  Practice then theory: try first, then understand",
          "C)  Observation then imitation: I learn from people",
          "D)  Deconstruction: I take it apart and rebuild it"]),
        ("17", "How do you respond to criticism of your work?",
         ["A)  I want specific, factual comments with arguments",
          "B)  I want to understand how it fits into the whole picture",
          "C)  I take it as input for iteration — and keep going",
          "D)  I think about what it says about the wider context"]),
        ("18", "Which description fits you best?",
         ["A)  Systematic, precise, logical, analytical",
          "B)  Strategic, visionary, conceptual, abstract",
          "C)  Creative, intuitive, spontaneous, innovative",
          "D)  Connecting, synthesising, cross-disciplinary, associative"]),
    ]

    for qnum, qtext, opts in questions_c:
        story.append(Paragraph(f"QUESTION {qnum} OF 18", ST['q_num']))
        story.append(Paragraph(qtext, ST['q_text']))
        for opt in opts:
            story.append(Paragraph(opt, ST['q_option']))
        story.append(Paragraph("Your answer: ___________",
            ParagraphStyle('ans', fontName='Helvetica', fontSize=8.5,
                           textColor=FOG, leading=11, spaceAfter=4*mm, spaceBefore=1*mm)))
        story.append(rule(LIGHT_FOG, 0.3))

    story.append(sp(2))
    score_box_c = LeftBorderBox([
        Paragraph("SECTION C SCORE", ST['q_num']),
        Paragraph(
            "Count your A, B, C, D answers:   "
            "A: ___   B: ___   C: ___   D: ___",
            ST['body_muted']),
        Paragraph(
            "Mostly A → Analytical   |   Mostly B → Conceptual   |   "
            "Mostly C → Intuitive/Creative   |   Mostly D → Associative",
            ST['footnote_italic']),
    ], FOREST, SAND, content_w)
    story.append(score_box_c)
    story.append(sp(5))

    # Final scoring
    story.append(Paragraph("FINAL SCORING", ST['eyebrow']))
    story.append(Paragraph("Add up all A, B, C, D answers across all 3 sections:", ST['h3']))
    score_rows = [
        ["Letter", "Total count", "Your dominant style"],
        ["A", "___  /18", "Analytical / Convergent Thinking"],
        ["B", "___  /18", "Conceptual / Systems Thinking"],
        ["C", "___  /18", "Intuitive / Divergent Thinking"],
        ["D", "___  /18", "Associative Thinking"],
    ]
    st = Table(score_rows, colWidths=[20*mm, 35*mm, 115*mm])
    st.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), INK),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 9.5),
        ('FONTNAME',   (0,1), (-1,-1), 'Helvetica'),
        ('TEXTCOLOR',  (0,1), (-1,-1), INK),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
        ('GRID',       (0,0), (-1,-1), 0.5, LIGHT_FOG),
        ('PADDING',    (0,0), (-1,-1), 6),
        ('ALIGN',      (0,0), (1,-1), 'CENTER'),
    ]))
    story.append(st)
    story.append(sp(3))
    story.append(Paragraph(
        "If two letters are roughly equal: you have a combined profile — read both types. "
        "Your secondary style is your second-highest score.",
        ST['footnote_italic']))
    story.append(PageBreak())

    # ── PART 3 — THINKING TYPES ──────────────────────────────
    story.append(Paragraph("PART THREE", ST['eyebrow']))
    story.append(Paragraph("The Six Thinking Styles", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "The following profiles are grounded in cognitive psychology research. "
        "Each describes how a particular style processes information, where it "
        "excels, where it struggles, and how to leverage it — including in "
        "collaboration with AI tools.",
        ST['body_muted']))
    story.append(sp(3))

    types_data = [
        {
            "num": "01",
            "name": "Analytical / Convergent Thinking",
            "color": STEEL,
            "letter": "A",
            "science": (
                "Analytical thinking involves systematic decomposition of problems into parts, "
                "logical deduction, and working with concrete data. Eysenck & Keane (2008) describe "
                "the analytical approach as characteristic of individuals who prefer 'sequential "
                "exploration of the problem space' with clearly defined steps. Convergent thinking "
                "— the term from cognitive psychology — means focusing on one correct solution, "
                "working within structure and rules."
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
            "blind_spots": [
                "May struggle to start without enough information",
                "Tendency towards 'analysis paralysis'",
                "Can miss creative or unconventional solutions",
                "May be too rigid in genuinely new situations",
            ],
            "ai": (
                "AI is your best complement for creative and associative phases of work. "
                "You provide structure and verification — AI provides ideas and synthesis. "
                "Try: 'Suggest 10 unconventional approaches to [problem]' — then you evaluate analytically."
            ),
            "team": (
                "You need creative visionaries and associative thinkers who see opportunities "
                "you might miss. You also benefit from intuitive thinkers who decide quickly under uncertainty."
            ),
        },
        {
            "num": "02",
            "name": "Conceptual / Abstract Thinking",
            "color": FOREST,
            "letter": "B",
            "science": (
                "Conceptual thinkers build abstract mental models of the world. Eysenck & Keane (2008) "
                "describe 'mental models' as representations that allow us to simulate situations and "
                "predict consequences. A conceptual thinker naturally reasons in patterns, principles "
                "and theories rather than in specific instances."
            ),
            "signs": [
                "You naturally see the big picture before the details",
                "You enjoy thinking about principles and theory, not just practice",
                "You switch easily between concrete and abstract",
                "You have a tendency to philosophise — to look for meaning",
                "You enjoy building frameworks, models, systems for understanding",
            ],
            "strengths": ["Seeing patterns and principles", "Communicating complex concepts clearly",
                          "Strategic thinking and vision", "Connecting theory with practice"],
            "blind_spots": [
                "Can drift into excessive abstraction — 'theory without practice'",
                "May impatiently skip implementation details",
                "Can feel frustrated when others don't 'see' what you see",
            ],
            "ai": (
                "AI is a great partner for rapid prototyping of concepts and frameworks. "
                "You design the structure — AI fills it with content. "
                "Try: 'Help me develop this model: [your framework]' or 'What are the weaknesses of this concept?'"
            ),
            "team": (
                "You need analytical detail-people and implementers who turn your visions into concrete steps. "
                "You also benefit from intuitive thinkers who tell you what works in practice."
            ),
        },
        {
            "num": "03",
            "name": "Associative Thinking",
            "color": TERRACOTTA,
            "letter": "D",
            "science": (
                "Associative thinking is the ability to connect seemingly unrelated concepts and find "
                "unexpected parallels. Eysenck & Keane (2008) describe associative thinking as one of "
                "the fundamental mechanisms of the cognitive system. Boden (1991, cited in Eysenck & Keane) "
                "calls it the foundation of 'combinational creativity' — producing new combinations of "
                "familiar ideas."
            ),
            "signs": [
                "You naturally say 'that reminds me of...', 'it's like...'",
                "Ideas come to you at unexpected moments — from unrelated stimuli",
                "You are cross-disciplinary — interested in many areas at once",
                "You see parallels between things others perceive as unrelated",
                "You easily connect concepts from different fields",
            ],
            "strengths": ["Creativity and originality", "Rapid idea generation",
                          "Cross-disciplinary thinking", "Finding unconventional solutions"],
            "blind_spots": [
                "May struggle to finish things — 'scattered projects' syndrome",
                "Can jump between ideas too quickly",
                "Systematic, repetitive work doesn't suit them naturally",
            ],
            "ai": (
                "AI is great for expanding associations. You provide the initial connection — "
                "AI grows it in all directions. "
                "Try: 'What do [A] and [B] have in common?' or 'What unusual analogies exist for [concept]?'"
            ),
            "team": (
                "You need analytical thinkers and implementers who structure and complete your ideas. "
                "You benefit from convergent thinkers who select the best ideas and execute them."
            ),
        },
        {
            "num": "04",
            "name": "Intuitive Thinking",
            "color": AMBER,
            "letter": "C",
            "science": (
                "Intuitive thinking is fast decision-making based on patterns stored in memory — without "
                "conscious analysis. Kahneman describes it as 'System 1' — fast, automatic, "
                "emotionally coloured processing. Eysenck & Keane (2008) describe how experienced "
                "experts (chess masters, doctors, firefighters) recognise patterns in situations "
                "intuitively — without consciously searching alternatives — because they have "
                "thousands of patterns stored in memory."
            ),
            "signs": [
                "You quickly 'know' what's right — even without immediately being able to explain it",
                "You can read the atmosphere of a room, people, situations",
                "You rely on gut feeling in important decisions",
                "Looking back, you find your intuition was usually right",
                "You find it hard when you must justify every step with analysis",
            ],
            "strengths": ["Fast orientation in complex situations", "Empathy and reading people",
                          "Ability to decide under uncertainty", "Natural authenticity and authority"],
            "blind_spots": [
                "Intuition can be influenced by biases (cognitive bias — Kahneman)",
                "Harder to justify decisions to analytically-minded people",
                "Can overlook data that contradicts intuition",
            ],
            "ai": (
                "Use AI as a 'second opinion' — let AI verify whether your intuition also holds analytically. "
                "Try: 'My intuition says [X]. What are the arguments for and against? What would data analysis say?'"
            ),
            "team": (
                "You need analytical thinkers who verify your intuitive decisions with data. "
                "You benefit from conceptual thinkers who see the systemic consequences of your fast decisions."
            ),
        },
        {
            "num": "05",
            "name": "Divergent / Creative Thinking",
            "color": PURPLE,
            "letter": "C",
            "science": (
                "Divergent thinking — a key term in cognitive psychology — is the ability to generate "
                "many different solutions or ideas from one starting point. Wallas (1926, cited in "
                "Eysenck & Keane, 2008) describes the creative process in 4 phases: preparation "
                "(intentional work on the problem), incubation (unconscious processing), illumination "
                "(sudden insight — the 'aha moment'), and verification (testing the solution). "
                "Divergent thinkers naturally inhabit the preparation and illumination phases."
            ),
            "signs": [
                "You naturally generate many ideas — even for a single problem",
                "You enjoy brainstorming, ideation, experimenting",
                "You like to break rules — 'what if we did it this way?'",
                "Boredom and routine wear you down",
                "Best ideas come after incubation — rest, a walk, a shower",
            ],
            "strengths": ["Originality and unconventional approaches",
                          "Seeing opportunities where others see problems",
                          "Energising presence in a team", "Flexibility and adaptability"],
            "blind_spots": [
                "Implementation and following through on projects",
                "Structured, repetitive work",
                "Can generate too many ideas without prioritisation",
            ],
            "ai": (
                "AI is your implementation partner. You provide the vision and creative framework — "
                "AI helps with structure and execution. "
                "Try: 'I have this idea: [X]. Help me structure it into an action plan.'"
            ),
            "team": (
                "You need analytical thinkers for execution and convergent thinkers for selecting "
                "the best ideas. You benefit from systems thinkers who see the consequences of your creative solutions."
            ),
        },
        {
            "num": "06",
            "name": "Systems Thinking",
            "color": colors.HexColor("#1A5E4A"),
            "letter": "B",
            "science": (
                "Systems thinking is the ability to perceive relationships, feedback loops and emergent "
                "behaviour in complex systems. A systems thinker automatically sees second-order effects, "
                "side consequences and long-term dynamics. Eysenck & Keane (2008) describe how in solving "
                "complex problems we must reason about the 'problem space' — all states and relationships, "
                "not just the direct path to the goal."
            ),
            "signs": [
                "You instinctively ask 'and what will this lead to in a year / 5 years?'",
                "You see how different parts of a system influence each other",
                "Unintended consequences of decisions concern you",
                "You enjoy complex problems — the more layers, the better",
                "You naturally map stakeholders, dependencies, feedback loops",
            ],
            "strengths": ["Ability to anticipate unintended consequences",
                          "Complex strategic thinking", "Resistance to short-sighted solutions",
                          "Strong sense of the whole"],
            "blind_spots": [
                "Can be paralysed by complexity",
                "Difficult to communicate with people who want simple answers",
                "May overlook simplicity when it actually works",
            ],
            "ai": (
                "AI is a great partner for mapping complex systems and simulating them. "
                "Try: 'What are the second-order effects of decision [X] on system [Y]?' "
                "or 'Help me map the feedback loops in this system.'"
            ),
            "team": (
                "You need practical implementers who translate your systems analyses into action. "
                "You benefit from intuitive thinkers who quickly see what is happening 'on the ground'."
            ),
        },
    ]

    for t_data in types_data:
        col = t_data["color"]

        # Type header block
        story.append(NextPageTemplate('dark'))
        story.append(PageBreak())
        story.append(NextPageTemplate('inner'))

        # Dark chapter opener
        story.append(Paragraph(f"TYPE {t_data['num']} OF 06", ST['eyebrow_white']))
        story.append(Paragraph(t_data["name"], ST['h1_white']))
        story.append(HRFlowable(width=48, thickness=2, color=col, spaceAfter=5*mm))
        story.append(Paragraph(t_data["science"], ST['body_white']))
        story.append(PageBreak())

        # Inner page with details
        story.append(Paragraph(f"TYPE {t_data['num']} · {t_data['name'].upper()}", ST['eyebrow']))
        story.append(rule())

        # How to recognise it
        story.append(Paragraph("How to recognise it in yourself", ST['h3_color']))
        for sign in t_data["signs"]:
            story.append(Paragraph(f"→  {sign}", ST['list_item']))
        story.append(sp(2))

        # Strengths + blind spots as two-column table
        s_rows = [["YOUR STRENGTHS", "YOUR BLIND SPOTS"]]
        max_len = max(len(t_data["strengths"]), len(t_data["blind_spots"]))
        for i in range(max_len):
            l = f"+ {t_data['strengths'][i]}" if i < len(t_data["strengths"]) else ""
            r = f"– {t_data['blind_spots'][i]}" if i < len(t_data["blind_spots"]) else ""
            s_rows.append([l, r])

        half = (content_w - 4*mm) / 2
        sb_table = Table(s_rows, colWidths=[half, half], spaceBefore=2*mm, spaceAfter=4*mm)
        sb_table.setStyle(TableStyle([
            ('BACKGROUND',  (0,0), (-1,0), col),
            ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
            ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',    (0,0), (-1,-1), 9),
            ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
            ('TEXTCOLOR',   (0,1), (-1,-1), INK),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [PAPER, SAND]),
            ('GRID',        (0,0), (-1,-1), 0.5, LIGHT_FOG),
            ('PADDING',     (0,0), (-1,-1), 6),
            ('VALIGN',      (0,0), (-1,-1), 'TOP'),
            ('LEADING',     (0,0), (-1,-1), 13),
        ]))
        story.append(sb_table)

        # Working with AI
        ai_box = LeftBorderBox([
            Paragraph("WORKING WITH AI", ST['q_num']),
            Paragraph(t_data["ai"], ST['body']),
        ], col, colors.HexColor("#F8F3EC"), content_w)
        story.append(ai_box)
        story.append(sp(2))

        # Who you need in your team
        team_box = LeftBorderBox([
            Paragraph("WHO YOU NEED IN YOUR TEAM", ST['q_num']),
            Paragraph(t_data["team"], ST['body']),
        ], FOREST, SAND, content_w)
        story.append(team_box)

    # ── PART 4 — ACTION ──────────────────────────────────────
    story.append(NextPageTemplate('inner'))
    story.append(PageBreak())
    story.append(Paragraph("PART FOUR", ST['eyebrow']))
    story.append(Paragraph("How to use your profile", ST['h1']))
    story.append(rule())

    story.append(Paragraph("Your profile at a glance", ST['h2']))
    profile_rows = [
        ["", "Style", "AI resistance", "Ideal work contexts"],
        ["A", "Analytical", "Medium", "Data, engineering, science, law"],
        ["B", "Conceptual", "High", "Strategy, education, research, consulting"],
        ["D", "Associative", "High", "Marketing, innovation, entrepreneurship"],
        ["C", "Intuitive", "Very high", "Leadership, crisis management, care work"],
        ["C", "Divergent", "Medium-high", "Design, startups, creative fields"],
        ["B", "Systems", "High", "Management, architecture, policy, IT"],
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
        ('GRID',        (0,0), (-1,-1), 0.5, LIGHT_FOG),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('ALIGN',       (0,0), (0,-1), 'CENTER'),
        ('FONTNAME',    (0,1), (0,-1), 'Helvetica-Bold'),
    ]))
    story.append(pt)
    story.append(sp(5))

    story.append(Paragraph("Cognitive flexibility: developing weaker styles", ST['h2']))
    story.append(Paragraph(
        "Cognitive flexibility — the ability to switch between styles depending on context — "
        "is a key predictor of success in complex environments. Eysenck & Keane (2008) show "
        "that experts deliberately choose between analytical and intuitive approaches based "
        "on the situation.",
        ST['body']))

    exercises = [
        ("Strengthen Analytical:", "Decompose any problem into the smallest possible steps. Practise logic puzzles. Work with data — tables, statistics."),
        ("Strengthen Associative:", "Remote associations technique — find as many connections as possible between two unrelated words. Read across disciplines. Write free associations."),
        ("Strengthen Intuitive:", "Make fast decisions in low-risk situations and observe results. Keep a record of your intuitive guesses and their accuracy."),
        ("Strengthen Systems:", "Draw a system map of anything — your family, your workplace, your city. Ask 'what does this lead to?'"),
    ]
    for label, text in exercises:
        story.append(LeftBorderBox([
            Paragraph(f"EXERCISE: {label.upper()}", ST['q_num']),
            Paragraph(text, ST['body']),
        ], AMBER, SAND, content_w))
        story.append(sp(1))

    story.append(sp(4))
    story.append(Paragraph("Cognitive diversity in teams", ST['h2']))
    story.append(Paragraph(
        "The strongest teams are not built from people with the same thinking style — but from "
        "people with complementary cognitive profiles. Research in cognitive psychology shows "
        "that diverse cognitive approaches lead to better outcomes when solving complex problems.",
        ST['body']))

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
        ('GRID',        (0,0), (-1,-1), 0.5, LIGHT_FOG),
        ('PADDING',     (0,0), (-1,-1), 6),
        ('VALIGN',      (0,0), (-1,-1), 'TOP'),
        ('LEADING',     (0,0), (-1,-1), 13),
    ]))
    story.append(tt)
    story.append(PageBreak())

    # ── 30-DAY PLAN ──────────────────────────────────────────
    story.append(Paragraph("YOUR ACTION PLAN", ST['eyebrow']))
    story.append(Paragraph("30 Days to Own Your Thinking", ST['h1']))
    story.append(rule())

    story.append(Paragraph(
        "This plan is personalised by thinking style. Find your dominant type below "
        "and follow the track designed for you. Each quarter prepares you for the next.",
        ST['body_muted']))
    story.append(sp(3))

    story.append(Paragraph("My profile:", ST['h3']))
    story.append(LeftBorderBox([
        Paragraph(
            "Dominant style: ___________________________     "
            "Secondary style: ___________________________     "
            "Growth area: ___________________________",
            ST['body_muted']),
    ], TERRACOTTA, SAND, content_w))
    story.append(sp(5))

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
        story.append(LeftBorderBox([
            Paragraph(q_title, ST['q_num']),
            Paragraph(
                f"<b>By the end you will be prepared to:</b> {q_prepared[q_prepared.find(':')+2:]}",
                ST['body']),
            Paragraph(q_desc, ST['body_muted']),
        ], TERRACOTTA, SAND, content_w))
        story.append(sp(2))

    story.append(PageBreak())

    # ── PER-TYPE ACTION PLANS ─────────────────────────────────
    story.append(Paragraph("YOUR PERSONALISED TRACK", ST['eyebrow']))
    story.append(Paragraph("30-Day Plan by Thinking Style", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Go directly to your dominant type. Each track is built specifically for how your "
        "mind works — the exercises, challenges, and milestones are tailored to your profile.",
        ST['body_muted']))
    story.append(sp(3))

    per_type_plans = [
        {
            "name": "TYPE A — Analytical / Convergent",
            "color": STEEL,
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
            "name": "TYPE B — Conceptual / Systems",
            "color": FOREST,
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
            "name": "TYPE D — Associative",
            "color": TERRACOTTA,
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
            "name": "TYPE C (Intuitive) — Intuitive",
            "color": AMBER,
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
            "name": "TYPE C (Divergent) — Divergent / Creative",
            "color": PURPLE,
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
            "name": "TYPE B — Systems Thinking",
            "color": colors.HexColor("#1A5E4A"),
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
        story.append(Paragraph(f"30-DAY TRACK: {pt['name'].upper()}", ST['eyebrow']))
        story.append(rule(pt['color'], 1))
        story.append(sp(1))

        for q_key, q_label, q_color in [
            ('q1', 'QUARTER 1 · Days 1–7 · OBSERVE', TERRACOTTA),
            ('q2', 'QUARTER 2 · Days 8–14 · OPTIMISE', FOREST),
            ('q3', 'QUARTER 3 · Days 15–21 · DEVELOP', STEEL),
            ('q4', 'QUARTER 4 · Days 22–30 · CONNECT', PURPLE),
        ]:
            q = pt[q_key]
            story.append(LeftBorderBox([
                Paragraph(q_label, ST['q_num']),
                Paragraph(
                    f"<b>By end of this quarter you will be prepared to:</b> {q['prepared']}",
                    ST['body']),
                Paragraph(
                    f"<b>Daily practice:</b> {q['daily']}",
                    ST['body_muted']),
                Paragraph(
                    f"<b>Weekly challenge:</b> {q['challenge']}",
                    ParagraphStyle('italic_body', parent=ST['body_muted'],
                                   fontName='Helvetica-Oblique', spaceAfter=2*mm)),
                Paragraph(
                    "My reflection this quarter: _________________________________________________",
                    ST['footnote_italic']),
            ], q_color, SAND, content_w))
            story.append(sp(3))

    story.append(PageBreak())

    # ── BACK COVER ───────────────────────────────────────────
    story.append(NextPageTemplate('backcover'))
    story.append(PageBreak())
    story.append(Paragraph("Know your mind.", ST['back_tagline']))
    story.append(Paragraph("<i>Own</i> your future.", ST['back_tagline']))
    story.append(sp(4))
    story.append(Paragraph(
        "A practical workbook grounded in cognitive psychology — for anyone who wants to "
        "understand how they think, why it matters, and how to use it as an advantage "
        "in work, creativity, and life.",
        ST['back_body']))
    story.append(sp(6))

    story.append(Paragraph("WHAT'S INSIDE · 80 PAGES", ParagraphStyle('bc_label',
        fontName='Helvetica', fontSize=8, textColor=AMBER,
        leading=11, letterSpacing=2, spaceAfter=3*mm)))
    items = [
        "6 cognitive thinking styles from psychological research",
        "18-question self-diagnostic test with scoring guide",
        "Personal profile pages with results space",
        "Strengths, blind spots, and growth areas per type",
        "AI era application — your irreplaceable edge",
        "Team cognitive diversity guide",
        "30-day action plan with weekly exercises",
        "Sources from cognitive psychology literature",
    ]
    for item in items:
        story.append(Paragraph(f"✓  {item}", ST['back_item']))

    story.append(sp(10))
    story.append(Paragraph("€ 17", ST['price']))
    story.append(Paragraph("PDF Digital Download · Mind Map Workbook Series", ST['price_label']))

    # Build
    doc.build(story)
    print(f"PDF created: {output}")

build()

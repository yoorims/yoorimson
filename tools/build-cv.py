"""Build the public CV from the evidence-reviewed November 16, 2026 content.

Layout reference: https://sites.google.com/view/chaewon-kim/vitae
Keep Education and Research Interests first, dates right-aligned, and project
summaries within two sentences. Bundled fonts preserve the reviewed typography.
Requires Python and ReportLab; no system font installation is needed.
"""
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, NextPageTemplate,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/CV_YoorimSon.pdf'
FONT_DIR = ROOT / 'assets/fonts/urw-palladio'
for name, filename in [('CVRoman', 'uplr8a'), ('CVBold', 'uplb8a'),
                       ('CVItalic', 'uplri8a'), ('CVBoldItalic', 'uplbi8a')]:
    face = pdfmetrics.EmbeddedType1Face(str(FONT_DIR / (filename+'.afm')),
                                       str(FONT_DIR / (filename+'.pfb')))
    pdfmetrics.registerTypeFace(face)
    pdfmetrics.registerFont(pdfmetrics.Font(name, face.name, 'WinAnsiEncoding'))
pdfmetrics.registerFontFamily('CVRoman', normal='CVRoman', bold='CVBold',
                             italic='CVItalic', boldItalic='CVBoldItalic')

WIDTH, HEIGHT = A4
LEFT, RIGHT, BOTTOM = 36, 36, 36
INDENT = 10.8
ROW_WIDTH = WIDTH - LEFT - RIGHT - INDENT
BODY_STYLE = ParagraphStyle('Body', fontName='CVRoman', fontSize=10.9, leading=13.4)
TITLE_STYLE = ParagraphStyle('Title', parent=BODY_STYLE, fontName='CVBold')
META_STYLE = ParagraphStyle('Meta', parent=BODY_STYLE, fontName='CVItalic',
                           fontSize=10.9, leading=13.4)
DETAIL_STYLE = ParagraphStyle('Detail', parent=BODY_STYLE, fontSize=10, leading=12.5)
DATE_STYLE = ParagraphStyle('Date', parent=BODY_STYLE, alignment=TA_RIGHT,
                           fontSize=10, leading=13.4)
LOCATION_STYLE = ParagraphStyle('Location', parent=BODY_STYLE, alignment=TA_RIGHT,
                               fontSize=10.9)
PROJECT_STYLE = ParagraphStyle('Project', parent=BODY_STYLE, fontName='CVItalic',
                              leftIndent=6)
CONTRIBUTION_STYLE = ParagraphStyle('Contribution', parent=BODY_STYLE, fontSize=10,
                                   leading=12.5, leftIndent=17, firstLineIndent=-7)
SECTION_STYLE = ParagraphStyle('Section', parent=BODY_STYLE, fontSize=12,
                              leading=16, keepWithNext=True)
STYLES = {'body': BODY_STYLE, 'title': TITLE_STYLE, 'meta': META_STYLE, 'detail': DETAIL_STYLE,
          'project': PROJECT_STYLE, 'contribution': CONTRIBUTION_STYLE}
PADDING = TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                      ('LEFTPADDING', (0, 0), (-1, -1), 0),
                      ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                      ('TOPPADDING', (0, 0), (-1, -1), 0),
                      ('BOTTOMPADDING', (0, 0), (-1, -1), 0)])


@dataclass
class Dated:
    title: str
    date: str
    style: str = 'title'


def dated_row(item, date_style=DATE_STYLE):
    date_width = 104
    table = Table([[Paragraph(item.title, STYLES[item.style]),
                    Paragraph(escape(item.date), date_style)]],
                  colWidths=[ROW_WIDTH-date_width, date_width])
    table.setStyle(PADDING)
    return table


SKILLS = [
    ('Programming', 'Python'),
    ('Empirical Methods', 'Fixed-effects panel regressions, triple-difference estimation (DDD), '
     'event-study analysis, instrumental-variable estimation'),
    ('Machine Learning', 'XGBoost, feature construction, model evaluation'),
    ('Data', 'Satellite imagery and remote-sensing data, geospatial data, administrative and '
     'historical records, broadband performance data, crop reference datasets'),
    ('Languages', 'Korean (Native), English (Fluent)'),
]


def skills_table():
    label_style = ParagraphStyle('SkillLabel', parent=TITLE_STYLE, alignment=TA_RIGHT)
    rows = [[Paragraph(label, label_style), Paragraph(value, DETAIL_STYLE)] for label, value in SKILLS]
    table = Table(rows, colWidths=[106, ROW_WIDTH-106])
    table.setStyle(PADDING)
    table.setStyle(TableStyle([('RIGHTPADDING', (0, 0), (0, -1), 10),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
    return table


def small_caps(text):
    parts = []
    for word in text.split():
        parts.append(f'<font size="12">{escape(word[0].upper())}</font>'
                     f'<font size="9.6">{escape(word[1:].upper())}</font>')
    return ' '.join(parts)


sections = [
    ('Education', [
        [
            dated_row(Dated('Sogang University', 'Seoul, Korea'), LOCATION_STYLE),
            dated_row(Dated('M.A. in Economics (expected graduation: 2027)', 'Mar 2025-Present', "meta")),
            Paragraph('Advisor: Hyunjoo Yang', STYLES['detail']),
            dated_row(Dated('<link href="https://bk21econ.sogang.ac.kr/bk21econ/D_3822_23620.html" color="black"><b>BK21 FOUR (Brain Korea 21)</b>, Participating Graduate Student</link>', 'Sep 2026-Feb 2027', 'detail')),
        ],
        [
            dated_row(Dated('Hankuk University of Foreign Studies', 'Yongin, Korea'), LOCATION_STYLE),
            dated_row(Dated('B.A. in South African Languages and Cultures', 'Mar 2017-Feb 2021', "meta")),
            Paragraph('Minor in Political Science and Diplomacy', STYLES['detail']),
        ],
        [
            dated_row(Dated('University of Botswana', 'Gaborone, Botswana'), LOCATION_STYLE),
            dated_row(Dated('Exchange Student', 'Jan-May 2018', "meta")),
        ],
    ]),
    ('Research Interests', [
        [
            Paragraph('Development economics, applied microeconomics, digital infrastructure, spatial inequality, economic measurement', STYLES['detail']),
        ],
    ]),
    ('Working Papers', [
        [
            dated_row(Dated('[1] <link href="https://yoorims.github.io/yoorimson/assets/SA_Broadband_TP_prose_revised_20261024.pdf" color="black">Mobile Broadband Upgrading and Spatial Inequality in South Africa</link>', 'Oct 2026', 'title')),
            Paragraph('(with Hyunjoo Yang)', STYLES['meta']),
            Paragraph("Compares municipal broadband upgrading by initial quality, baseline poverty, and regulatory priority using quarterly Ookla data from South Africa's 2021-2024 spectrum transition.", STYLES['detail']),
            Paragraph('Reduced low-speed disadvantage can coexist with widening absolute speed gaps.', STYLES['detail']),
        ],
    ]),
    ('Research Experience', [
        [
            dated_row(Dated('<b>Research Assistant to Hyunjoo Yang</b>, <i>Sogang University</i>', 'Apr 2026-Present', 'body')),
            Paragraph('<link href="https://hy263.github.io/projects/" color="black">Sogang Spatial Economics &amp; AI Lab</link>', STYLES['meta']),
            Paragraph('Satellite-Based Crop Mapping and Area Prediction', STYLES['project']),
            Paragraph('- Prepared maize and rice reference data, geospatial panels, and rice sampling frames.', STYLES['contribution']),
            Paragraph('- Built features and evaluated XGBoost models for rice-area prediction in an Indonesian pilot.', STYLES['contribution']),
            Paragraph('North Korean Industrial Production and Economic Activity', STYLES['project']),
            Paragraph('- Built pilot geospatial panels and satellite-based indicators for a Bank of Korea collaboration on North Korean manufacturing activity.', STYLES['contribution']),
            Paragraph('- Evaluated measurement models and checked sensor coverage and sample sensitivity.', STYLES['contribution']),
        ],
        [
            dated_row(Dated('<b>Research Assistant to BooKang Seol</b>, <i>LSE</i>', 'Nov 2025-Present', 'body')),
            Paragraph('<link href="https://miracle.bookangseol.com/" color="black">MIRACLE: Subnational Economic Data for South Korea, 1960-1989</link>', STYLES['meta']),
            Paragraph('Project Leads: BooKang Seol, Changkeun Lee, Hyunjoo Yang', STYLES['detail']),
            Paragraph('- Organized historical municipal statistical yearbooks and administrative-area records.', STYLES['contribution']),
            Paragraph('- Digitized and checked population, administrative-area, and rice-production tables against the original records.', STYLES['contribution']),
        ],
    ]),
    ('Seminars & Conferences', [
        [
            dated_row(Dated('<link href="https://sites.google.com/view/ker2026/program" color="black">2026 Korean Economic Review (KER) International Conference</link>', 'Jun 22-23, 2026', 'title')),
            Paragraph('Halla Convention Center, Jeju, South Korea', STYLES['meta']),
            Paragraph('<i>The Economic Impact of Submarine Cable Arrival on Local Economic Activity:<br/>Evidence from South Africa</i> (with Hyunjoo Yang)', STYLES['body']),
        ],
    ]),
    ('Skills & Languages', [
        [skills_table()],
    ]),
]


story = []
for label, entries in sections:
    if story:
        story.append(Spacer(1, 6))
    story.append(Paragraph(small_caps(label), SECTION_STYLE))
    rule = HRFlowable(width='100%', thickness=.45, color=colors.black,
                      spaceBefore=0, spaceAfter=4)
    rule.keepWithNext = True
    story.append(rule)
    for i, entry in enumerate(entries):
        if i:
            story.append(Spacer(1, 6))
        row = Table([[entry]], colWidths=[ROW_WIDTH], hAlign='RIGHT')
        row.setStyle(PADDING)
        story.append(row)


def header(canvas, doc):
    canvas.saveState()
    canvas.setFont('CVBold', 18)
    canvas.drawCentredString(WIDTH/2, HEIGHT-28, 'YOORIM SON')
    canvas.setFont('CVRoman', 10.5)
    for i, text in enumerate(['Sogang University', 'M.A. Student in Economics | Seoul, Korea']):
        canvas.drawString(LEFT, HEIGHT-49-12.5*i, text)
    contacts = [('yoorim0917@gmail.com', 'mailto:yoorim0917@gmail.com'),
                ('yoorims.github.io/yoorimson', 'https://yoorims.github.io/yoorimson/index.html')]
    for i, (text, url) in enumerate(contacts):
        y = HEIGHT-49-12.5*i
        width = pdfmetrics.stringWidth(text, 'CVRoman', 10.5)
        canvas.setFillColor(colors.HexColor('#003b70'))
        canvas.drawRightString(WIDTH-RIGHT, y, text)
        canvas.setStrokeColor(colors.HexColor('#003b70'))
        canvas.setLineWidth(.35)
        canvas.line(WIDTH-RIGHT-width, y-2, WIDTH-RIGHT, y-2)
        canvas.linkURL(url, (WIDTH-RIGHT-width, y-2, WIDTH-RIGHT, y+10), relative=0)
    canvas.restoreState()
    footer(canvas, doc)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('CVRoman', 8.5)
    canvas.drawCentredString(WIDTH/2, 18, str(doc.page))
    canvas.restoreState()


OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc = BaseDocTemplate(str(OUTPUT), pagesize=A4,
                      title='Yoorim Son - Curriculum Vitae', author='Yoorim Son',
                      subject='Education, research experience, presentations, skills, and languages')
first_frame = Frame(LEFT, BOTTOM, WIDTH-LEFT-RIGHT, HEIGHT-82-BOTTOM,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
later_frame = Frame(LEFT, BOTTOM, WIDTH-LEFT-RIGHT, HEIGHT-36-BOTTOM,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id='First', frames=first_frame, onPage=header),
                      PageTemplate(id='Later', frames=later_frame, onPage=footer)])
doc.build([NextPageTemplate('Later'), *story])
print(OUTPUT)

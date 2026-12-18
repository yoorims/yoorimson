"""Build the two-page Palladio version of the academic CV.

The published Times New Roman version is exported from Word. Running this
script replaces the site PDF with the Palladio version.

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
    BaseDocTemplate, Frame, HRFlowable, NextPageTemplate, PageBreak,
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
BODY_STYLE = ParagraphStyle('Body', fontName='CVRoman', fontSize=10.5, leading=14)
TITLE_STYLE = ParagraphStyle('Title', parent=BODY_STYLE, fontName='CVBold')
META_STYLE = ParagraphStyle('Meta', parent=BODY_STYLE, fontName='CVItalic',
                           fontSize=10.5, leading=14)
DETAIL_STYLE = ParagraphStyle('Detail', parent=BODY_STYLE, fontSize=10, leading=13.5)
DATE_STYLE = ParagraphStyle('Date', parent=BODY_STYLE, alignment=TA_RIGHT,
                           fontSize=10, leading=14)
LOCATION_STYLE = ParagraphStyle('Location', parent=BODY_STYLE, alignment=TA_RIGHT,
                               fontSize=10.5)
PROJECT_STYLE = ParagraphStyle('Project', parent=BODY_STYLE, fontName='CVItalic',
                              leftIndent=6)
CONTRIBUTION_STYLE = ParagraphStyle('Contribution', parent=BODY_STYLE, fontSize=10,
                                   leading=13.5, leftIndent=17, firstLineIndent=-7)
SECTION_STYLE = ParagraphStyle('Section', parent=BODY_STYLE, fontSize=12,
                              leading=16, keepWithNext=True)
BULLET_STYLE = ParagraphStyle('Bullet', parent=DETAIL_STYLE, leftIndent=10,
                              bulletIndent=0, bulletFontName='CVRoman', bulletFontSize=9)
PROJECT_BULLET_STYLE = ParagraphStyle('ProjectBullet', parent=PROJECT_STYLE, leftIndent=10,
                                      bulletIndent=0, bulletFontName='CVRoman', bulletFontSize=9)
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


def dated_row(item, date_style=DATE_STYLE, date_width=108):
    table = Table([[Paragraph(item.title, STYLES[item.style]),
                    Paragraph(escape(item.date), date_style)]],
                  colWidths=[ROW_WIDTH-date_width, date_width])
    table.setStyle(PADDING)
    return table


def activity(name, role, dates, description):
    return [
        dated_row(Dated(escape(name), 'Seoul, Korea'), LOCATION_STYLE, 75),
        dated_row(Dated(escape(role), dates, 'meta')),
        Paragraph(escape(description), DETAIL_STYLE),
    ]


SKILLS = [
    ('Econometric Methods', 'Fixed-effects panel regressions, difference-in-differences (DiD), '
     'triple-difference estimation (DDD), event-study analysis, synthetic control method (SCM)'),
    ('Programming', 'Python, Stata, R'),
    ('Machine Learning', 'XGBoost, feature construction, model evaluation'),
    ('Data', 'Satellite imagery and remote-sensing data, geospatial data, administrative and '
     'historical records, broadband performance data, crop reference datasets'),
    ('Languages', 'Korean (Native) | English (Fluent) | Zulu (Basic) | Setswana (Basic)'),
]


def skills_table():
    label_style = ParagraphStyle('SkillLabel', parent=TITLE_STYLE, alignment=TA_RIGHT)
    rows = [[Paragraph(label, label_style), Paragraph(value, DETAIL_STYLE)] for label, value in SKILLS]
    table = Table(rows, colWidths=[117, ROW_WIDTH-117])
    table.setStyle(PADDING)
    table.setStyle(TableStyle([('RIGHTPADDING', (0, 0), (0, -1), 10),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5)]))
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
            dated_row(Dated('M.A. in Economics (expected graduation: 2027) | Advisor: Hyunjoo Yang', 'Mar 2025 – Present', "meta")),
            Paragraph('Relevant Coursework: Microeconomics, Macroeconomics, Econometrics,<br/>Mathematics for Economists, Introduction to Linear Algebra, Introduction to Statistics,<br/>Development Economics with AI and Unstructured Data, Economic Data Processing using AI and Big Data', STYLES['detail']),
        ],
        [
            dated_row(Dated('Hankuk University of Foreign Studies', 'Yongin, Korea'), LOCATION_STYLE),
            dated_row(Dated('B.A. in South African Languages and Cultures | Minor in Political Science and Diplomacy', 'Mar 2017 – Feb 2021', 'meta')),
        ],
        [
            dated_row(Dated('Jangan College', 'Hwaseong, Korea'), LOCATION_STYLE),
            dated_row(Dated('Associate Degree in Tourism Management', 'Feb 2012 – Feb 2015', 'meta')),
        ],
        [
            dated_row(Dated('University of Botswana', 'Gaborone, Botswana'), LOCATION_STYLE),
            dated_row(Dated('Exchange Student', 'Jan–May 2018', "meta")),
        ],
    ]),
    ('Research Interests', [
        [
            Paragraph('Development Economics, African Development, Digital Infrastructure, Structural Transformation', STYLES['detail']),
        ],
    ]),
    ('Funding', [
        [
            dated_row(Dated('<link href="https://bk21econ.sogang.ac.kr/bk21econ/D_3822_23620.html" color="black"><b>BK21 FOUR (Brain Korea 21)</b></link> | <i>Sogang University</i>', 'Sep 2026 – Feb 2027', 'body')),
            Paragraph('Participating Graduate Student in a government-funded research and education programme', STYLES['detail']),
        ],
    ]),
    ('Working Papers', [
        [
            Paragraph('<b>Mobile Broadband Upgrading and Spatial Inequality in South Africa</b> | <i>Advisor: Hyunjoo Yang</i>', BODY_STYLE),
            Paragraph("Compares municipal broadband upgrading by initial quality, baseline poverty, and regulatory priority using quarterly Ookla data from South Africa's 2021–2024 spectrum transition.", BULLET_STYLE, bulletText='\u2022'),
            Paragraph('Reduced low-speed disadvantage can coexist with widening absolute speed gaps.', BULLET_STYLE, bulletText='\u2022'),
        ],
    ]),
    ('Research Assistant Experience', [
        [
            dated_row(Dated('<b>Research Assistant to Hyunjoo Yang</b> | <i>Sogang University</i>', 'Seoul, Korea', 'body'), LOCATION_STYLE, 72),
            dated_row(Dated('Sogang Spatial Economics &amp; AI Lab', 'Apr 2026 – Present', 'meta')),
            Paragraph('Satellite-Based Crop Mapping and Yield Prediction', PROJECT_BULLET_STYLE, bulletText='\u2022'),
            Paragraph('- Prepared maize and rice reference data, geospatial panels, and rice sampling frames.', STYLES['contribution']),
            Paragraph('- Built features and evaluated XGBoost models to predict rice cultivation area in an Indonesian pilot.', STYLES['contribution']),
            Paragraph('North Korean Industrial Production and Economic Activity', PROJECT_BULLET_STYLE, bulletText='\u2022'),
            Paragraph('- Built pilot geospatial panels and satellite indicators for a Bank of Korea study of North Korean manufacturing.', STYLES['contribution']),
            Paragraph('- Evaluated measurement models and checked sensor coverage and sample sensitivity.', STYLES['contribution']),
        ],
        [
            dated_row(Dated('<b>Research Assistant to BooKang Seol</b> | <i>London School of Economics (LSE)</i>', 'Remote', 'body'), LOCATION_STYLE, 48),
            dated_row(Dated('LSE Department of International Development', 'Nov 2025 – Present', 'meta')),
            Paragraph('Project MIRACLE: Subnational Economic Data for South Korea, 1960–1989', PROJECT_BULLET_STYLE, bulletText='\u2022'),
            Paragraph('- Project Leads: BooKang Seol, Changkeun Lee, Hyunjoo Yang', STYLES['contribution']),
            Paragraph('- Organised historical municipal statistical yearbooks and administrative-area records.', STYLES['contribution']),
            Paragraph('- Digitised and checked population, administrative-area, and rice-production tables against the original records.', STYLES['contribution']),
        ],
    ]),
    ('Conference Presentations', [
        [
            dated_row(Dated('2026 Korean Economic Review (KER) International Conference', 'Jun 22–23, 2026')),
            Paragraph('<i>The Economic Impact of Submarine Cable Arrival on Local Economic Activity: Evidence from South Africa</i>', BULLET_STYLE, bulletText='\u2022'),
            Paragraph('Presenter: Yoorim Son | Co-author: Hyunjoo Yang | Halla Convention Center, Jeju, Korea', BULLET_STYLE, bulletText='\u2022'),
        ],
    ]),
    ('Additional Experience & Leadership', [
        activity(
            'MultiCampus',
            'Data Analyst Bootcamp (Python) | Government-funded K-Digital Training', 'Feb–Jul 2024',
            'Used Python to collect, manage and visualise data. Studied machine learning and deep '
            'learning and worked with a team to analyse unstructured data.',
        ),
        activity(
            'Economic Development Cooperation Fund (EDCF) Camp',
            'Tanzania Project Team', 'Aug 21–24, 2018',
            'Attended lectures on international development cooperation and contributed to a team '
            'project on the Country Partnership Strategy (CPS) for Tanzania.',
        ),
        activity(
            'Friends in Korea',
            'Intern', 'Feb 2016 – Feb 2017',
            'Supported a language exchange programme in Seoul during a year-long internship.',
        ),
        activity(
            'Africa Insight',
            'African Regional Specialist Introductory Course', 'Jun–Jul 2016',
            'Studied African history, politics and anthropology, with sessions on trade, education, '
            'public health, refugee affairs and international development cooperation.',
        ),
        activity(
            'NGO CAMP Supporters',
            'Campaigns and Social Media | Team Excellence Award', 'Apr–Aug 2016',
            'Organised outreach campaigns for CAMP, coordinated team activities and created social media content.',
        ),
        activity(
            'Incheon Asian Games Supporters',
            'Assistant Team Leader | Excellence Award', 'Mar–Nov 2014',
            'Helped lead a team that promoted the Games through social media campaigns and on-site '
            'events.',
        ),
    ]),
    ('Skills', [
        [skills_table()],
    ]),
]


story = []
for label, entries in sections:
    if label == 'Conference Presentations':
        story.append(PageBreak())
    elif story:
        story.append(Spacer(1, 12))
    story.append(Paragraph(small_caps(label), SECTION_STYLE))
    rule = HRFlowable(width='100%', thickness=.45, color=colors.black,
                      spaceBefore=0, spaceAfter=5)
    rule.keepWithNext = True
    story.append(rule)
    for i, entry in enumerate(entries):
        if i:
            story.append(Spacer(1, 8))
        row = Table([[entry]], colWidths=[ROW_WIDTH], hAlign='RIGHT')
        row.setStyle(PADDING)
        story.append(row)


def header(canvas, doc):
    canvas.saveState()
    canvas.setFont('CVBold', 18)
    canvas.drawCentredString(WIDTH/2, HEIGHT-35, 'YOORIM SON')
    canvas.setFont('CVRoman', 10.5)
    for i, text in enumerate(['Sogang University', 'M.A. Student in Economics | Seoul, Korea']):
        canvas.drawString(LEFT, HEIGHT-56-13.5*i, text)
    contacts = [('yoorim0917@gmail.com', 'mailto:yoorim0917@gmail.com'),
                ('yoorims.github.io/yoorimson', 'https://yoorims.github.io/yoorimson/index.html')]
    for i, (text, url) in enumerate(contacts):
        y = HEIGHT-56-13.5*i
        width = pdfmetrics.stringWidth(text, 'CVRoman', 10.5)
        canvas.setFillColor(colors.HexColor('#003b70'))
        canvas.drawRightString(WIDTH-RIGHT, y, text)
        canvas.setStrokeColor(colors.HexColor('#003b70'))
        canvas.setLineWidth(.35)
        canvas.line(WIDTH-RIGHT-width, y-2, WIDTH-RIGHT, y-2)
        canvas.linkURL(url, (WIDTH-RIGHT-width, y-2, WIDTH-RIGHT, y+10), relative=0)
    canvas.restoreState()
    footer(canvas, doc)


def continuation(canvas, doc):
    canvas.saveState()
    canvas.setFont('CVBold', 11)
    canvas.drawString(LEFT, HEIGHT-35, 'Yoorim Son')
    canvas.setFont('CVItalic', 10.5)
    canvas.drawRightString(WIDTH-RIGHT, HEIGHT-35, 'Curriculum Vitae')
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
                      subject='Education, research, presentations, funding, leadership, and skills')
first_frame = Frame(LEFT, BOTTOM, WIDTH-LEFT-RIGHT, HEIGHT-90-BOTTOM,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
later_frame = Frame(LEFT, BOTTOM, WIDTH-LEFT-RIGHT, HEIGHT-56-BOTTOM,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id='First', frames=first_frame, onPage=header),
                      PageTemplate(id='Later', frames=later_frame, onPage=continuation)])
doc.build([NextPageTemplate('Later'), *story])
print(OUTPUT)

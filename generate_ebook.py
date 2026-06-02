#!/usr/bin/env python3
"""
The Crochet Finisher™ — Professional Ebook PDF Generator
Generates a complete, formatted PDF ebook with cover, TOC, chapters, and bonus section.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    Image, Frame, PageTemplate, BaseDocTemplate, NextPageTemplate,
    KeepTogether, ListFlowable, ListItem
)
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage, ImageDraw, ImageFont, ImageFilter
import os
import math

# Colors
DEEP_PLUM = HexColor('#3D1E5F')
MEDIUM_PURPLE = HexColor('#5B2D8E')
SOFT_LAVENDER = HexColor('#C9A8E8')
LIGHT_LAVENDER = HexColor('#E8D5F5')
VERY_LIGHT_LAV = HexColor('#F5EEFA')
WARM_CREAM = HexColor('#FFF8F0')
GOLD = HexColor('#D4AF37')
DARK_TEXT = HexColor('#1A1A2E')
MEDIUM_TEXT = HexColor('#3D3D5C')
LIGHT_TEXT = HexColor('#6B6B8A')
TABLE_HEADER_BG = HexColor('#3D1E5F')
TABLE_ROW_ALT = HexColor('#F5EEFA')


# Page dimensions
PAGE_WIDTH, PAGE_HEIGHT = letter  # 8.5 x 11 inches
MARGIN = 0.75 * inch

OUTPUT_DIR = '/projects/sandbox/excel'
IMAGES_DIR = '/projects/sandbox/excel/images'
os.makedirs(IMAGES_DIR, exist_ok=True)


def create_cover_image():
    """Generate a professional ebook cover image."""
    width, height = 1600, 2560
    img = PILImage.new('RGB', (width, height), '#3D1E5F')
    draw = ImageDraw.Draw(img)

    # Create gradient background
    for y in range(height):
        r = int(61 + (91 - 61) * (y / height))
        g = int(30 + (45 - 30) * (y / height))
        b = int(95 + (142 - 95) * (y / height))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Add abstract geometric shapes
    # Large arc top-right
    draw.ellipse([900, -400, 2000, 700], outline='#D4AF37', width=3)
    # Medium arc bottom-left
    draw.ellipse([-300, 1800, 800, 2900], outline='#C9A8E8', width=2)
    # Small circle accent
    draw.ellipse([1200, 1900, 1500, 2200], outline='#D4AF37', width=2)
    # Decorative lines
    draw.line([(100, 600), (400, 600)], fill='#D4AF37', width=3)
    draw.line([(1200, 2400), (1500, 2400)], fill='#D4AF37', width=3)

    # Add subtle crochet hook illustration (simplified geometric)
    # Hook body
    draw.line([(780, 1750), (780, 1950)], fill='#D4AF37', width=4)
    draw.line([(820, 1750), (820, 1950)], fill='#D4AF37', width=4)
    draw.arc([760, 1700, 840, 1780], 0, 180, fill='#D4AF37', width=4)
    # Checkmark next to hook
    draw.line([(860, 1850), (890, 1890)], fill='#D4AF37', width=4)
    draw.line([(890, 1890), (940, 1810)], fill='#D4AF37', width=4)


    # Title text - using basic font since we can't guarantee system fonts
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Bold.ttf", 120)
        subtitle_font = ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Regular.ttf", 52)
        tagline_font = ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Regular.ttf", 40)
    except (OSError, IOError):
        try:
            title_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", 120)
            subtitle_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", 52)
            tagline_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", 40)
        except (OSError, IOError):
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
            tagline_font = ImageFont.load_default()

    # Main title
    title_text = "THE CROCHET"
    title_text2 = "FINISHER"
    bbox1 = draw.textbbox((0, 0), title_text, font=title_font)
    bbox2 = draw.textbbox((0, 0), title_text2, font=title_font)
    w1 = bbox1[2] - bbox1[0]
    w2 = bbox2[2] - bbox2[0]

    draw.text(((width - w1) // 2, 850), title_text, fill='#FFF8F0', font=title_font)
    draw.text(((width - w2) // 2, 1000), title_text2, fill='#FFF8F0', font=title_font)

    # TM symbol
    tm_text = "™"
    draw.text(((width + w2) // 2 + 10, 1000), tm_text, fill='#D4AF37', font=subtitle_font)

    # Subtitle
    sub_text = "The Anti-WIP Project System"
    bbox_sub = draw.textbbox((0, 0), sub_text, font=subtitle_font)
    w_sub = bbox_sub[2] - bbox_sub[0]
    draw.text(((width - w_sub) // 2, 1200), sub_text, fill='#D4AF37', font=subtitle_font)

    # Tagline at bottom
    tag_text = "Stop Starting. Start Finishing."
    bbox_tag = draw.textbbox((0, 0), tag_text, font=tagline_font)
    w_tag = bbox_tag[2] - bbox_tag[0]
    draw.text(((width - w_tag) // 2, 2300), tag_text, fill='#C9A8E8', font=tagline_font)

    # Decorative divider under subtitle
    draw.line([(600, 1300), (1000, 1300)], fill='#D4AF37', width=2)

    cover_path = os.path.join(IMAGES_DIR, 'cover.png')
    img.save(cover_path, 'PNG')
    return cover_path


def create_chapter_image_1():
    """Create a stylized image representing the cozy crochet workspace."""
    width, height = 1200, 800
    img = PILImage.new('RGB', (width, height), '#FFF8F0')
    draw = ImageDraw.Draw(img)

    # Warm gradient overlay
    for y in range(height):
        alpha = int(40 * (y / height))
        draw.line([(0, y), (width, y)], fill=(
            255 - alpha, 248 - alpha, 240 - alpha
        ))

    # Draw a cozy scene abstractly - armchair shape
    draw.rounded_rectangle([300, 300, 900, 700], radius=40, fill='#C9A8E8', outline='#5B2D8E', width=2)
    draw.rounded_rectangle([320, 200, 600, 450], radius=30, fill='#E8D5F5', outline='#5B2D8E', width=2)
    draw.rounded_rectangle([620, 200, 880, 450], radius=30, fill='#E8D5F5', outline='#5B2D8E', width=2)

    # Yarn balls
    draw.ellipse([150, 550, 250, 650], fill='#D4AF37', outline='#3D1E5F', width=2)
    draw.ellipse([100, 600, 180, 680], fill='#C9A8E8', outline='#3D1E5F', width=2)
    draw.ellipse([950, 500, 1050, 600], fill='#5B2D8E', outline='#3D1E5F', width=2)

    # Cup of tea
    draw.rounded_rectangle([950, 300, 1050, 420], radius=5, fill='#FFF8F0', outline='#3D1E5F', width=2)
    draw.arc([970, 280, 1030, 340], 200, 340, fill='#D4AF37', width=2)

    # Progress bar on a notepad
    draw.rectangle([400, 500, 750, 580], fill='white', outline='#3D1E5F', width=2)
    draw.rectangle([410, 520, 650, 560], fill='#E8D5F5', outline=None)
    draw.rectangle([410, 520, 570, 560], fill='#5B2D8E', outline=None)

    # Title overlay
    try:
        font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", 28)
    except (OSError, IOError):
        font = ImageFont.load_default()
    draw.text((380, 100), "Your Intentional Craft Space", fill='#3D1E5F', font=font)

    # Soft vignette effect
    for i in range(30):
        opacity = int(3 * i)
        draw.rectangle([i, i, width - i, height - i],
                       outline=(61, 30, 95, opacity) if i < 10 else None)

    path = os.path.join(IMAGES_DIR, 'chapter_image_1.png')
    img.save(path, 'PNG')
    return path


def create_five_pillars_infographic():
    """Create the 5 Pillars system infographic."""
    width, height = 1200, 900
    img = PILImage.new('RGB', (width, height), '#3D1E5F')
    draw = ImageDraw.Draw(img)

    # Gradient background
    for y in range(height):
        r = int(61 + (30) * (y / height))
        g = int(30 + (10) * (y / height))
        b = int(95 + (40) * (y / height))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    try:
        title_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", 36)
        pillar_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", 22)
        desc_font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", 16)
    except (OSError, IOError):
        title_font = ImageFont.load_default()
        pillar_font = ImageFont.load_default()
        desc_font = ImageFont.load_default()

    # Title
    draw.text((300, 30), "THE CROCHET FINISHER™", fill='#FFF8F0', font=title_font)
    draw.text((430, 75), "5 PILLARS", fill='#D4AF37', font=pillar_font)
    draw.line([(400, 110), (800, 110)], fill='#D4AF37', width=2)

    # 5 Pillars as horizontal bars
    pillars = [
        ("1", "WIP LIMIT", "Set your maximum active projects", "#D4AF37"),
        ("2", "VISUAL PROGRESS", "See every row of progress", "#C9A8E8"),
        ("3", "ACCOUNTABILITY", "Weekly check-ins keep you on track", "#D4AF37"),
        ("4", "STRATEGIC PLANNING", "Prioritize, don't just collect", "#C9A8E8"),
        ("5", "IDENTITY", "Become a Finisher, not just a starter", "#D4AF37"),
    ]

    y_start = 140
    bar_height = 120
    spacing = 20

    for i, (num, name, desc, accent) in enumerate(pillars):
        y = y_start + i * (bar_height + spacing)

        # Background bar
        draw.rounded_rectangle(
            [100, y, 1100, y + bar_height],
            radius=15,
            fill='#1A1A2E',
            outline=accent,
            width=2
        )

        # Number circle
        draw.ellipse([130, y + 25, 200, y + 95], fill=accent)
        draw.text((155, y + 40), num, fill='#1A1A2E', font=pillar_font)

        # Pillar name
        draw.text((230, y + 30), name, fill='#FFF8F0', font=pillar_font)

        # Description
        draw.text((230, y + 70), desc, fill='#C9A8E8', font=desc_font)

        # Arrow connecting to next
        if i < 4:
            arrow_y = y + bar_height + 5
            draw.line([(600, arrow_y), (600, arrow_y + 15)], fill=accent, width=2)
            draw.polygon([(590, arrow_y + 12), (610, arrow_y + 12), (600, arrow_y + 20)], fill=accent)

    path = os.path.join(IMAGES_DIR, 'five_pillars.png')
    img.save(path, 'PNG')
    return path


def get_styles():
    """Define all paragraph styles for the ebook."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'EbookTitle',
        parent=styles['Heading1'],
        fontSize=28,
        leading=34,
        textColor=DEEP_PLUM,
        alignment=TA_CENTER,
        spaceAfter=20,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        'ChapterTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=30,
        textColor=DEEP_PLUM,
        alignment=TA_LEFT,
        spaceAfter=12,
        spaceBefore=0,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        'ChapterSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        textColor=MEDIUM_PURPLE,
        alignment=TA_LEFT,
        spaceAfter=20,
        fontName='Helvetica-Oblique'
    ))

    styles.add(ParagraphStyle(
        'SectionHead',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=DEEP_PLUM,
        alignment=TA_LEFT,
        spaceBefore=18,
        spaceAfter=10,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        'SubSection',
        parent=styles['Heading3'],
        fontSize=13,
        leading=17,
        textColor=MEDIUM_PURPLE,
        alignment=TA_LEFT,
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    ))

    # Override existing BodyText style
    styles['BodyText'].fontSize = 11
    styles['BodyText'].leading = 16
    styles['BodyText'].textColor = DARK_TEXT
    styles['BodyText'].alignment = TA_JUSTIFY
    styles['BodyText'].spaceAfter = 8
    styles['BodyText'].fontName = 'Helvetica'

    styles.add(ParagraphStyle(
        'Quote',
        parent=styles['Normal'],
        fontSize=12,
        leading=18,
        textColor=MEDIUM_PURPLE,
        alignment=TA_CENTER,
        leftIndent=40,
        rightIndent=40,
        spaceBefore=15,
        spaceAfter=15,
        fontName='Helvetica-Oblique'
    ))

    styles.add(ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        textColor=DARK_TEXT,
        leftIndent=25,
        spaceAfter=4,
        fontName='Helvetica'
    ))

    styles.add(ParagraphStyle(
        'TOCEntry',
        parent=styles['Normal'],
        fontSize=12,
        leading=20,
        textColor=DARK_TEXT,
        fontName='Helvetica'
    ))

    styles.add(ParagraphStyle(
        'TOCChapter',
        parent=styles['Normal'],
        fontSize=13,
        leading=24,
        textColor=DEEP_PLUM,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=LIGHT_TEXT,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))

    styles.add(ParagraphStyle(
        'ActionStep',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        textColor=DEEP_PLUM,
        leftIndent=20,
        rightIndent=20,
        spaceBefore=10,
        spaceAfter=10,
        fontName='Helvetica-Bold',
        backColor=VERY_LIGHT_LAV,
    ))

    return styles


def add_header_footer(canvas_obj, doc):
    """Add header and footer to each page."""
    canvas_obj.saveState()
    # Footer
    canvas_obj.setFont('Helvetica', 8)
    canvas_obj.setFillColor(LIGHT_TEXT)
    canvas_obj.drawCentredString(
        PAGE_WIDTH / 2, 0.4 * inch,
        f"The Crochet Finisher™ — The Anti-WIP Project System  |  Page {doc.page}"
    )
    # Decorative line
    canvas_obj.setStrokeColor(SOFT_LAVENDER)
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(MARGIN, 0.6 * inch, PAGE_WIDTH - MARGIN, 0.6 * inch)
    canvas_obj.restoreState()


def add_cover_page(canvas_obj, doc):
    """Cover page - no header/footer."""
    pass


def build_toc_section(styles):
    """Build the Table of Contents pages."""
    elements = []
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("TABLE OF CONTENTS", styles['EbookTitle']))
    elements.append(Spacer(1, 10))

    # Decorative line
    toc_line = Table([['']], colWidths=[4*inch], rowHeights=[2])
    toc_line.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), GOLD),
    ]))
    elements.append(toc_line)
    elements.append(Spacer(1, 20))

    chapters = [
        ("Introduction", "Why You Have 12 Unfinished Projects (And Why It's Not Your Fault)"),
        ("Chapter 1", "The WIP Trap — Understanding Why You Can't Stop Starting"),
        ("Chapter 2", "The Finisher Mindset — Rewiring How You Think About Projects"),
        ("Chapter 3", "The WIP Audit — Taking Honest Stock of Your Unfinished Projects"),
        ("Chapter 4", "The WIP Limit Rule — Your Most Powerful Finishing Tool"),
        ("Chapter 5", "The Priority Matrix — Deciding What to Finish First"),
        ("Chapter 6", "The Visual Progress Tracker — Making Finishing Addictive"),
        ("Chapter 7", "The Daily Stitch Habit — Small Sessions That Actually Add Up"),
        ("Chapter 8", "The Boring Middle Survival Kit — Strategies for When You Want to Quit"),
        ("Chapter 9", "The Finish Line Ritual — Celebrating Every Completed Project"),
        ("Chapter 10", "The Yarn Stash Diet — Using What You Have Before Buying More"),
        ("Chapter 11", "The Gift Project Countdown — Never Panic-Crochet a Birthday Gift Again"),
        ("Chapter 12", "The Seasonal Sprint System — Themed Finishing Challenges"),
        ("Chapter 13", "The Pattern Queue — Planning Future Projects Without Derailing"),
        ("Chapter 14", "The Frog Pile — When Quitting IS the Right Answer"),
        ("Chapter 15", "Tracking Your Finisher Stats — Seeing How Far You've Come"),
        ("Chapter 16", "Building Your Crochet Routine — Putting the Whole System Together"),
        ("Conclusion", "You Are a Finisher Now"),
        ("Bonus", "The Crochet Finisher™ Printable Toolkit (10 Worksheets)"),
    ]

    for prefix, title in chapters:
        if prefix in ("Introduction", "Conclusion", "Bonus"):
            text = f"<b>{prefix}:</b>  {title}"
        else:
            text = f"<b>{prefix}:</b>  {title}"
        elements.append(Paragraph(text, styles['TOCChapter']))
        elements.append(Spacer(1, 2))

    elements.append(PageBreak())
    return elements


def build_introduction(styles, img1_path, img2_path):
    """Build the full Introduction chapter."""
    elements = []

    # Chapter header
    elements.append(Paragraph("INTRODUCTION", styles['ChapterSubtitle']))
    elements.append(Paragraph(
        "Why You Have 12 Unfinished Projects<br/>(And Why It's Not Your Fault)",
        styles['ChapterTitle']
    ))
    elements.append(Spacer(1, 5))

    # Decorative divider
    div = Table([['']], colWidths=[3*inch], rowHeights=[2])
    div.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), GOLD)]))
    elements.append(div)
    elements.append(Spacer(1, 15))

    # Opening quote
    elements.append(Paragraph(
        '"The guilt isn\'t in the yarn. It\'s in the system you never had."',
        styles['Quote']
    ))
    elements.append(Spacer(1, 15))

    # Opening hook
    body = styles['BodyText']
    elements.append(Paragraph(
        "Be honest with me for a moment.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "How many unfinished crochet projects are sitting in your home right now? Not the ones "
        "tucked neatly in a project bag with the pattern clipped inside. I'm talking about the "
        "<i>other</i> ones. The blanket that's been \"almost done\" since last winter. The amigurumi "
        "that's missing one arm and both eyes. The baby gift for a child who is now walking. "
        "The scarf you started in October, abandoned in November, and haven't touched since.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Five? Eight? Twelve?", body))
    elements.append(Paragraph("Maybe you've lost count.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "And here's the part that stings — every single time you walk past that project bag, "
        "open that closet, or scroll past someone else's gorgeous finished object on Instagram, "
        "you feel it. That quiet, nagging voice:", body))
    elements.append(Paragraph(
        '<i>"Why can\'t I just finish things?"</i>', styles['Quote']))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "You've tried before. You've told yourself \"this time will be different.\" You've bought "
        "new hooks, reorganized your yarn, downloaded free planners, pinned motivational quotes. "
        "And for a day or two, maybe a week, the energy was there. But then life got busy, a new "
        "pattern caught your eye, and suddenly you're casting on something fresh while yesterday's "
        "project grows cold in the corner.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Sound familiar?", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "If it does, I want you to hear something that might change everything:", body))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "<b>You do not have a discipline problem. You have a system problem.</b>",
        styles['ActionStep']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "And this guide is the system you've been missing.", body))

    return elements


def build_intro_section2(styles, img1_path):
    """Build intro section 2 - the guilt epidemic."""
    elements = []
    body = styles['BodyText']

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "The Universal Crocheter's Guilt: Why WIP Hoarding Is an Epidemic",
        styles['SectionHead']))
    elements.append(Spacer(1, 8))

    elements.append(Paragraph(
        "Let's get one thing straight: you are not the only crocheter with a pile of unfinished "
        "projects. You are not uniquely undisciplined. You are not \"bad at crochet.\" You are not lazy.",
        body))
    elements.append(Paragraph("<b>You are normal.</b>", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "The crochet community has even developed its own vocabulary for this phenomenon. WIPs — "
        "Works in Progress. UFOs — Unfinished Objects. The \"Frog Pile\" — projects ripped apart and "
        "never restarted. These aren't niche terms used by a handful of disorganized crafters. "
        "These are <i>universal</i> experiences shared by millions of people who love this craft.",
        body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "Go to any crochet Facebook group, any Reddit thread, any Instagram hashtag, and you'll "
        "find the same confession repeated thousands of times:", body))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        '<i>"I have 15 WIPs and zero willpower."</i>', styles['BulletText']))
    elements.append(Paragraph(
        '<i>"My husband found a bag of yarn in the closet that I forgot existed. '
        'It had a half-finished hat from 2019."</i>', styles['BulletText']))
    elements.append(Paragraph(
        '<i>"I bought yarn for a blanket, started it, got bored at row 30, and now I\'m making '
        'a completely different blanket with different yarn."</i>', styles['BulletText']))
    elements.append(Spacer(1, 8))

    # Statistics box
    elements.append(Paragraph("The Numbers Tell the Story", styles['SubSection']))
    stats_data = [
        ['Metric', 'Finding'],
        ['Average WIPs per crocheter', '5 to 15 unfinished projects'],
        ['Project completion rate', 'Only 30-40% get finished'],
        ['Most common abandonment point', '25% to 40% completion (the "boring middle")'],
        ['#1 reason for abandonment', '"I got excited about something else"'],
    ]
    stats_table = Table(stats_data, colWidths=[2.5*inch, 4*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BACKGROUND', (0, 1), (-1, 1), VERY_LIGHT_LAV),
        ('BACKGROUND', (0, 3), (-1, 3), VERY_LIGHT_LAV),
        ('GRID', (0, 0), (-1, -1), 0.5, SOFT_LAVENDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 12))

    # Guilt cycle
    elements.append(Paragraph("The Guilt Cycle", styles['SubSection']))
    elements.append(Paragraph(
        "Every unfinished project doesn't just sit there passively. It actively drains your creative "
        "energy. It becomes a tiny voice in the back of your mind saying, \"You should be working on "
        "<i>that</i> instead.\" And when you have five, ten, fifteen of those voices all whispering "
        "at once, the noise becomes paralyzing.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "So what do you do? You start something new. Because starting something new feels clean. "
        "It feels exciting. It feels like a fresh start without all that accumulated baggage. "
        "But of course, it just adds another voice to the chorus.", body))
    elements.append(Spacer(1, 8))

    # Guilt cycle diagram as table
    cycle_data = [
        ['THE GUILT CYCLE'],
        ['Start → Excitement → Slow Progress → Boredom → Guilt → New Project → REPEAT'],
    ]
    cycle_table = Table(cycle_data, colWidths=[6*inch])
    cycle_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DEEP_PLUM),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, 1), VERY_LIGHT_LAV),
        ('TEXTCOLOR', (0, 1), (-1, 1), DEEP_PLUM),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('BOX', (0, 0), (-1, -1), 2, DEEP_PLUM),
    ]))
    elements.append(cycle_table)
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(
        "You've been running this loop for months. Maybe years. And every lap makes the guilt heavier, "
        "the project pile taller, and the belief that \"I'm just not a finisher\" feel more permanent.",
        body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "But here's what I need you to understand: <b>the cycle isn't the result of a character flaw. "
        "It's the result of a missing structure.</b> And structures can be built. That's exactly what "
        "we're here to do.", body))

    # Image 1
    if os.path.exists(img1_path):
        elements.append(Spacer(1, 15))
        elements.append(Image(img1_path, width=5.5*inch, height=3.7*inch))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph(
            "<i>Your intentional craft space awaits — calm, organized, and focused on finishing.</i>",
            styles['Quote']))

    return elements


def build_intro_section3(styles):
    """Why traditional planners fail."""
    elements = []
    body = styles['BodyText']

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "Why Traditional Planners Fail Crocheters", styles['SectionHead']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "\"But wait,\" you might be thinking. \"I've tried planners before. I've downloaded the free "
        "PDFs, I've printed the worksheets, I've bought the cute spiral-bound craft journals. "
        "They didn't work.\"", body))
    elements.append(Paragraph("I believe you. And here's why:", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "<b>Most crochet planners are designed to help you organize your starting — not your finishing.</b>",
        styles['ActionStep']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "Think about what a typical crochet planner contains: space to log new project ideas, "
        "pattern wish lists, yarn shopping lists, project planning pages, hook size charts, "
        "space for dozens of project entries. Notice the emphasis? It's all about <i>more</i>. "
        "More ideas. More plans. More projects. More yarn.", body))
    elements.append(Spacer(1, 6))

    # The Planner Paradox
    elements.append(Paragraph("The Planner Paradox", styles['SubSection']))
    elements.append(Paragraph(
        "Here's the cruel irony: the act of filling out a traditional crochet planner <i>feels</i> "
        "productive. You're writing things down! You're organizing! Your brain rewards you with a "
        "little hit of dopamine for all that tidy structure. But that dopamine hit comes from the "
        "<i>planning</i>, not the <i>doing</i>.", body))
    elements.append(Spacer(1, 8))

    # Comparison table
    elements.append(Paragraph("What's Actually Missing", styles['SubSection']))
    comp_data = [
        ['Traditional Planners Offer', 'A Finishing System Needs'],
        ['Space to list new project ideas', 'A hard limit on active projects'],
        ['Pattern wish lists', 'A priority ranking for current WIPs'],
        ['Yarn inventory (what to buy)', 'Yarn stash diet (what to use)'],
        ['Project start pages', 'Progress tracking with visual bars'],
        ['Blank pages for "someday"', 'Accountability prompts for today'],
        ['Inspiration boards', 'Completion celebrations'],
        ['No structure for saying "no"', 'A framework for intentional quitting'],
    ]
    comp_table = Table(comp_data, colWidths=[3.2*inch, 3.2*inch])
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BACKGROUND', (0, 2), (0, 2), VERY_LIGHT_LAV),
        ('BACKGROUND', (0, 4), (0, 4), VERY_LIGHT_LAV),
        ('BACKGROUND', (0, 6), (0, 6), VERY_LIGHT_LAV),
        ('BACKGROUND', (1, 1), (1, 1), VERY_LIGHT_LAV),
        ('BACKGROUND', (1, 3), (1, 3), VERY_LIGHT_LAV),
        ('BACKGROUND', (1, 5), (1, 5), VERY_LIGHT_LAV),
        ('BACKGROUND', (1, 7), (1, 7), VERY_LIGHT_LAV),
        ('GRID', (0, 0), (-1, -1), 0.5, SOFT_LAVENDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(comp_table)
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "See the difference? One system is oriented toward possibility. The other is oriented "
        "toward completion. You don't need more possibility. You have plenty. What you need is "
        "a bridge between \"I started this\" and \"I finished this.\"", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "<b>The Crochet Finisher™ is that bridge.</b>", body))

    return elements


def build_intro_section4(styles, img2_path):
    """Psychology and system introduction."""
    elements = []
    body = styles['BodyText']

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "The Hidden Psychology Behind Why We Abandon Projects", styles['SectionHead']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "If we're going to solve this problem permanently, we need to understand what's actually "
        "happening in your brain when you abandon a project. This isn't about willpower. "
        "It's about neuroscience.", body))

    # Dopamine
    elements.append(Paragraph("The Dopamine Drop", styles['SubSection']))
    elements.append(Paragraph(
        "Your brain produces dopamine — the \"feel good\" neurotransmitter — in response to "
        "<i>anticipation of reward</i>, not just the reward itself. When you discover a new pattern, "
        "choose the perfect yarn, cast on those first few chains — your brain is flooding with "
        "dopamine. Everything feels exciting, full of potential.", body))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        "But dopamine is produced by <b>novelty and anticipation</b>. Once the project becomes "
        "familiar, once the pattern becomes repetitive — the dopamine drops. This usually happens "
        "between 20% and 40% into a project. Your brain, desperate to recapture that high, starts "
        "looking for the next new thing.", body))

    # Effort-Reward
    elements.append(Paragraph("The Effort-Reward Mismatch", styles['SubSection']))
    effort_data = [
        ['Project Stage', 'Effort Level', 'Excitement Level', 'Result'],
        ['Beginning (0-20%)', 'Low', 'HIGH', 'Feels great!'],
        ['Middle (20-70%)', 'Moderate-High', 'LOW', 'Feels pointless'],
        ['Near End (70-100%)', 'High total', 'HIGH again', 'Feels urgent & exciting'],
    ]
    effort_table = Table(effort_data, colWidths=[1.8*inch, 1.4*inch, 1.6*inch, 1.8*inch])
    effort_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BACKGROUND', (0, 2), (-1, 2), HexColor('#FFE8E8')),
        ('GRID', (0, 0), (-1, -1), 0.5, SOFT_LAVENDER),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(effort_table)
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "This is why the vast middle zone is a psychological desert. Most crocheters don't abandon "
        "projects at the beginning (too exciting) or at the end (too close to stop). They abandon "
        "them in the middle, where effort feels high and reward feels invisible.", body))

    # Identity Loop
    elements.append(Paragraph("The Identity Loop", styles['SubSection']))
    elements.append(Paragraph(
        "Every time you start a project and don't finish it, a tiny part of your brain files "
        "that as evidence. Evidence that you're \"not a finisher.\" Over time, these micro-conclusions "
        "harden into an identity belief: <b>\"I'm someone who starts things but doesn't finish them.\"</b>",
        body))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        "And once that belief is in place, it becomes self-fulfilling. Why push through if you "
        "\"already know\" you'll abandon it? This is the deepest trap — and the one The Crochet "
        "Finisher™ is specifically designed to break. Because systems change behavior, and changed "
        "behavior changes identity.", body))

    # 5 Pillars
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "What The Crochet Finisher™ System Is (And What You'll Achieve)", styles['SectionHead']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "The Crochet Finisher™ is not another planner. It's a <b>completion system</b> — a structured "
        "framework designed from the ground up to help you finish crochet projects consistently, "
        "enjoyably, and without burnout. It's built on five core pillars:", body))

    # Image 2 - Five Pillars infographic
    if os.path.exists(img2_path):
        elements.append(Spacer(1, 12))
        elements.append(Image(img2_path, width=6*inch, height=4.5*inch))
        elements.append(Spacer(1, 8))

    # Pillars described
    pillars_desc = [
        ("Pillar 1: The WIP Limit",
         "A simple rule borrowed from Kanban: set a maximum number of active projects. "
         "You cannot start new until you finish one. This transforms finishing into the "
         "gateway to new projects."),
        ("Pillar 2: Visual Progress Tracking",
         "Color-in progress bars that make every session feel like visible advancement. "
         "Your brain gets a micro-reward every time you pick up your hook."),
        ("Pillar 3: Accountability Prompts",
         "Built-in weekly reviews, monthly celebrations, and daily logging that keep "
         "your projects top-of-mind and prevent the slow drift into abandonment."),
        ("Pillar 4: Strategic Planning",
         "Planning tools designed for finishing — priority rankings, capped queues, "
         "stash diets, and intentional review cycles. Planning in service of completion."),
        ("Pillar 5: Identity Reinforcement",
         "Celebrations, milestones, pledges, and rituals designed to build your identity "
         "as a Finisher. Lasting change comes from believing you are the kind of person "
         "who completes what they start."),
    ]
    for title, desc in pillars_desc:
        elements.append(Paragraph(f"<b>{title}</b>", body))
        elements.append(Paragraph(desc, styles['BulletText']))
        elements.append(Spacer(1, 4))

    return elements


def build_intro_closing(styles):
    """Build the introduction closing section."""
    elements = []
    body = styles['BodyText']

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "What You'll Be Able to Do by the End of This Guide", styles['SectionHead']))
    elements.append(Spacer(1, 8))

    outcomes = [
        "<b>You have exactly 3 active projects.</b> Not 12. Not \"I lost count.\" Three. "
        "You know exactly what they are and how close each one is to being done.",
        "<b>You pick up your hook with intention.</b> No more staring at a pile wondering "
        "what to work on. Decision made in 10 seconds.",
        "<b>You finish things regularly.</b> Not once in a blue moon. Consistently — one "
        "every couple of weeks — because your system makes completion the natural outcome.",
        "<b>You still get excited about new patterns.</b> But instead of immediately casting on, "
        "you add them to your Queue and look forward to starting them after you finish something.",
        "<b>You celebrate your finished objects with genuine pride.</b> The guilt? Gone.",
        "<b>You call yourself a Finisher.</b> And you mean it.",
    ]
    for outcome in outcomes:
        elements.append(Paragraph(f"• {outcome}", styles['BulletText']))
        elements.append(Spacer(1, 4))

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Key Takeaways from This Introduction", styles['SectionHead']))
    takeaways = [
        "You are not alone — the average crocheter has 5-15 unfinished projects.",
        "Traditional planners make the problem worse by encouraging more starting without finishing structure.",
        "The psychology of abandonment involves dopamine drops, effort-reward mismatches, and identity beliefs.",
        "The Crochet Finisher™ is built on 5 pillars: WIP Limits, Visual Progress, Accountability, Strategic Planning, and Identity.",
        "By the end of this guide, you'll have a working system that produces finished objects consistently.",
    ]
    for t in takeaways:
        elements.append(Paragraph(f"✓  {t}", styles['BulletText']))
        elements.append(Spacer(1, 3))

    # Action step
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("YOUR FIRST ACTION STEP", styles['SubSection']))
    elements.append(Paragraph(
        "Before you turn to Chapter 1, count your current WIPs. Every unfinished crochet project "
        "you currently have — in bags, baskets, closets, the car, your mom's house. Count them all. "
        "Write that number down. This is your \"Before\" number. We'll come back to it in Chapter 3.",
        styles['ActionStep']))

    # Teaser
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "<i>Coming up next: In Chapter 1, we'll dissect exactly why your brain can't stop starting "
        "new projects — the \"Shiny Skein Syndrome,\" the three critical moments where projects die, "
        "and your personal WIP pattern type. Understanding the trap is the first step to escaping it.</i>",
        body))

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        '"You don\'t need more motivation. You don\'t need more willpower. '
        'You need a system that makes finishing the path of least resistance."',
        styles['Quote']))
    elements.append(Paragraph(
        "— The Crochet Finisher™", styles['Quote']))

    elements.append(PageBreak())
    return elements


def build_chapter_placeholder(styles, chapter_num, title, subtitle, key_points, takeaway):
    """Build a chapter with structured content from TOC details."""
    elements = []
    body = styles['BodyText']

    elements.append(Paragraph(f"CHAPTER {chapter_num}", styles['ChapterSubtitle']))
    elements.append(Paragraph(title, styles['ChapterTitle']))
    elements.append(Spacer(1, 5))

    # Decorative divider
    div = Table([['']], colWidths=[3*inch], rowHeights=[2])
    div.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), GOLD)]))
    elements.append(div)
    elements.append(Spacer(1, 12))

    if subtitle:
        elements.append(Paragraph(f"<i>{subtitle}</i>", styles['Quote']))
        elements.append(Spacer(1, 12))

    # Key points as content sections
    for i, point in enumerate(key_points):
        elements.append(Paragraph(point['heading'], styles['SectionHead']))
        elements.append(Spacer(1, 6))
        for para in point['content']:
            elements.append(Paragraph(para, body))
            elements.append(Spacer(1, 4))
        elements.append(Spacer(1, 8))

    # Takeaway box
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("KEY TAKEAWAY", styles['SubSection']))
    elements.append(Paragraph(takeaway, styles['ActionStep']))
    elements.append(PageBreak())
    return elements


def get_all_chapters_data():
    """Return structured data for all 16 chapters."""
    chapters = [
        {
            "num": 1, "title": "The WIP Trap",
            "subtitle": "Understanding Why You Can't Stop Starting",
            "key_points": [
                {"heading": "The 'Shiny Skein Syndrome'",
                 "content": [
                    "Every crocheter knows this feeling: you're scrolling Instagram, Pinterest, or Ravelry, and suddenly you see it — the perfect pattern. The colors, the texture, the finished look. Your brain lights up. You can already feel that yarn between your fingers.",
                    "This is Shiny Skein Syndrome — the neurological response to new creative possibilities. It's not weakness; it's how human brains are wired. We're attracted to novelty because, evolutionarily, novel resources meant survival advantages. Your brain doesn't know the difference between a new food source and a new crochet pattern.",
                    "The problem isn't that you feel this pull. The problem is that you have no system to manage it. Without a WIP Limit or a Pattern Queue, every shiny new idea has a direct path from 'ooh, pretty' to 'casting on right now.' The Crochet Finisher gives you a holding space for excitement without immediate action.",
                 ]},
                {"heading": "The Three Stages Where Projects Die",
                 "content": [
                    "<b>Stage 1: The Complexity Cliff (rows 10-30).</b> This is where you discover the pattern is harder than expected, requires more concentration than you wanted, or the stitch count feels tedious. Projects die here when the gap between expectation and reality hits.",
                    "<b>Stage 2: The Boring Middle (25%-60% complete).</b> The excitement of beginning has worn off. The end is nowhere in sight. Every row feels identical. This is where most projects go to die — stuffed in a bag 'for later' that never comes.",
                    "<b>Stage 3: The Final Push Resistance (75%-90% complete).</b> Surprisingly, many projects stall right near the end. Why? Because finishing means assembly, weaving in ends, blocking — the tedious 'non-crochet' parts. Or because finishing means it has to be 'good enough' to show the world.",
                 ]},
                {"heading": "How Social Media Feeds the Cycle",
                 "content": [
                    "Instagram and TikTok show you a constant stream of finished objects — other people's FOs, gorgeous and complete. This creates a distorted reality where everyone else seems to finish things effortlessly while you struggle.",
                    "What you don't see: their abandoned WIPs, their three-month gaps between starting and finishing, their frog piles. Social media shows you the highlight reel, and your brain compares it to your behind-the-scenes footage. The result? More guilt, more 'fresh start' energy, more new projects.",
                 ]},
                {"heading": "Your Personal WIP Pattern Type",
                 "content": [
                    "<b>The Starter:</b> You love beginnings. The first 20% is magic. You have many projects barely started and few that are past halfway. Your fix: strict WIP Limits and the One-In-One-Out rule.",
                    "<b>The Staller:</b> You get halfway, then freeze. Multiple projects sit at 30-50% completion. Your fix: Visual Progress Tracking and the Boring Middle Survival Kit.",
                    "<b>The Switcher:</b> You rotate between projects endlessly without finishing any. All your WIPs have some progress but none are close to done. Your fix: The Priority Matrix and focused Sprint challenges.",
                 ]},
            ],
            "takeaway": "You're not broken — you're running a pattern. Identify your WIP type (Starter, Staller, or Switcher) and you'll know exactly which tools in this system will serve you most.",
        },
        {
            "num": 2, "title": "The Finisher Mindset",
            "subtitle": "Rewiring How You Think About Projects",
            "key_points": [
                {"heading": "The Identity Shift: Calling Yourself a Finisher",
                 "content": [
                    "Research in behavioral psychology shows that identity-based habits are far more durable than goal-based habits. Instead of 'I want to finish this blanket,' the shift is 'I am a person who finishes things.' This subtle reframe changes how you make micro-decisions throughout the day.",
                    "Every time you sit down and stitch even 4 rows on a current WIP instead of casting on something new, you're casting a vote for the identity of 'Finisher.' Those votes accumulate. Within weeks, the identity solidifies — and once it does, the right behaviors become natural rather than forced.",
                 ]},
                {"heading": "Reframing the Boring Middle",
                 "content": [
                    "The middle of a project isn't boring — it's where the magic is actually happening. It's where raw yarn transforms into something real. The trick is shifting your attention from 'how far until I'm done' to 'look what I'm creating right now.'",
                    "Practical reframe: instead of counting how many rows are left (which can feel overwhelming), celebrate how many rows you've completed. Or focus on the meditative, rhythmic quality of repetitive stitches as a form of mindfulness practice.",
                 ]},
                {"heading": "The 'Done Wall' Concept",
                 "content": [
                    "Create a physical or digital space where you display images of your finished objects. A gallery wall, a photo album on your phone, a Pinterest board of YOUR work. This visual evidence of completion builds the Finisher identity faster than any affirmation.",
                    "Every time you feel the pull to start something new, glance at your Done Wall. Let it remind you: 'I finish things. That's who I am. I've done it before and I'll do it again.' The evidence is right there.",
                 ]},
                {"heading": "Setting Your Personal Finisher Intention",
                 "content": [
                    "Ask yourself: what does finishing projects actually give you? Is it pride? Gifts for loved ones? Extra income from selling? A sense of calm? Less clutter? Define YOUR personal 'why' for finishing — this becomes the fuel for the system.",
                    "Write a one-sentence Finisher Intention: 'I finish my crochet projects because _____.' Keep it visible. This isn't fluffy motivation — it's a concrete anchor for when the Shiny Skein Syndrome strikes.",
                 ]},
            ],
            "takeaway": "Adopt the identity of 'Finisher' first, and the behaviors follow. Build your Done Wall, set your Finisher Intention, and start casting votes for the person you're becoming.",
        },
    ]
    return chapters


def get_chapters_3_to_8():
    """Chapters 3-8 data."""
    return [
        {
            "num": 3, "title": "The WIP Audit",
            "subtitle": "Taking Honest Stock of Your Unfinished Projects",
            "key_points": [
                {"heading": "The Full WIP Inventory Exercise",
                 "content": [
                    "Grab a notebook or print the WIP Audit Worksheet from the bonus section. Walk through your entire home — every closet, basket, bag, drawer, and car seat. List every single unfinished crochet project. Write the project name, the pattern source, when you started it, and your honest estimate of percent complete.",
                    "Don't judge. Don't organize. Don't make decisions yet. Just document. This exercise typically takes 15-30 minutes, and most people are surprised by the total. The national average is 8-12 WIPs. Some have over 20. Whatever your number is, it's just data — not a verdict.",
                 ]},
                {"heading": "Categorizing Each WIP",
                 "content": [
                    "Now sort each project into one of four categories: <b>Almost Done</b> (75%+ complete), <b>Halfway</b> (25-75% complete), <b>Barely Started</b> (under 25%), or <b>Frogged & Forgotten</b> (you've lost the pattern, forgotten the stitch, or the yarn has tangled beyond rescue).",
                    "This categorization reveals where your energy should go first. Almost Done projects are quick wins that build momentum fast. Frogged & Forgotten projects are prime candidates for liberation.",
                 ]},
                {"heading": "The Honest Question: Do I Still Want to Finish This?",
                 "content": [
                    "For each project on your list, ask one brutally honest question: 'If I found this pattern today for the first time, would I start it?' If the answer is no — if your taste has changed, if the recipient no longer needs it, if you've outgrown the skill level — that project doesn't deserve your guilt.",
                    "This isn't about what you 'should' finish. It's about what you genuinely want to create. Permission to be honest here is the foundation of the entire system.",
                 ]},
                {"heading": "The Liberation Frog Pile",
                 "content": [
                    "Any project that fails the honest question goes into the Liberation Frog Pile. These are projects you officially, formally, permanently release. You can frog them for yarn reclamation, donate the partial work, or simply throw them away.",
                    "The key word is 'officially.' You're not abandoning them out of guilt. You're <i>choosing</i> to release them with intention. This act alone typically reduces a crocheter's WIP count by 30-50% — and the relief is immediate.",
                 ]},
            ],
            "takeaway": "You cannot fix what you cannot see. The WIP Audit transforms vague overwhelm into a concrete, manageable list. Most people reduce their active WIPs by 30-50% through the Liberation Frog Pile alone.",
        },
        {
            "num": 4, "title": "The WIP Limit Rule",
            "subtitle": "Your Most Powerful Finishing Tool",
            "key_points": [
                {"heading": "What a WIP Limit Is and Why It Works",
                 "content": [
                    "The WIP Limit is the single most powerful tool in the Crochet Finisher system. It's simple: you choose a maximum number of projects you're allowed to have 'active' at any one time, and you do not start a new project until you finish or frog an existing one.",
                    "This concept comes from Kanban — a productivity framework used by Toyota, software teams, and Fortune 500 companies. The principle: limiting work-in-progress dramatically increases throughput. Fewer active tasks = more completed tasks. It works for manufacturing, it works for software, and it works for crochet.",
                 ]},
                {"heading": "Choosing YOUR Ideal WIP Limit Number",
                 "content": [
                    "Your WIP Limit should be based on your available crochet time, the types of projects you do, and your personality. A good starting range for most crocheters is <b>2 to 4 active projects</b>.",
                    "If you crochet 15-30 minutes daily: WIP Limit of 2. If you crochet 1-2 hours daily: WIP Limit of 3. If you have large blocks of time and variety needs: WIP Limit of 4. Never more than 5 — research shows cognitive switching costs increase dramatically beyond that point.",
                 ]},
                {"heading": "The 'One In, One Out' Rule",
                 "content": [
                    "This is the enforcement mechanism: you can only cast on something new when you finish or officially frog something that's active. Want to start that gorgeous new pattern? Beautiful — finish your current scarf first. This makes finishing feel like unlocking a reward rather than a chore.",
                    "The magic of One In, One Out is that it flips the motivation structure. Instead of 'I should finish things' (obligation), it becomes 'I get to start something new once I finish this' (anticipation). Same behavior, completely different emotional experience.",
                 ]},
                {"heading": "Handling the Resistance and FOMO",
                 "content": [
                    "The first two weeks of implementing a WIP Limit are the hardest. You will see patterns you desperately want to start. You will feel constrained. This is normal. It's your brain's novelty-seeking system pushing back against the new structure.",
                    "Strategy: Use your Pattern Queue (Chapter 13) to capture every exciting idea without acting on it. Tell yourself: 'I'm not saying no. I'm saying not yet.' The excitement doesn't disappear — it just waits. And when you finally DO cast on that queued pattern? It feels even better because you earned it.",
                 ]},
            ],
            "takeaway": "Set your WIP Limit today. Write it down. Commit to One In, One Out. This single rule will do more for your project completion rate than any other change you could make.",
        },
        {
            "num": 5, "title": "The Priority Matrix",
            "subtitle": "Deciding What to Finish First",
            "key_points": [
                {"heading": "The Crochet Priority Matrix",
                 "content": [
                    "Once you've set your WIP Limit, you need to decide which projects make the cut. The Priority Matrix ranks your remaining WIPs on two axes: Deadline Urgency (does someone need this by a specific date?) and Personal Excitement (how much do you actually enjoy working on it?).",
                    "High Urgency + High Excitement = your #1 priority. High Urgency + Low Excitement = schedule in focused sprint sessions. Low Urgency + High Excitement = your 'fun' project for relaxation time. Low Urgency + Low Excitement = candidate for the Frog Pile.",
                 ]},
                {"heading": "Identifying Your 'Quick Win' Project",
                 "content": [
                    "Before diving into your ranked queue, identify one project that's closest to completion — ideally 75% or more done. This is your Quick Win. Finishing it first (even before addressing higher-priority items) builds immediate momentum and proves to yourself that the system works.",
                    "The psychological power of a Quick Win cannot be overstated. One completed project shifts your identity from 'struggling' to 'making progress.' It gives your Done Wall its first entry. It proves that finishing is possible — and that proof fuels everything that follows.",
                 ]},
                {"heading": "Managing Different Project Types",
                 "content": [
                    "Gift projects with real deadlines always get priority positioning — you cannot control when a birthday arrives. Personal projects get ranked by excitement level. Pattern-testing commitments get time-boxed (assign them specific completion dates just like gifts).",
                    "A balanced Active Queue often looks like: 1 deadline project + 1 exciting personal project + 1 simple/meditative project for low-energy days. This variety prevents boredom without exceeding your WIP Limit.",
                 ]},
                {"heading": "Creating Your Active Project Queue",
                 "content": [
                    "Using the printable tracker, write your top 2-4 projects (your WIP Limit number) in ranked order. These are your ACTIVE projects. Everything else goes to the Pattern Queue or the Liberation Pile. Active means you will work on these and only these until one is complete.",
                    "Post your Active Queue somewhere visible — next to your yarn, on the fridge, as your phone wallpaper. When you sit down to crochet, you don't think. You look at the list, pick the top item you have energy for, and stitch. Decision fatigue eliminated.",
                 ]},
            ],
            "takeaway": "Rank your WIPs using Urgency × Excitement. Identify one Quick Win. Create your Active Queue of 2-4 projects. Post it where you can see it every time you sit down to crochet.",
        },
        {
            "num": 6, "title": "The Visual Progress Tracker",
            "subtitle": "Making Finishing Addictive",
            "key_points": [
                {"heading": "Setting Up Your Visual Progress Bars",
                 "content": [
                    "Print the Active Project Tracker from your bonus toolkit. For each of your active projects, you'll see a progress bar divided into 10 segments. Each segment represents 10% of the project. As you complete each 10% milestone, you color in the next segment with a marker or colored pencil.",
                    "Why bars instead of checkboxes? Because a growing bar creates a visual narrative of momentum. You can see at a glance that you're 60% done, not just that you 'worked on it today.' The bar tells a story of progress over time — and your brain loves stories.",
                 ]},
                {"heading": "Breaking Any Project into 10 Segments",
                 "content": [
                    "For projects with a known row count: simply divide total rows by 10. A 200-row blanket has milestones every 20 rows. For projects without clear row counts (amigurumi, freeform), estimate based on parts: head = 20%, body = 30%, limbs = 30%, assembly = 20%.",
                    "It doesn't need to be mathematically perfect. The goal is visible progress markers, not engineering precision. Even a rough 10-segment breakdown transforms an amorphous 'work on it' into concrete milestones you can celebrate.",
                 ]},
                {"heading": "The Psychology of Visible Progress",
                 "content": [
                    "Research on the 'goal gradient effect' shows that motivation increases as you get closer to a visible goal. The progress bar leverages this — once you're past 50%, your brain starts accelerating because the finish line becomes visible and concrete.",
                    "Coloring in a segment also creates what psychologists call a 'completion bias' — once you've started filling something in, your brain develops a slight compulsion to complete it. An empty bar feels unfinished. A half-filled bar pulls you toward completion.",
                 ]},
                {"heading": "The 2-Minute End-of-Session Ritual",
                 "content": [
                    "At the end of every crochet session, take 2 minutes: update your progress bar (color in if you've hit a milestone), log your session in the Daily Stitch Log, and glance at how far you've come overall. This micro-ritual anchors the habit and ensures progress is always visible.",
                    "This ritual also serves as a transition — it closes the 'work' of tracking and allows you to appreciate what you've done today. Even 4 rows deserves acknowledgment. Consistency of effort, tracked visibly, is what produces finished objects.",
                 ]},
            ],
            "takeaway": "Print your progress bars, break each project into 10 segments, and color in your advancement after every session. Making progress visible is what makes finishing addictive.",
        },
        {
            "num": 7, "title": "The Daily Stitch Habit",
            "subtitle": "Small Sessions That Actually Add Up",
            "key_points": [
                {"heading": "The Myth of the Marathon Session",
                 "content": [
                    "Many crocheters believe they need large blocks of time — 2-3 hours — to make 'real' progress. So they wait. They wait for the weekend, for vacation, for the kids to go to bed, for the perfect quiet evening. And while they wait, days pass with zero stitches.",
                    "The math tells a different story: 15 minutes of focused crochet typically produces 4-8 rows on a medium-weight project. That's 28-56 rows per week. A typical blanket needs 150-250 rows. At 15 minutes per day, you'd finish a blanket in 4-8 weeks. At 'waiting for marathon sessions'? It might never get done.",
                 ]},
                {"heading": "The '15-Minute Finisher' Method",
                 "content": [
                    "Commit to just 15 minutes of crochet per day. Not 15 minutes of planning, not 15 minutes of browsing patterns, not 15 minutes of organizing yarn. Fifteen minutes of actual hook-in-yarn stitching on your #1 active project.",
                    "Set a timer. When it goes off, you can stop — or keep going if you're in flow. Most people find that starting is the hard part; once they're 5 minutes in, they often continue for 30-45 minutes. The 15-minute commitment just eliminates the activation energy barrier.",
                 ]},
                {"heading": "Habit Stacking: Attach to Something You Already Do",
                 "content": [
                    "The most effective way to build a new habit is to attach it to an existing one. This is called 'habit stacking.' Formula: 'After I [EXISTING HABIT], I will crochet for 15 minutes.'",
                    "Examples: After I pour my morning coffee, I crochet for 15 minutes. After I start my evening show, I crochet during the first episode. After I put the kids to bed, I crochet in my reading chair. The existing habit becomes the trigger for the new one — no willpower required.",
                 ]},
                {"heading": "The Daily Stitch Log",
                 "content": [
                    "Use the printable Daily Stitch Log from your bonus toolkit. Each day, record: Did you crochet today? (Yes/No). How long? How many rows/rounds? Which project? That's it. Four data points, 30 seconds to fill in.",
                    "Over 30 days, this log shows you undeniable proof that small sessions produce real results. It also builds a streak — and once you have 7, 10, 14 days in a row, you won't want to break it. The streak becomes its own motivation.",
                 ]},
            ],
            "takeaway": "Commit to 15 minutes per day, stack it onto an existing habit, and log every session. Small daily consistency beats rare marathon sessions every single time.",
        },
        {
            "num": 8, "title": "The Boring Middle Survival Kit",
            "subtitle": "Strategies for When You Want to Quit",
            "key_points": [
                {"heading": "Why the Middle Feels Endless",
                 "content": [
                    "When you're 40% done with a project, you've invested significant effort but the end still feels impossibly far away. Your brain does a cost-benefit calculation: 'I've already done 80 rows and I still have 120 left? That's MORE than what I've already done!' This feels demoralizing.",
                    "Here's the math reframe: at 40%, you're actually closer to each 10% milestone than you were at the beginning. You're hitting milestones faster because you're more practiced with the stitch. And every completed segment on your progress bar is bringing the visible end closer. The middle FEELS longer than it IS.",
                 ]},
                {"heading": "The 'Countdown Flip' Technique",
                 "content": [
                    "Instead of tracking 'rows completed' (which shows how much you've done), switch to tracking 'rows remaining' (which shows how little is left). This simple psychological flip makes the number go DOWN instead of UP — and shrinking numbers feel like accelerating progress.",
                    "At row 80 of 200, 'rows completed' says '80' (feels like nothing). But 'rows remaining' says '120... 115... 110...' — that countdown creates urgency and momentum. Use both: progress bars for the big picture, countdown for daily motivation.",
                 ]},
                {"heading": "Pairing Strategies: Your Crochet Companions",
                 "content": [
                    "The boring middle becomes bearable — even enjoyable — when you pair your crochet with something engaging. Audiobooks, podcasts, TV series, music playlists. The key is choosing companions that you ONLY enjoy during crochet time.",
                    "Advanced strategy: assign a specific audiobook or podcast series to a specific project. 'I can only listen to this murder mystery while working on the blanket.' Now you're motivated to pick up the blanket not because of the blanket, but because of the story. Pair boring stitches with exciting narratives.",
                 ]},
                {"heading": "The Buddy System and Finish-Along Challenges",
                 "content": [
                    "Find one person — a friend, a partner, a social media connection — and commit to checking in weekly on your progress. The social accountability of 'someone is expecting to hear that I made progress' is incredibly powerful.",
                    "Online Finish-Along challenges (common on Instagram and in Facebook groups) create community accountability. Join one, post your progress photos, celebrate others' finishes. The social proof of seeing others finish while you're also finishing reinforces the Finisher identity for everyone involved.",
                 ]},
                {"heading": "The 2-Week Rule: Pausing vs. Abandoning",
                 "content": [
                    "Sometimes you need a break from a project. That's human. The 2-Week Rule gives you permission to pause — but with a boundary. You can set a project aside for up to 2 weeks without guilt. But after 2 weeks, you must make a decision: pick it back up, or move it to the Frog Pile.",
                    "This prevents the slow drift into 'I'll get back to it someday' that turns weeks into months into years. Two weeks is enough time to rest without losing the thread (literally and figuratively). It's a structured pause, not an open-ended abandonment.",
                 ]},
            ],
            "takeaway": "The middle is survivable with the right tools: Countdown Flip for motivation, pairing for enjoyment, buddies for accountability, and the 2-Week Rule for honest rest. You have permission to pause — but not to drift.",
        },
    ]


def get_chapters_9_to_16():
    """Chapters 9-16 data."""
    return [
        {
            "num": 9, "title": "The Finish Line Ritual",
            "subtitle": "Celebrating Every Completed Project",
            "key_points": [
                {"heading": "Why Celebration Matters: The Neuroscience",
                 "content": [
                    "When you celebrate a completion, your brain releases dopamine — the same chemical it releases when you start something new. By creating a deliberate celebration ritual, you're training your brain to associate FINISHING with the same pleasurable reward it currently associates with STARTING.",
                    "Over time, this reconditioning is profound. Your brain begins to anticipate the celebration, which increases motivation to reach the finish line. The finish becomes the new 'shiny object' — not because you forced it, but because you rewarded it consistently.",
                 ]},
                {"heading": "The FO Photo Ritual",
                 "content": [
                    "Every time you complete a project: 1) Find good lighting, 2) Photograph your finished object beautifully, 3) Log it in your FO Photo Gallery page with the date, total time invested, and a personal note about what you're proud of.",
                    "This creates a growing portfolio of evidence that you ARE a Finisher. When doubt creeps in, flip through your gallery. The visual proof is undeniable and builds identity faster than any affirmation.",
                 ]},
                {"heading": "Finisher Milestone Rewards",
                 "content": [
                    "Set treats for yourself at milestone completions: After 3 completed projects — treat yourself to a new skein of luxury yarn. After 5 completed projects — buy that pattern collection you've been eyeing. After 10 completed projects — invest in a new hook set or splurge on a craft organizer.",
                    "The rewards should be meaningful to YOU and tied to your craft. This gamification layer makes the Finisher system feel like a game you're winning — not a restriction you're enduring.",
                 ]},
                {"heading": "Sharing Your Win",
                 "content": [
                    "Post your finished object with pride. Use hashtags like #FinishedObject, #CrochetFO, #WIPtoFO, or create your own. Share what the project meant to you, how long it took, what you learned.",
                    "Sharing serves two purposes: it reinforces YOUR identity publicly (social commitment increases follow-through), and it inspires others in the community. Your finish might be the motivation someone else needs to pick up their stalled project today.",
                 ]},
            ],
            "takeaway": "Create a personal Finish Line Ritual — photo, log, celebrate — that makes your brain crave completion the same way it craves starting. Set milestone rewards. Share your wins publicly.",
        },
        {
            "num": 10, "title": "The Yarn Stash Diet",
            "subtitle": "Using What You Have Before Buying More",
            "key_points": [
                {"heading": "The Stash Audit",
                 "content": [
                    "Using the printable Yarn Inventory Tracker, catalog everything you own: brand, color, weight, fiber content, yardage estimate, and condition. Organize by weight for easy reference. Most crocheters are shocked to discover they own enough yarn for 10+ projects already sitting in their stash.",
                    "This audit serves two purposes: it reveals what you already have (eliminating 'I need to buy yarn for that' excuses), and it helps you match existing yarn to patterns in your queue — turning stash into active fuel for finishing, not just clutter.",
                 ]},
                {"heading": "The 'Stash Match' Exercise",
                 "content": [
                    "Go through your Pattern Queue and match each dream project to yarn you ALREADY OWN. You'll be surprised how many projects are possible without buying a single new skein. Mark these as 'stash-ready' in your queue — they get priority when your WIP Limit opens a slot.",
                    "Stash matching turns your existing yarn from 'hoarded clutter that makes me feel guilty' into 'resources waiting to become beautiful things.' Same yarn, completely different emotional relationship.",
                 ]},
                {"heading": "The 30-Day Stash Diet Challenge",
                 "content": [
                    "For 30 days, commit to buying zero new yarn. Not one skein. Use only what you have. Exceptions: if you genuinely need a specific color to complete an active project, you may buy ONLY that specific amount — no extras, no 'while I'm here...' purchases.",
                    "This challenge does two things: it breaks the purchasing habit that feeds WIP accumulation, and it proves that you already have everything you need to make beautiful things. Most participants report that after 30 days, the compulsion to buy has significantly decreased.",
                 ]},
                {"heading": "The Intentional Purchasing Framework",
                 "content": [
                    "After your 30-day diet, use this framework for all future purchases: 1) Is this for a specific, named project? 2) Is that project in my Active Queue or next in my Pattern Queue? 3) Have I confirmed I don't already own something that would work? If all three answers are yes — buy it. Otherwise, it's a 'someday' purchase that can wait.",
                    "This isn't about never buying yarn again (that would be joyless). It's about buying WITH PURPOSE instead of buying on impulse. Intentional purchasing = less stash guilt = less WIP accumulation = more finishing.",
                 ]},
            ],
            "takeaway": "Audit your stash, match yarn to patterns, do the 30-day diet, then buy intentionally going forward. Your existing stash is fuel for finishing — not clutter to feel guilty about.",
        },
        {
            "num": 11, "title": "The Gift Project Countdown",
            "subtitle": "Never Panic-Crochet a Birthday Gift Again",
            "key_points": [
                {"heading": "The Gift Calendar",
                 "content": [
                    "Open a calendar and mark every gift-giving occasion for the next 12 months: birthdays, holidays, baby showers, weddings, anniversaries, teacher gifts. Then assign each a project type and estimated time (e.g., 'Mom's birthday June 15 — crochet wrap — estimated 6 weeks').",
                    "Seeing all deadlines mapped out at once eliminates the 'surprise' panic. You know exactly what's coming and exactly how much time you have. No more discovering a birthday is next week and realizing you planned to crochet something that takes a month.",
                 ]},
                {"heading": "Reverse-Engineering Deadlines",
                 "content": [
                    "Use this formula: (Total estimated rows) ÷ (Your daily row average from the Daily Stitch Log) = Days needed. Add 7 days buffer. Count backwards from the deadline. That's your Start Date.",
                    "Example: Mom's shawl needs ~180 rows. You average 6 rows/day. 180 ÷ 6 = 30 days. Plus 7 buffer = 37 days. Deadline is June 15. Count back 37 days = start by May 9. Simple, stress-free, mathematical certainty.",
                 ]},
                {"heading": "The 'Buffer Week' Rule",
                 "content": [
                    "Always plan to finish a gift project ONE WEEK before the actual deadline. This buffer absorbs life's inevitable interruptions: sick days, busy weeks, yarn that runs out, gauge issues requiring a restart.",
                    "A one-week buffer also eliminates the frantic 'up until 2am the night before' energy that produces rushed, unsatisfying work. Your gift deserves your best effort — and your best effort doesn't happen under panic pressure.",
                 ]},
                {"heading": "The Gift Project Planner Printable",
                 "content": [
                    "For each gift project, fill out one planning page: Recipient name, occasion, deadline date, pattern chosen, yarn assigned, estimated time, calculated start date, and daily row goal. Then track progress with the mini progress bar on the same page.",
                    "Having everything on one page means you never lose track of a gift project's status. One glance tells you: am I on schedule? Do I need to increase my daily sessions? Is this project going to make it? No guesswork, no panic.",
                 ]},
            ],
            "takeaway": "Map all gift deadlines for 12 months, reverse-engineer start dates using your stitch rate, always build in a one-week buffer, and track each gift on its own planning page.",
        },
        {
            "num": 12, "title": "The Seasonal Sprint System",
            "subtitle": "Themed Finishing Challenges",
            "key_points": [
                {"heading": "What a Crochet Sprint Is",
                 "content": [
                    "A Crochet Sprint is a 4-6 week focused challenge where you commit to completing a specific finishing goal. Unlike vague 'I'll try to crochet more this month' intentions, a sprint has a defined start date, end date, specific goal, and daily tracking.",
                    "Sprints create urgency without permanence. You're not committing to a new lifestyle forever — you're committing to 4-6 weeks of focused effort. This feels manageable, even exciting. And when the sprint ends, you celebrate what you accomplished before deciding what comes next.",
                 ]},
                {"heading": "The Four Seasonal Sprints",
                 "content": [
                    "<b>Winter Warm-Up (January):</b> Fresh start energy after the holidays. Goal: finish 1 large project or 2-3 small ones. Perfect for blankets and cozy wearables left over from fall.",
                    "<b>Spring Refresh (April):</b> Clear the decks. Goal: audit, frog, and liberate. Focus on reducing your WIP count and refreshing your Active Queue with exciting new choices.",
                    "<b>Summer Stitchdown (July):</b> Lighter projects, portable work. Goal: finish quick projects — market bags, summer tops, amigurumi. Build momentum with fast wins.",
                    "<b>Fall Finish-a-Thon (October):</b> The big push before holiday gifting season. Goal: complete all gift projects before December panic sets in. Serious, focused, rewarding.",
                 ]},
                {"heading": "Choosing Your Sprint Goal",
                 "content": [
                    "Pick ONE clear goal per sprint: finish 1 large project (blanket, garment) OR complete 3 small projects (accessories, amigurumi, dishcloths). Don't try to do both. Sprints work because they're focused — splitting attention defeats the purpose.",
                    "Write your goal on the Sprint Tracker printable, tell one person about it (accountability), and commit to daily logging for the full 4-6 weeks. Public commitment + daily tracking + time boundary = high completion rate.",
                 ]},
                {"heading": "The Sprint Tracker",
                 "content": [
                    "Use the Seasonal Sprint Tracker printable: Week-by-week calendar with daily check-ins, a halfway celebration marker (at week 2-3), progress bar for the overall goal, and a finish-line reward you choose in advance.",
                    "The halfway celebration is crucial — it prevents the 'boring middle' of the sprint itself. At the midpoint, acknowledge your progress, adjust your pace if needed, and remind yourself of the reward waiting at the end.",
                 ]},
            ],
            "takeaway": "Run 4 seasonal sprints per year for focused finishing energy. Choose one clear goal per sprint, track daily, celebrate at the halfway point, and reward yourself at the finish line.",
        },
        {
            "num": 13, "title": "The Pattern Queue",
            "subtitle": "Planning Future Projects Without Derailing Current Ones",
            "key_points": [
                {"heading": "The 'Someday Queue' Printable",
                 "content": [
                    "The Someday Queue is a dedicated parking lot for every pattern idea that excites you. Instead of casting on immediately (breaking your WIP Limit) or trying to ignore the excitement (which doesn't work), you write it down with details: pattern name, source link, yarn ideas, estimated time.",
                    "The act of writing it down satisfies the brain's need to 'capture' the exciting idea. It's not lost. It's not forgotten. It's safely stored and waiting. This removes the urgency that drives impulse casting-on. The idea will still be there when you're ready.",
                 ]},
                {"heading": "Rating Queued Patterns",
                 "content": [
                    "Rate each pattern on three scales (1-5): Excitement (how much do you WANT to make this?), Feasibility (do you have the skills, yarn, and time?), and Yarn-on-Hand (can you start without buying anything?). Multiply the scores. Highest number = next in line.",
                    "This simple scoring system ensures that the projects you eventually start are ones you're genuinely excited about AND prepared for — reducing the chance of early abandonment. High feasibility + high excitement = high completion probability.",
                 ]},
                {"heading": "The Monthly Queue Review Ritual",
                 "content": [
                    "Once per month, during your Monthly Finisher Review (Chapter 16), spend 10 minutes with your Someday Queue. Re-rate patterns if your excitement has changed. Remove anything that no longer interests you. Identify what's next in line when a WIP Limit slot opens.",
                    "This monthly ritual keeps your queue fresh and intentional. Patterns that seemed exciting 3 months ago might feel 'meh' now — and that's great information. It means you would have abandoned it if you'd started it impulsively. The queue just saved you from another WIP.",
                 ]},
                {"heading": "Enjoying Planning as Its Own Reward",
                 "content": [
                    "Here's a secret: you can enjoy the PLANNING phase without acting on it. Browse patterns, save inspiration, imagine color combinations, sketch modifications — all of this is creatively satisfying and harms nothing.",
                    "Give yourself explicit permission to dream freely in your Someday Queue. The boundary isn't on imagination — it's on action. Dream wildly. Queue generously. But cast on only when your Active Queue has space. This satisfies both the planner brain and the finisher system.",
                 ]},
            ],
            "takeaway": "Capture every exciting pattern idea in your Someday Queue. Rate them. Review monthly. Enjoy planning as a reward in itself — then start only when your WIP Limit allows.",
        },
        {
            "num": 14, "title": "The Frog Pile",
            "subtitle": "When Quitting IS the Right Answer",
            "key_points": [
                {"heading": "The 5 Legitimate Reasons to Frog",
                 "content": [
                    "1) <b>You've outgrown the skill level</b> — it's too easy and boring, or too hard and frustrating. 2) <b>Your taste has changed</b> — you no longer like the color, pattern, or style. 3) <b>The recipient no longer needs it</b> — the baby grew, the relationship ended, the occasion passed.",
                    "4) <b>The yarn has issues</b> — it's splitty, scratchy, pills badly, or you've discovered an allergy. 5) <b>It brings you only guilt, not joy</b> — looking at it makes you feel bad rather than inspired. If any of these apply, frogging isn't failure. It's intelligent resource reallocation.",
                 ]},
                {"heading": "The 'Frog or Finish' Decision Framework",
                 "content": [
                    "Ask three questions: 1) If I saw this pattern today for the first time, would I choose to make it? 2) Am I continuing this because I WANT to, or because I feel I SHOULD? 3) Will I be genuinely proud and happy when it's done? If you answer 'no' to two or more, frog it. No guilt.",
                    "This framework removes emotion from the decision. It's not about 'giving up' — it's about honest assessment. A project you're forcing yourself to finish out of guilt will never bring you joy, even when it's done. That energy is better spent on something you'll love.",
                 ]},
                {"heading": "Reclaiming Yarn: A Fresh Start",
                 "content": [
                    "Frogging and reclaiming yarn isn't destruction — it's liberation. That yarn now has a second chance to become something you'll actually love and finish. Wind it into a fresh cake, let it rest (the kinks will relax), and match it to a new pattern from your Someday Queue.",
                    "Many crocheters find that reclaimed yarn carries an extra motivation: 'This yarn has been waiting. It deserves to become something beautiful this time.' The second life narrative is surprisingly powerful for completion motivation.",
                 ]},
                {"heading": "The Liberation Ceremony",
                 "content": [
                    "When you officially frog a project, do it with intention. Say (out loud or in your mind): 'I release this project with gratitude for what it taught me. I choose to give this yarn a new purpose.' Then frog it. Update your WIP Audit worksheet. Update your tracker.",
                    "It might sound silly, but this brief ritual prevents the guilt spiral. You're not 'failing' — you're making a conscious, adult decision about how to allocate your limited creative energy. That's not quitting. That's wisdom.",
                 ]},
            ],
            "takeaway": "Not every WIP deserves to be finished. Use the Frog or Finish framework, frog without guilt, reclaim the yarn for something better, and celebrate the liberation.",
        },
        {
            "num": 15, "title": "Tracking Your Finisher Stats",
            "subtitle": "Seeing How Far You've Come",
            "key_points": [
                {"heading": "The Year-in-Review Tracker",
                 "content": [
                    "At the end of each project, log it in your Year-in-Review Tracker: project name, date completed, date started, total days to complete, estimated hours invested, who it was for, and one word describing how you feel about it.",
                    "Over 12 months, this tracker becomes a powerful document. You can see patterns: which months are most productive, which project types you finish fastest, how your completion speed improves over time. Data removes doubt and replaces it with evidence.",
                 ]},
                {"heading": "Calculating Your Finish Rate",
                 "content": [
                    "Your Finish Rate = Projects Completed ÷ Projects Started (in any given period). Track this quarterly. When you start the system, your lifetime Finish Rate might be 20-30%. After one quarter with the Crochet Finisher, many users report rates of 60-80%.",
                    "Watching this number climb is deeply satisfying. It's objective proof that the system works. It's also a powerful motivator — once you hit 70%, you don't want to drop back down. The metric itself becomes a standard you maintain.",
                 ]},
                {"heading": "The FO Photo Gallery Page",
                 "content": [
                    "Print the FO Photo Gallery page from your toolkit. For each finished project, tape or glue a small photo, write the date, and add a brief note. This becomes your personal brag book — physical proof of every finished object.",
                    "Flip through it when you need motivation. Show it to people who ask about your crochet. Let it remind you that you're a Finisher with a growing portfolio of beautiful completed work. Identity reinforcement through evidence.",
                 ]},
                {"heading": "Setting Your Annual Finisher Goal",
                 "content": [
                    "Based on your first quarter data, set a realistic annual goal. If you finished 4 projects in Q1, aim for 15-18 for the year (accounting for learning curve improvement). Write it at the top of your Year-in-Review page. Check in quarterly.",
                    "Make the goal ambitious but achievable. The point isn't to pressure yourself — it's to have a north star. If you hit it, incredible. If you get close, still incredible. Any number above your 'Before' number from the Introduction is a win worth celebrating.",
                 ]},
            ],
            "takeaway": "Log every completion, calculate your Finish Rate quarterly, build your FO Photo Gallery, and set an annual goal. Data + visual evidence = unshakeable Finisher identity.",
        },
        {
            "num": 16, "title": "Building Your Crochet Routine",
            "subtitle": "Putting the Whole System Together",
            "key_points": [
                {"heading": "The Weekly Finisher Check-in (10 Minutes)",
                 "content": [
                    "Every Sunday (or whichever day works), spend 10 minutes: Review your progress bars — how much did each project advance? Update your Daily Stitch Log totals for the week. Check: are you on track for any deadlines? Adjust your priority for the coming week if needed.",
                    "This weekly rhythm prevents drift. Even if individual days feel small, the weekly view shows meaningful progress. It's also where you catch problems early: 'I haven't touched Project B in 5 days — I need to give it priority tomorrow.'",
                 ]},
                {"heading": "The Monthly Finisher Review (30 Minutes)",
                 "content": [
                    "Once per month, go deeper: Celebrate any FOs completed this month (add to gallery!). Update your Finish Rate calculation. Review your Pattern Queue — re-rate, remove stale items, identify what's next. Check your Gift Calendar for upcoming deadlines. Set your focus project for next month.",
                    "This is also when you decide if a stalled project needs the Frog or Finish framework. If something hasn't moved in 30 days, it deserves honest assessment. Monthly reviews keep the system clean and prevent WIP creep.",
                 ]},
                {"heading": "The Quarterly Sprint Launch",
                 "content": [
                    "Every 3 months, launch your Seasonal Sprint. Choose your goal, set up your Sprint Tracker, tell your accountability buddy, and commit. The quarterly cadence ensures you always have focused finishing energy — not just passive, drifting stitching.",
                    "Quarters also align with natural seasonal shifts in crochet: heavy blankets in winter, light accessories in summer, gifts in fall. Let the seasons guide your sprint themes and project choices.",
                 ]},
                {"heading": "The 'Restart Protocol' — Getting Back on Track",
                 "content": [
                    "Life happens. Vacations, illness, busy seasons, moves, new babies — there will be weeks where the system pauses. This is not failure. This is life. The Restart Protocol gets you back smoothly:",
                    "1) Forgive the gap — no guilt, no 'catching up.' 2) Do a mini WIP Audit — what's still active? What should be frogged? 3) Reset your progress bars from where you left off. 4) Commit to one 15-minute session today. Just one. That's your restart. Tomorrow you'll do it again.",
                 ]},
            ],
            "takeaway": "Build the rhythm: 10-minute weekly check-ins, 30-minute monthly reviews, quarterly sprints, and a Restart Protocol for life's interruptions. The system runs itself once the routine is established.",
        },
    ]


def build_conclusion(styles):
    """Build the Conclusion chapter."""
    elements = []
    body = styles['BodyText']

    elements.append(Paragraph("CONCLUSION", styles['ChapterSubtitle']))
    elements.append(Paragraph("You Are a Finisher Now", styles['ChapterTitle']))
    elements.append(Spacer(1, 5))
    div = Table([['']], colWidths=[3*inch], rowHeights=[2])
    div.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), GOLD)]))
    elements.append(div)
    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        "You made it. Not just to the end of this guide — but to the beginning of something entirely new.",
        body))
    elements.append(Spacer(1, 8))

    elements.append(Paragraph("Reflecting on Your Journey", styles['SectionHead']))
    elements.append(Paragraph(
        "Think back to where you started. The guilt. The overwhelm. The pile of unfinished "
        "projects whispering accusations every time you walked past them. The belief — conscious "
        "or not — that maybe you just weren't the kind of person who finishes things.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "Now think about what you have: A system. A structure. A set of tools designed specifically "
        "to carry you from 'I started this' to 'I finished this.' A WIP Limit that creates healthy "
        "boundaries. Progress bars that make every session visible. A routine that runs on autopilot. "
        "And most importantly — a new identity.", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "<b>You are a Finisher.</b>", body))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "Not because you'll never start something and set it aside. Not because you'll complete "
        "100% of everything you touch. But because you have a system that consistently moves yarn "
        "from 'work in progress' to 'finished object.' Because you make intentional choices about "
        "what deserves your time. Because you celebrate completion and release what no longer serves you.", body))

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("The Finisher Pledge", styles['SectionHead']))
    elements.append(Spacer(1, 6))

    pledge_data = [
        ['THE FINISHER PLEDGE'],
        ['I am a Finisher.'],
        ['I honor my active projects with consistent, intentional effort.'],
        ['I respect my WIP Limit because boundaries create freedom.'],
        ['I track my progress because what gets measured gets completed.'],
        ['I celebrate every finished object — no matter how small.'],
        ['I release what no longer serves me without guilt.'],
        ['I dream freely, plan joyfully, and finish proudly.'],
        [''],
        ['Signed: ________________  Date: ________'],
    ]
    pledge_table = Table(pledge_data, colWidths=[5.5*inch])
    pledge_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DEEP_PLUM),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 13),
        ('BACKGROUND', (0, 1), (-1, -1), VERY_LIGHT_LAV),
        ('TEXTCOLOR', (0, 1), (-1, -1), DEEP_PLUM),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 2, DEEP_PLUM),
    ]))
    elements.append(pledge_table)

    elements.append(Spacer(1, 15))
    elements.append(Paragraph("Your Next Steps", styles['SectionHead']))
    steps = [
        "1. Print the Bonus Toolkit (all 10 printables) — do this today.",
        "2. Complete the WIP Audit (Chapter 3) — set aside 30 minutes this week.",
        "3. Set your WIP Limit number and write it somewhere visible.",
        "4. Choose your Quick Win project and start working on it tomorrow.",
        "5. Set up your Weekly Check-in day/time in your phone calendar.",
        "6. Sign the Finisher Pledge and display it near your craft space.",
    ]
    for step in steps:
        elements.append(Paragraph(step, styles['BulletText']))
        elements.append(Spacer(1, 3))

    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        "Remember: progress over perfection. One finished project at a time. You don't need to "
        "implement everything today. Start with your WIP Audit and your WIP Limit. The rest will "
        "build naturally as you develop the routine.", body))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "Your yarn is waiting to become something beautiful. Not someday. Not eventually. Soon. "
        "Because you have the system now. And you are a Finisher.", body))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        '"Because your yarn deserves to become something beautiful — not sit in a bag forever."',
        styles['Quote']))
    elements.append(Paragraph("— The Crochet Finisher™", styles['Quote']))

    elements.append(PageBreak())
    return elements


def build_bonus_section(styles):
    """Build the Bonus Printable Toolkit section."""
    elements = []
    body = styles['BodyText']

    elements.append(Paragraph("BONUS SECTION", styles['ChapterSubtitle']))
    elements.append(Paragraph("The Crochet Finisher™ Printable Toolkit", styles['ChapterTitle']))
    elements.append(Spacer(1, 5))
    div = Table([['']], colWidths=[3*inch], rowHeights=[2])
    div.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), GOLD)]))
    elements.append(div)
    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        "Below are the 10 ready-to-print worksheets and trackers referenced throughout this guide. "
        "Print them, keep them near your yarn stash, and use them as the physical backbone of your "
        "Crochet Finisher system.", body))
    elements.append(Spacer(1, 12))

    printables = [
        ("Printable #1: The Complete WIP Audit Worksheet",
         "Full inventory page with columns for project name, pattern source, start date, "
         "percentage complete, and status decision (Finish / Frog / Pause). Use this in Chapter 3 "
         "to take stock of every unfinished project in your home."),
        ("Printable #2: The Active Project Tracker (Progress Bars)",
         "3-project tracker with visual color-in progress bars (10 segments each), plus fields for "
         "yarn details, hook size, pattern reference, and estimated completion date. This is your "
         "daily companion from Chapter 6."),
        ("Printable #3: The Daily Stitch Log",
         "30-day habit tracker with space for session length, rows/rounds completed, which project "
         "you worked on, and a streak counter. Track your consistency and watch the data prove that "
         "small sessions produce real results."),
        ("Printable #4: The Yarn Stash Inventory",
         "Organized by yarn weight with columns for brand, colorway, fiber content, estimated "
         "yardage remaining, condition, and 'assigned to' project. Your complete stash catalog."),
        ("Printable #5: The Gift Project Countdown Planner",
         "One page per gift project with recipient, occasion, deadline, pattern, yarn, calculated "
         "start date, daily row goal, and mini progress bar. Reverse-engineer every gift deadline."),
        ("Printable #6: The Pattern Queue (Someday List)",
         "Dream project parking lot with pattern name, source link, yarn requirements, estimated "
         "time, and the three-score rating system (Excitement × Feasibility × Yarn-on-Hand)."),
        ("Printable #7: The Monthly Finisher Review",
         "One-page monthly check-in template: completed FOs this month, updated WIP limit status, "
         "Pattern Queue review notes, upcoming deadlines, and next month's focus project."),
        ("Printable #8: The Seasonal Sprint Tracker",
         "6-week sprint calendar with daily check-in boxes, halfway celebration marker, overall "
         "progress bar, sprint goal statement, and pre-selected finish-line reward."),
        ("Printable #9: The FO Photo Gallery Log",
         "Scrapbook-style page with spaces to attach photos of finished projects, date completed, "
         "time invested, recipient (if gift), and a personal note about what you're proud of."),
        ("Printable #10: The Finisher Pledge Card",
         "Decorative commitment card with the full Finisher Pledge text, space for your signature "
         "and date, designed to be cut out and displayed near your crafting space."),
    ]

    for title, desc in printables:
        elements.append(Paragraph(title, styles['SubSection']))
        elements.append(Paragraph(desc, body))
        elements.append(Spacer(1, 8))

    elements.append(Spacer(1, 15))
    elements.append(Paragraph("How to Use This Toolkit", styles['SectionHead']))

    usage_data = [
        ['Phase', 'Chapters', 'Printables to Use'],
        ['Understand', '1-2', 'None (just read)'],
        ['Set Up', '3-5', '#1 WIP Audit, #2 Active Tracker'],
        ['Daily Practice', '6-9', '#2 Progress Bars, #3 Stitch Log'],
        ['Special Situations', '10-14', '#4 Stash, #5 Gift, #6 Queue'],
        ['Maintain', '15-16', '#7 Monthly Review, #8 Sprint, #9 Gallery'],
        ['Always', 'All', '#10 Finisher Pledge (display it!)'],
    ]
    usage_table = Table(usage_data, colWidths=[1.5*inch, 1.2*inch, 3.8*inch])
    usage_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BACKGROUND', (0, 2), (-1, 2), VERY_LIGHT_LAV),
        ('BACKGROUND', (0, 4), (-1, 4), VERY_LIGHT_LAV),
        ('BACKGROUND', (0, 6), (-1, 6), VERY_LIGHT_LAV),
        ('GRID', (0, 0), (-1, -1), 0.5, SOFT_LAVENDER),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(usage_table)

    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        '<b>Tip:</b> Print multiple copies of #2 (Active Project Tracker) and #3 (Daily Stitch Log) — '
        'you\'ll use fresh ones each month as you complete projects and start new cycles.', body))

    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        "Thank you for investing in yourself and your craft. Now go finish something beautiful.",
        styles['Quote']))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "— The Crochet Finisher™ Team", styles['Quote']))

    return elements


def main():
    """Build the complete ebook PDF."""
    print("Generating ebook assets...")

    # Generate images
    cover_path = create_cover_image()
    print(f"  Cover image: {cover_path}")

    img1_path = create_chapter_image_1()
    print(f"  Chapter image 1: {img1_path}")

    img2_path = create_five_pillars_infographic()
    print(f"  Five Pillars infographic: {img2_path}")

    # Get styles
    styles = get_styles()

    # Build document
    output_path = os.path.join(OUTPUT_DIR, 'The_Crochet_Finisher_Ebook.pdf')

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="The Crochet Finisher™ — The Anti-WIP Project System",
        author="The Crochet Finisher™",
    )

    elements = []

    # === COVER PAGE ===
    print("  Building cover page...")
    # Scale cover to fit within the frame (accounting for margins)
    frame_width = PAGE_WIDTH - 2 * MARGIN
    frame_height = PAGE_HEIGHT - 2 * MARGIN - 20  # Extra buffer for safety
    # Maintain aspect ratio of 1600x2560
    aspect = 2560 / 1600
    cover_w = frame_width
    cover_h = cover_w * aspect
    if cover_h > frame_height:
        cover_h = frame_height
        cover_w = cover_h / aspect
    cover_img = Image(cover_path, width=cover_w, height=cover_h)
    cover_img.hAlign = 'CENTER'
    elements.append(cover_img)
    elements.append(PageBreak())

    # === TABLE OF CONTENTS ===
    print("  Building table of contents...")
    elements.extend(build_toc_section(styles))

    # === INTRODUCTION (FULL CHAPTER) ===
    print("  Building Introduction...")
    elements.extend(build_introduction(styles, img1_path, img2_path))
    elements.extend(build_intro_section2(styles, img1_path))
    elements.extend(build_intro_section3(styles))
    elements.extend(build_intro_section4(styles, img2_path))
    elements.extend(build_intro_closing(styles))

    # === CHAPTERS 1-2 ===
    print("  Building Chapters 1-2...")
    for ch_data in get_all_chapters_data():
        elements.extend(build_chapter_placeholder(
            styles, ch_data['num'], ch_data['title'],
            ch_data['subtitle'], ch_data['key_points'], ch_data['takeaway']
        ))

    # === CHAPTERS 3-8 ===
    print("  Building Chapters 3-8...")
    for ch_data in get_chapters_3_to_8():
        elements.extend(build_chapter_placeholder(
            styles, ch_data['num'], ch_data['title'],
            ch_data['subtitle'], ch_data['key_points'], ch_data['takeaway']
        ))

    # === CHAPTERS 9-16 ===
    print("  Building Chapters 9-16...")
    for ch_data in get_chapters_9_to_16():
        elements.extend(build_chapter_placeholder(
            styles, ch_data['num'], ch_data['title'],
            ch_data['subtitle'], ch_data['key_points'], ch_data['takeaway']
        ))

    # === CONCLUSION ===
    print("  Building Conclusion...")
    elements.extend(build_conclusion(styles))

    # === BONUS SECTION ===
    print("  Building Bonus Section...")
    elements.extend(build_bonus_section(styles))

    # Build the PDF
    print("\n  Generating PDF...")
    doc.build(elements, onFirstPage=add_cover_page, onLaterPages=add_header_footer)

    file_size = os.path.getsize(output_path)
    print(f"\n✅ Ebook generated successfully!")
    print(f"   File: {output_path}")
    print(f"   Size: {file_size / 1024:.1f} KB")

    return output_path


if __name__ == '__main__':
    main()

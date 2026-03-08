#!/usr/bin/env python3
"""
Generate CVision hackathon presentation (7 slides).

Based on docs/cvision_presentation_construction_guide.md.
Output: presentations/cvision_hackathon.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Output path
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = PROJECT_ROOT / "presentations"
OUTPUT_FILE = OUTPUT_DIR / "cvision_hackathon.pptx"
PLOTS_DIR = PROJECT_ROOT / "assets" / "plots"


def add_title_slide(prs: Presentation, title: str, subtitle: str = "") -> None:
    """Add a visually engaging title slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Gradient background (deep blue to navy)
    background = slide.background
    fill = background.fill
    fill.gradient()
    fill.gradient_angle = 135  # Diagonal
    stops = fill.gradient_stops
    stops[0].color.rgb = RGBColor(0x1E, 0x3A, 0x5F)  # Deep blue
    stops[0].position = 0
    if len(stops) > 1:
        stops[1].color.rgb = RGBColor(0x2C, 0x52, 0x82)  # Lighter blue
        stops[1].position = 1

    # Accent bar at top
    accent = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.25))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    accent.line.fill.background()

    # Decorative circle (subtle, bottom-right)
    circle = slide.shapes.add_shape(9, Inches(7.5), Inches(5.5), Inches(2), Inches(2))  # Oval
    circle.fill.solid()
    circle.fill.fore_color.rgb = RGBColor(0x2C, 0x52, 0x82)
    circle.fill.fore_color.brightness = 0.3  # Slightly lighter
    circle.line.fill.background()

    left = Inches(0.5)
    width = Inches(9)
    white = RGBColor(0xFF, 0xFF, 0xFF)
    light_gray = RGBColor(0xE2, 0xE8, 0xF0)

    # Title
    tf = slide.shapes.add_textbox(left, Inches(1.8), width, Inches(1.5))
    p = tf.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = white
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    if subtitle:
        tf2 = slide.shapes.add_textbox(left, Inches(3.2), width, Inches(1.4))
        p2 = tf2.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(22)
        p2.font.color.rgb = light_gray
        p2.alignment = PP_ALIGN.CENTER

    # Team info placeholder
    tf3 = slide.shapes.add_textbox(left, Inches(5.2), width, Inches(1.2))
    p3 = tf3.text_frame.paragraphs[0]
    p3.text = "Team name · Team members · Emails"
    p3.font.size = Pt(18)
    p3.font.italic = True
    p3.font.color.rgb = RGBColor(0xA0, 0xAE, 0xC0)
    p3.alignment = PP_ALIGN.CENTER


def _apply_content_slide_style(slide, prs: Presentation) -> None:
    """Apply consistent visual style to content slides: accent bar + subtle background."""
    # Accent bar at top (matches title slide)
    accent = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.2))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    accent.line.fill.background()

    # Subtle gradient background (light blue-gray to white)
    background = slide.background
    fill = background.fill
    fill.gradient()
    fill.gradient_angle = 90
    stops = fill.gradient_stops
    stops[0].color.rgb = RGBColor(0xF7, 0xFA, 0xFC)
    stops[0].position = 0
    if len(stops) > 1:
        stops[1].color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        stops[1].position = 1


def _add_picture_if_exists(slide, path: Path, left, top, width, height) -> bool:
    """Add picture to slide if file exists. Returns True if added."""
    if path.exists():
        slide.shapes.add_picture(str(path), left, top, width, height)
        return True
    return False


def add_content_slide(prs: Presentation, title: str, bullets: list[str], sub_bullets: dict | None = None) -> None:
    """Add a content slide with title and bullet points."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _apply_content_slide_style(slide, prs)

    left = Inches(0.5)
    top = Inches(0.6)
    width = Inches(9)
    height = Inches(0.8)

    # Brand colors
    title_blue = RGBColor(0x1E, 0x3A, 0x5F)
    body_dark = RGBColor(0x2D, 0x37, 0x48)
    body_muted = RGBColor(0x4A, 0x55, 0x68)

    # Title
    tf = slide.shapes.add_textbox(left, top, width, height)
    p = tf.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = title_blue

    # Thin accent line under title
    line = slide.shapes.add_shape(1, left, Inches(1.35), Inches(1.5), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    line.line.fill.background()

    # Bullets
    tf2 = slide.shapes.add_textbox(left, Inches(1.5), width, Inches(5.8))
    text_frame = tf2.text_frame
    text_frame.word_wrap = True

    for i, bullet in enumerate(bullets):
        if i == 0:
            p = text_frame.paragraphs[0]
        else:
            p = text_frame.add_paragraph()
        p.text = bullet
        p.font.size = Pt(18)
        p.font.color.rgb = body_dark if bullet.strip() else body_muted
        p.space_after = Pt(6)
        if sub_bullets and bullet in sub_bullets:
            for sub in sub_bullets[bullet]:
                sp = text_frame.add_paragraph()
                sp.text = f"  • {sub}"
                sp.font.size = Pt(16)
                sp.font.color.rgb = body_muted
                sp.space_after = Pt(4)
                sp.level = 1


def add_dataset_slide(prs: Presentation) -> None:
    """Add Dataset slide with class distribution and feature demarcation plots."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _apply_content_slide_style(slide, prs)

    left = Inches(0.5)
    top = Inches(0.6)
    title_blue = RGBColor(0x1E, 0x3A, 0x5F)
    body_dark = RGBColor(0x2D, 0x37, 0x48)
    body_muted = RGBColor(0x4A, 0x55, 0x68)

    # Title
    tf = slide.shapes.add_textbox(left, top, Inches(9), Inches(0.8))
    p = tf.text_frame.paragraphs[0]
    p.text = "Dataset — Wisconsin Diagnostic Breast Cancer (WDBC)"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = title_blue

    line = slide.shapes.add_shape(1, left, Inches(1.35), Inches(3.5), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    line.line.fill.background()

    # Left column: bullets
    text_width = Inches(4.2)
    tf2 = slide.shapes.add_textbox(left, Inches(1.5), text_width, Inches(5.5))
    text_frame = tf2.text_frame
    text_frame.word_wrap = True
    bullets = [
        "569 samples · 30 nuclear morphology features",
        "Derived from fine-needle aspirate (FNA) images",
        "",
        "Example features: radius, concavity, concave points, symmetry, texture",
        "",
        "Preprocessing: feature scaling, 80/20 train/test split",
        "",
        "Purpose: Estimate malignancy probability from morphology",
    ]
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = text_frame.paragraphs[0]
        else:
            p = text_frame.add_paragraph()
        p.text = bullet
        p.font.size = Pt(16)
        p.font.color.rgb = body_dark if bullet.strip() else body_muted
        p.space_after = Pt(4)

    # Right column: plots
    img_left = Inches(5)
    img_width = Inches(4.2)
    _add_picture_if_exists(slide, PLOTS_DIR / "class_distribution.png", img_left, Inches(1.5), img_width, Inches(2.2))
    _add_picture_if_exists(slide, PLOTS_DIR / "demarcation_radius-worst.png", img_left, Inches(3.9), img_width, Inches(2.5))


def add_results_slide(prs: Presentation) -> None:
    """Add Results slide with model performance plots and demo instructions."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _apply_content_slide_style(slide, prs)

    left = Inches(0.5)
    top = Inches(0.6)
    title_blue = RGBColor(0x1E, 0x3A, 0x5F)
    body_dark = RGBColor(0x2D, 0x37, 0x48)
    body_muted = RGBColor(0x4A, 0x55, 0x68)

    # Title
    tf = slide.shapes.add_textbox(left, top, Inches(9), Inches(0.8))
    p = tf.text_frame.paragraphs[0]
    p.text = "Results — Model Performance & Demo"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = title_blue

    line = slide.shapes.add_shape(1, left, Inches(1.35), Inches(3.2), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    line.line.fill.background()

    # Left: performance plots (stacked)
    plot_left = left
    plot_width = Inches(4.5)
    _add_picture_if_exists(slide, PLOTS_DIR / "train_vs_test_stats.png", plot_left, Inches(1.5), plot_width, Inches(2.2))
    _add_picture_if_exists(slide, PLOTS_DIR / "train_vs_test_corr.png", plot_left, Inches(3.9), plot_width, Inches(2.5))

    # Right: demo bullets
    txt_left = Inches(5.2)
    tf2 = slide.shapes.add_textbox(txt_left, Inches(1.5), Inches(4.3), Inches(5.5))
    text_frame = tf2.text_frame
    text_frame.word_wrap = True
    bullets = [
        "Embed a 20–30 second demo video showing:",
        "",
        "1. Patient remark → priority (Layer 1)",
        "2. Morphology → malignancy probability (Layer 2)",
        "3. SHAP explanation",
        "4. Diagnostic recommendation (Layer 3)",
        "",
        "Key message:",
        "CVision converts unstructured input + diagnostic data",
        "into structured clinical decision support.",
    ]
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = text_frame.paragraphs[0]
        else:
            p = text_frame.add_paragraph()
        p.text = bullet
        p.font.size = Pt(15)
        p.font.color.rgb = body_dark if bullet.strip() else body_muted
        p.space_after = Pt(4)


def add_pipeline_diagram_slide(prs: Presentation) -> None:
    """Add Methods slide with pipeline diagram."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _apply_content_slide_style(slide, prs)

    left = Inches(0.5)
    top = Inches(0.6)

    # Title
    tf = slide.shapes.add_textbox(left, top, Inches(9), Inches(0.8))
    p = tf.text_frame.paragraphs[0]
    p.text = "Methods — CVision Architecture"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)

    # Accent line under title
    line = slide.shapes.add_shape(1, left, Inches(1.35), Inches(2.2), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
    line.line.fill.background()

    # Pipeline diagram: 4 boxes in a row
    pipeline_y = Inches(1.5)
    box_width = Inches(2)
    box_height = Inches(1.1)
    gap = Inches(0.2)

    labels = [
        "Patient\nRemark",
        "Layer 1\nIntake &\nPriority",
        "Layer 2\nMorphology",
        "Layer 3\nRecommend",
    ]

    x = left
    for label in labels:
        shape = slide.shapes.add_shape(1, x, pipeline_y, box_width, box_height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(0x4A, 0x90, 0xD9)
        shape.line.color.rgb = RGBColor(0x2E, 0x5C, 0x8A)
        tf = shape.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(12)
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        x += box_width + gap

    # Layer descriptions
    desc_y = Inches(3)
    body_dark = RGBColor(0x2D, 0x37, 0x48)
    descs = [
        "Layer 1: Accepts free-text complaints → extracts symptom signals → assigns P1/P2/P3",
        "Layer 2: Logistic regression + SHAP → malignancy probability + feature drivers",
        "Layer 3: Combines priority + probability + context → recommended next step",
        "",
        "CVision does not diagnose cancer. Decision support only.",
    ]
    tf_desc = slide.shapes.add_textbox(left, desc_y, Inches(9), Inches(2.5))
    for i, line_text in enumerate(descs):
        if i == 0:
            p = tf_desc.text_frame.paragraphs[0]
        else:
            p = tf_desc.text_frame.add_paragraph()
        p.text = line_text
        p.font.size = Pt(16)
        p.font.color.rgb = body_dark
        p.space_after = Pt(6)
        if "does not diagnose" in line_text:
            p.font.italic = True


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1 — Title
    add_title_slide(
        prs,
        "CVision: AI-Assisted Diagnostic Decision Support",
        "Structuring the cancer diagnostic pathway using patient language and morphology analysis",
    )

    # Slide 2 — Problem
    add_content_slide(
        prs,
        "Problem — The Diagnostic Challenge",
        [
            "Cancer diagnosis is not a single test — it is a decision tree.",
            "",
            "Patient descriptions vary:",
            "Diagnostic pathways require combining:",
            "Impact:",
            "",
            "Time is lost both at intake and at each branch of the pathway.",
        ],
        {
            "Patient descriptions vary:": [
                '"firm lump" · "something unusual" · "mild soreness"',
            ],
            "Diagnostic pathways require combining:": [
                "symptoms · morphology evidence · age · pregnancy",
                "prior imaging · biopsy status",
            ],
            "Impact:": [
                "Delays in choosing the correct diagnostic step",
            ],
        },
    )

    # Slide 3 — Dataset (with class distribution + demarcation plots)
    add_dataset_slide(prs)

    # Slide 4 — Methods (with pipeline diagram)
    add_pipeline_diagram_slide(prs)

    # Slide 5 — Results (with performance stats, confusion matrices, demo instructions)
    add_results_slide(prs)

    # Slide 6 — Discussion
    add_content_slide(
        prs,
        "Discussion",
        [
            "Explainability — SHAP shows why predictions occur",
            "",
            "Context awareness — Recommendations adapt to age, pregnancy, prior imaging, biopsy",
            "",
            "Structured pipeline — Transparent, auditable system",
            "",
            "Limitations — Prototype; synthetic remarks; limited dataset",
        ],
    )

    # Slide 7 — Conclusion
    add_content_slide(
        prs,
        "Conclusion",
        [
            "1. Cancer diagnosis follows a branching decision tree.",
            "",
            "2. CVision structures the process:",
            "   intake → morphology inference → diagnostic recommendation",
            "",
            "3. AI can assist clinicians in navigating diagnostic pathways faster.",
            "",
            "Future work: clinical validation, imaging integration, hospital workflow",
        ],
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT_FILE)
    print(f"Presentation saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

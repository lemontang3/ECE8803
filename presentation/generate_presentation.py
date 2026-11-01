"""Generate the ECE8803 PDR presentation deck as a PowerPoint file.

Usage:
    python presentation/generate_presentation.py

Requirements:
    pip install python-pptx
"""

from pathlib import Path

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "python-pptx is required. Install it with: pip install python-pptx"
    ) from exc


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "presentation" / "ECE8803_PDR_Presentation.pptx"


def add_title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle
    slide.placeholders[1].text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    slide.shapes.title.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT


def add_bullets_slide(prs, title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    body = slide.shapes.placeholders[1].text_frame
    body.clear()
    for i, bullet in enumerate(bullets):
        p = body.paragraphs[0] if i == 0 else body.add_paragraph()
        p.text = bullet
        p.level = 0
        p.bullet = True
        p.space_after = Pt(8)
        p.font.size = Pt(20)


def add_section_slide(prs, title, subtitle, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title
    # subtitle as text box
    box = slide.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(11.5), Inches(0.5))
    tf = box.text_frame
    tf.text = subtitle
    tf.paragraphs[0].font.size = Pt(20)
    tf.paragraphs[0].font.color.rgb = RGBColor(78, 92, 132)
    tf.paragraphs[0].alignment = PP_ALIGN.LEFT

    body = slide.shapes.add_textbox(Inches(0.9), Inches(1.8), Inches(11.2), Inches(4.8)).text_frame
    body.word_wrap = True
    for idx, bullet in enumerate(bullets):
        p = body.paragraphs[0] if idx == 0 else body.add_paragraph()
        p.text = bullet
        p.level = 0
        p.bullet = True
        p.space_after = Pt(10)
        p.font.size = Pt(22)


def add_footer(slide):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(6.9), Inches(12.0), Inches(0.3))
    tf = box.text_frame
    tf.text = "ECE 8803 PDR — Calibration-Aware 4×4 Photonic Linear Processor"
    tf.paragraphs[0].alignment = PP_ALIGN.RIGHT
    tf.paragraphs[0].font.size = Pt(9)
    tf.paragraphs[0].font.color.rgb = RGBColor(100, 100, 100)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Theme colors
    theme = prs.slide_master.theme
    accent = RGBColor(17, 70, 108)
    accent_dark = RGBColor(25, 35, 55)

    # Title slide
    add_title_slide(
        prs,
        "Calibration-Aware 4×4 Photonic Linear Processor",
        "ECE 8803 — PDR Presentation\nAparnaa Iyer · Sharanya Dattacharya · Tanmay Gupta",
    )
    add_footer(prs.slides[-1])

    # Slide 2: Problem and scope
    add_section_slide(
        prs,
        "Problem and scope",
        "Why this project matters",
        [
            "Build a compact four-mode coherent photonic processor for unitary linear transforms.",
            "The central question is how much accuracy remains after calibration under a realistic, budget-limited optical system.",
            "We focus on a validated design path: six programmable MZIs, boundary phase controls, and a hybrid photonic + digital workflow.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 3: System and targets
    add_section_slide(
        prs,
        "System and targets",
        "Full architecture and measurable objectives",
        [
            "Off-chip coherent source and receiver path; on-chip four-mode processor with six MZI stages and four boundary phase shifters.",
            "The processor implements Ux with a unitary transform; calibration corrects nonideal phase and routing errors.",
            "Target: use observable terminal measurements, not hidden internal states, to recover useful computation accuracy within a defined acquisition budget.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 4: Circuit and controls
    add_section_slide(
        prs,
        "Circuit and controls",
        "Hierarchical implementation",
        [
            "Two-control MZI cell with a true four-port convention and matched phase programming across the mesh.",
            "Six MZI stages create the four-mode architecture; boundary phase shifters complete the controllable unitary structure.",
            "The design is aligned to the course PDK and validated against analytical and SAX-based response comparisons.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 5: Calibration and error sources
    add_section_slide(
        prs,
        "Calibration and error sources",
        "Observable adaptation under real imperfections",
        [
            "Use terminal complex response scans plus bounded refinement to estimate effective phase and coupling errors without hidden access.",
            "Report pre/post calibration error, acquisition count, and sensitivity to model mismatch and systematic nonidealities.",
            "The key claim is not perfection — it is measurable recovery of accuracy from a known imperfect mesh under constrained measurements.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 6: Initial evidence
    add_section_slide(
        prs,
        "Initial evidence",
        "What is already demonstrated",
        [
            "MZI validation: the layout-derived netlist agrees with the analytical/SAX response under matched ideal assumptions.",
            "Calibration experiments show significant reduction in held-out raw coherent error after optimization, with documented assumptions and limits.",
            "System schematic and preliminary floorplan have been produced using actual geometry and interface constraints to support feasibility.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 7: Layout readiness
    add_section_slide(
        prs,
        "Layout readiness",
        "Physical feasibility and next checkpoints",
        [
            "Dimensioned preliminary floorplan includes routing, pads, fiber interfaces, and reserve area consistent with the proposed system boundary.",
            "The design remains in a pre-tapeout stage, with final physical verification and DRC checks as the next milestone rather than a completed claim.",
            "The current evidence supports a credible path to the design freeze while preserving honest limitations and unresolved hardware questions.",
        ],
    )
    add_footer(prs.slides[-1])

    # Slide 8: Risks and requests
    add_section_slide(
        prs,
        "Risks and requests",
        "Feedback we need now",
        [
            "Confirm the accepted four-port MZI convention and the external coherent receiver boundary before freezing the design narrative.",
            "Clarify the precise physical assumptions for heater efficiency, loss, and any acceptable sensitivity models.",
            "We want feedback on whether the current calibration framework and preliminary evidence are sufficient for the PDR gate and the next CDR path.",
        ],
    )
    add_footer(prs.slides[-1])

    prs.save(str(OUTPUT))
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build_presentation()

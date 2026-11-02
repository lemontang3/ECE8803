"""Package inspected Artifact Tool slide renders as a PDF viewing copy."""
import sys
from pathlib import Path

from pypdf import PdfReader
from reportlab.pdfgen import canvas

build, output = map(Path, sys.argv[1:])
slides = sorted(build.glob("pdf-*.png"))
if len(slides) != 14:
    raise ValueError(f"Expected 14 rendered slides, found {len(slides)}")
pdf = canvas.Canvas(str(output), pagesize=(960, 540), pageCompression=1)
pdf.setTitle("ECE 8803 PDR — Review Draft")
pdf.setAuthor("ECE 8803 project team — review draft")
pdf.setSubject("Rendered viewing copy; editable content is in the accompanying PowerPoint")
for slide in slides:
    pdf.drawImage(str(slide), 0, 0, width=960, height=540)
    pdf.showPage()
pdf.save()
assert len(PdfReader(output).pages) == 14
print(f"PDF preview: 14 pages, {output.stat().st_size} bytes")

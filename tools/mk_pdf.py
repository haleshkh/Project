"""Simple Markdown -> PDF converter using reportlab.

This script converts `PROJECT_REPORT.md` into `PROJECT_REPORT.pdf`.
It handles headings (#, ##, ###), paragraphs, and fenced code blocks.

Run:
    python tools/mk_pdf.py

"""
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import os

INPUT_MD = os.path.join(os.path.dirname(__file__), '..', 'PROJECT_REPORT.md')
OUTPUT_PDF = os.path.join(os.path.dirname(__file__), '..', 'PROJECT_REPORT.pdf')

styles = getSampleStyleSheet()
# Add styles only if they don't already exist in the sample stylesheet
try:
    styles.add(ParagraphStyle(name='CustomHeading1', fontSize=18, leading=22, spaceAfter=8, spaceBefore=12))
except Exception:
    pass
try:
    styles.add(ParagraphStyle(name='CustomHeading2', fontSize=14, leading=18, spaceAfter=6, spaceBefore=10))
except Exception:
    pass
try:
    styles.add(ParagraphStyle(name='Code', fontName='Courier', fontSize=8, leading=10))
except Exception:
    pass


def md_to_flowables(md_text):
    lines = md_text.splitlines()
    flowables = []
    in_code = False
    code_lines = []
    para_lines = []

    def flush_paragraph():
        nonlocal para_lines
        if not para_lines:
            return
        text = ' '.join([l.strip() for l in para_lines])
        flowables.append(Paragraph(text, styles['BodyText']))
        flowables.append(Spacer(1, 6))
        para_lines = []

    for line in lines:
        if line.strip().startswith('```'):
            if not in_code:
                # start code
                flush_paragraph()
                in_code = True
                code_lines = []
            else:
                # end code
                flowables.append(Preformatted('\n'.join(code_lines), styles['Code']))
                flowables.append(Spacer(1, 6))
                in_code = False
                code_lines = []
            continue

        if in_code:
            code_lines.append(line)
            continue

        if line.startswith('# '):
            flush_paragraph()
            flowables.append(Paragraph(line[2:].strip(), styles['Heading1']))
            continue
        if line.startswith('## '):
            flush_paragraph()
            flowables.append(Paragraph(line[3:].strip(), styles['Heading2']))
            continue
        if line.strip() == '':
            flush_paragraph()
            continue
        para_lines.append(line)

    flush_paragraph()
    return flowables


def main():
    if not os.path.exists(INPUT_MD):
        print('ERROR: PROJECT_REPORT.md not found at', INPUT_MD)
        return

    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        md_text = f.read()

    doc = SimpleDocTemplate(OUTPUT_PDF, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
    flowables = md_to_flowables(md_text)
    doc.build(flowables)
    print('Created', OUTPUT_PDF)


if __name__ == '__main__':
    main()

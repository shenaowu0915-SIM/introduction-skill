#!/usr/bin/env python3
"""Convert v3 markdown introductions to DOCX — English and Chinese."""
import re, os
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))

def setup_doc_cn():
    """Chinese: 宋体五号(10.5pt), single line spacing, standard margins."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.18)
        section.right_margin = Cm(3.18)
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style.font.size = Pt(10.5)
    style.paragraph_format.line_spacing = 1.0
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:eastAsia'), '宋体')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    return doc

def setup_doc_en():
    """English: Times New Roman 12pt, single line spacing, standard margins."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.18)
        section.right_margin = Cm(3.18)
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.0
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    return doc

def set_font(run, cn=None, en='Times New Roman', size=Pt(10.5), bold=False):
    """Set font properties on a run."""
    if cn:
        run.font.name = cn
    else:
        run.font.name = en
    run.font.size = size
    run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    if cn:
        rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)

def convert_md_to_docx(input_path, output_path, cn_mode=True):
    """Convert a markdown introduction file to DOCX."""
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    if cn_mode:
        doc = setup_doc_cn()
        body_font = '宋体'
        body_size = Pt(10.5)
        ref_size = Pt(9)
    else:
        doc = setup_doc_en()
        body_font = None
        body_size = Pt(12)
        ref_size = Pt(9)

    lines = content.split('\n')
    in_references = False

    for line in lines:
        s = line.strip()
        if not s:
            continue

        # Skip h1 title line (the file starts with "# 引言...")
        if s.startswith('# ') and not s.startswith('## '):
            continue

        # Detect references section
        if s.startswith('## ') and ('Reference' in s or '参考' in s):
            in_references = True
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(12)
            run = p.add_run(s[3:])
            if cn_mode:
                set_font(run, '黑体', 'Times New Roman', Pt(14), bold=True)
            else:
                set_font(run, en='Times New Roman', size=Pt(14), bold=True)
            continue

        if in_references:
            # Reference entries
            if s.startswith('['):
                p = doc.add_paragraph()
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_after = Pt(2)
                run = p.add_run(s)
                if cn_mode:
                    set_font(run, '宋体', 'Times New Roman', ref_size)
                else:
                    set_font(run, en='Times New Roman', size=ref_size)
                continue
            # Separators
            if s == '---' or s.startswith('## '):
                continue
            continue

        # Body paragraph
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0.74)
        # Clean any residual markdown formatting
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'`(.+?)`', r'\1', text)
        run = p.add_run(text)
        if cn_mode:
            set_font(run, body_font, 'Times New Roman', body_size)
        else:
            set_font(run, en='Times New Roman', size=body_size)

    doc.save(output_path)
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    print("Converting Chinese v3 → DOCX...")
    convert_md_to_docx(
        os.path.join(BASE, "引言定稿_v3_CN.md"),
        os.path.join(BASE, "引言定稿_v3_CN.docx"),
        cn_mode=True
    )
    print("Converting English v3 → DOCX...")
    convert_md_to_docx(
        os.path.join(BASE, "引言定稿_v3_EN.md"),
        os.path.join(BASE, "引言定稿_v3_EN.docx"),
        cn_mode=False
    )
    print("\nDone!")

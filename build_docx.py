"""
Rebuild the Salt Typhoon mid-semester report with Figure 1 embedded.
The placeholder lives inside a Word table cell, not a bare paragraph.
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
import shutil

SRC = '/root/.claude/uploads/1e37a00a-2d57-5ed9-b93f-05f3068b37aa/c20a0087-SaltTyphoon_MidSemester_Report.docx'
IMG = '/home/user/CyberScripts/salt_typhoon_threat_model_figure1.png'
OUT = '/home/user/CyberScripts/SaltTyphoon_MidSemester_Report_Final.docx'

shutil.copy(SRC, OUT)
doc = Document(OUT)

PLACEHOLDER = '[ Figure 1'

# ── locate the table that contains the placeholder ───────────────────────────
target_table = None
for tbl in doc.tables:
    for row in tbl.rows:
        for cell in row.cells:
            if PLACEHOLDER in cell.text:
                target_table = tbl
                break

if target_table is None:
    raise RuntimeError('Placeholder table not found')

# ── build two replacement paragraphs (image + caption) ──────────────────────
body = doc.element.body
tbl_elem = target_table._tbl

# 1. image paragraph
img_para = OxmlElement('w:p')
pPr = OxmlElement('w:pPr')
jc = OxmlElement('w:jc')
jc.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'center')
pPr.append(jc)
img_para.append(pPr)
tbl_elem.addprevious(img_para)

# Use python-docx to insert the picture run into the new paragraph
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph as DParagraph
dp = DParagraph(img_para, doc)
run = dp.add_run()
pic = run.add_picture(IMG, width=Inches(6.2))

# 2. caption paragraph (inserted right after image para)
cap_para = OxmlElement('w:p')
pPr2 = OxmlElement('w:pPr')
jc2 = OxmlElement('w:jc')
jc2.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'center')
sp = OxmlElement('w:spacing')
sp.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}before', '60')
sp.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}after', '200')
pPr2.append(jc2)
pPr2.append(sp)
cap_para.append(pPr2)
img_para.addnext(cap_para)

cap_dp = DParagraph(cap_para, doc)
cap_run = cap_dp.add_run(
    'Figure 1 — Salt Typhoon STRIDE Threat Model (DFD).  '
    'Trust boundaries: red = Internet zone, blue = Management Plane, '
    'green = Forwarding/Data Plane, orange = Lawful-Intercept Enclave.  '
    'Red arrows = malicious flows; STRIDE badges annotate each element.'
)
cap_run.font.size = Pt(9)
cap_run.font.italic = True
cap_run.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

# 3. remove the original placeholder table
body.remove(tbl_elem)

print('Figure 1 inserted successfully')
doc.save(OUT)
print(f'Saved: {OUT}')

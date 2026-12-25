import os
from docx import Document
from openpyxl import Workbook
from reportlab.pdfgen import canvas

def generate_docx(data, filename="vedomost.docx"):
    doc = Document()
    doc.add_heading('Ведомость успеваемости', 0)
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    hdr[0].text, hdr[1].text, hdr[2].text = 'Студент', 'Дисциплина', 'Оценка'
    
    for row in data:
        cells = table.add_row().cells
        cells[0].text = str(row.get('student_name', '—'))
        cells[1].text = str(row.get('discipline_name', '—'))
        cells[2].text = str(row.get('grade', '—'))
    doc.save(filename)
    return os.path.abspath(filename)

def generate_xlsx(data, filename="rating.xlsx"):
    wb = Workbook(); ws = wb.active
    ws.append(["Студент", "Дисциплина", "Оценка"])
    for row in data:
        ws.append([row.get('student_name', ''), row.get('discipline_name', ''), row.get('grade', '—')])
    wb.save(filename)
    return os.path.abspath(filename)

def generate_pdf(data, filename="spravka.pdf"):
    c = canvas.Canvas(filename); y = 800
    c.drawString(100, 800, "Справка об успеваемости")
    y -= 30
    for row in data:
        c.drawString(100, y, f"{row.get('student_name')} | {row.get('discipline_name')}: {row.get('grade')}")
        y -= 20
    c.save()
    return os.path.abspath(filename)
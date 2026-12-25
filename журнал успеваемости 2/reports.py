import os
from docx import Document
from docx.shared import Pt
from openpyxl import Workbook
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

try:
    pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
    FONT_NAME = 'Arial'
except:
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    pdfmetrics.registerFont(UnicodeCIDFont('Helvetica'))
    FONT_NAME = 'Helvetica'

# --- Генерация Word (Матрица как на скрине) ---
def generate_docx_matrix(students, disciplines, matrix, filename="vedomost_matrix.docx"):
    doc = Document()
    
    # Заголовок
    p = doc.add_paragraph()
    p.alignment = 1
    run = p.add_run("ВЕДОМОСТЬ УСПЕВАЕМОСТИ\n")
    run.bold = True
    run.font.size = Pt(14)
    
    # Таблица
    # Столбцы: №, ФИО, [Дисциплины...]
    num_cols = len(disciplines) + 2 
    table = doc.add_table(rows=1, cols=num_cols)
    table.style = 'Table Grid'
    
    # Заголовки
    hdr = table.rows[0].cells
    hdr[0].text = "№"
    hdr[1].text = "Ф.И.О. учащегося"
    for i, d in enumerate(disciplines):
        hdr[i+2].text = d['discipline_name']

    # Данные
    for idx, student in enumerate(students, 1):
        row = table.add_row().cells
        row[0].text = str(idx)
        row[1].text = student['full_name']
        
        for i, d in enumerate(disciplines):
            # Ищем оценку в матрице
            grade = matrix.get(student['student_id'], {}).get(d['discipline_id'], '')
            row[i+2].text = str(grade) if grade else ''

    doc.save(filename)
    return os.path.abspath(filename)

# --- Остальные генерации ---
def generate_xlsx(data, filename="rating.xlsx"):
    wb = Workbook(); ws = wb.active
    ws.append(["Студент", "Дисциплина", "Оценка"])
    for row in data: ws.append([row.get('student_name', ''), row.get('discipline_name', ''), row.get('grade', '—')])
    wb.save(filename)
    return os.path.abspath(filename)

def generate_pdf(data, student_name=None, filename="spravka.pdf"):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    c.setFont(FONT_NAME, 16); c.drawString(200, height - 50, "Справка об успеваемости")
    c.setFont(FONT_NAME, 12)
    if student_name: c.drawString(100, height - 80, f"Студент: {student_name}")
    y = height - 120
    c.setFont(FONT_NAME, 12); c.drawString(100, y, "Предмет"); c.drawString(400, y, "Оценка")
    y -= 20; c.line(100, y, 500, y); y -= 20
    
    unique_disciplines = {}
    for row in data:
        if row.get('student_name') == student_name:
            d_name = row.get('discipline_name', '—')
            if d_name not in unique_disciplines: unique_disciplines[d_name] = row.get('grade', '—')
    
    c.setFont(FONT_NAME, 11)
    for d_name, grade in unique_disciplines.items():
        c.drawString(100, y, str(d_name)); c.drawString(400, y, str(grade))
        y -= 20
        if y < 50: c.showPage(); c.setFont(FONT_NAME, 11); y = height - 50
    c.save()
    return os.path.abspath(filename)
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import database as db
import reports

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class StudentCreate(BaseModel):
    name: str
    group_id: int
    birth_date: Optional[str] = None
    contact: Optional[str] = None

class DisciplineCreate(BaseModel):
    name: str
    teacher_id: int

class GradeCreate(BaseModel):
    student_id: int
    discipline_id: int
    grade_value: str
    work_type: str

# --- API ---
@app.get("/api/groups")
def get_groups(): return db.get_groups()

@app.get("/api/teachers")
def get_teachers(): return db.get_teachers()

@app.get("/api/disciplines")
def get_disciplines(): return db.get_disciplines()

@app.post("/api/disciplines")
def add_discipline(d: DisciplineCreate): return db.add_discipline(d.name, d.teacher_id)

@app.put("/api/disciplines/{d_id}")
def update_discipline(d_id: int, d: DisciplineCreate): return db.update_discipline(d_id, d.name, d.teacher_id)

@app.delete("/api/disciplines/{d_id}")
def delete_discipline(d_id: int): return db.delete_discipline(d_id)

@app.get("/api/students")
def get_students(): return db.get_students()

@app.post("/api/students")
def add_student(s: StudentCreate): return db.add_student(s.name, s.group_id, s.birth_date, s.contact)

@app.put("/api/students/{student_id}")
def update_student(student_id: int, s: StudentCreate): return db.update_student(student_id, s.name, s.group_id, s.birth_date, s.contact)

@app.delete("/api/students/{student_id}")
def delete_student(student_id: int): return db.delete_student(student_id)

@app.get("/api/journal")
def get_journal(): return db.get_journal()

@app.post("/api/grades")
def add_grade(g: GradeCreate): return db.add_grade(g.student_id, g.discipline_id, g.grade_value, g.work_type)

# --- Отчеты ---
@app.get("/api/reports/docx")
def report_docx(group_id: Optional[int] = None):
    # Получаем матрицу для Word
    students, disciplines, matrix = db.get_grade_matrix(group_id)
    return FileResponse(reports.generate_docx_matrix(students, disciplines, matrix), filename="vedomost.docx")

@app.get("/api/reports/xlsx")
def report_xlsx(group_id: Optional[int] = None):
    data = db.get_journal()
    return FileResponse(reports.generate_xlsx(data), filename="rating.xlsx")

@app.get("/api/reports/pdf")
def report_pdf(student_id: Optional[int] = None):
    data = db.get_journal()
    student_name = None
    if student_id:
        # Ищем имя студента по ID
        students = db.get_students()
        for s in students:
            if s['id'] == student_id:
                student_name = s['name']
                break
    return FileResponse(reports.generate_pdf(data, student_name), filename="spravka.pdf")

@app.get("/")
def read_root(): return FileResponse("index.html")
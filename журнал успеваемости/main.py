from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import database as db
import reports

app = FastAPI(title="Журнал успеваемости")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

class StudentCreate(BaseModel):
    name: str
    group_id: int
    birth_date: Optional[str] = None
    contact: Optional[str] = None

# --- Эндпоинты API ---
@app.get("/api/groups")
def get_groups(): return db.get_groups()

@app.get("/api/students")
def get_students(): return db.get_students()

@app.post("/api/students")
def add_student(s: StudentCreate): 
    return db.add_student(s.name, s.group_id, s.birth_date, s.contact)

@app.get("/api/disciplines")
def get_disciplines(): return db.get_disciplines()

@app.get("/api/journal")
def get_journal(): return db.get_journal()

@app.get("/api/vedomosti")
def get_vedomosti(): return db.get_vedomosti()

# --- Эндпоинты для скачивания отчетов ---
@app.get("/api/reports/docx")
def report_docx():
    data = db.get_journal()
    return FileResponse(reports.generate_docx(data), filename="vedomost.docx")

@app.get("/api/reports/xlsx")
def report_xlsx():
    data = db.get_journal()
    return FileResponse(reports.generate_xlsx(data), filename="rating.xlsx")

@app.get("/api/reports/pdf")
def report_pdf():
    data = db.get_journal()
    return FileResponse(reports.generate_pdf(data), filename="spravka.pdf")

# --- Отдача HTML (для будущего) ---
@app.get("/")
def read_root():
    return FileResponse("index.html")
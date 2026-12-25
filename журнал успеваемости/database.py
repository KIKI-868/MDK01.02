import psycopg
from psycopg.rows import dict_row

DB_CONFIG = {
    "host": "10.115.0.125",
    "port": 5433,
    "user": "user_isp231_02",
    "password": "85af83ded4c3",
    "database": "UP01_user_02"
}

def get_conn():
    return psycopg.connect(
        host=DB_CONFIG["host"], port=DB_CONFIG["port"],
        user=DB_CONFIG["user"], password=DB_CONFIG["password"],
        dbname=DB_CONFIG["database"], sslmode="prefer"
    )

def get_groups():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT group_id as id, group_name as name FROM groups")
            return cur.fetchall()

def get_students():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT student_id as id, full_name as name, group_id, birth_date, contact FROM students")
            return cur.fetchall()

def add_student(name, group_id, birth, contact):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO students (full_name, group_id, birth_date, contact) VALUES (%s, %s, %s, %s)",
                (name, group_id, birth, contact)
            )
            conn.commit()
    return {"status": "ok"}

def get_disciplines():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT discipline_id as id, discipline_name as name, teacher_id FROM disciplines")
            return cur.fetchall()

def get_journal():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT s.full_name as student_name, d.discipline_name, j.grade_value as grade
                FROM journal j
                JOIN students s ON j.student_id = s.student_id
                JOIN vedomosti v ON j.vedomost_id = v.vedomost_id
                JOIN disciplines d ON v.discipline_id = d.discipline_id
            """)
            return cur.fetchall()

def get_vedomosti():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT v.vedomost_id as id, d.discipline_name, g.group_name, v.work_type, v.exam_date 
                FROM vedomosti v 
                JOIN disciplines d ON v.discipline_id = d.discipline_id 
                JOIN groups g ON v.group_id = g.group_id
            """)
            return cur.fetchall()
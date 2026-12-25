import psycopg
from psycopg.rows import dict_row

DB_CONFIG = {
    "host": "10.115.0.125", "port": 5433, "user": "user_isp231_02",
    "password": "85af83ded4c3", "database": "UP01_user_02"
}

def get_conn():
    return psycopg.connect(host=DB_CONFIG["host"], port=DB_CONFIG["port"], user=DB_CONFIG["user"], password=DB_CONFIG["password"], dbname=DB_CONFIG["database"], sslmode="prefer")

def get_students():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT student_id as id, full_name as name, group_id, birth_date, contact FROM students ORDER BY student_id ASC")
            return cur.fetchall()

def add_student(name, group_id, birth, contact):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO students (full_name, group_id, birth_date, contact) VALUES (%s, %s, %s, %s)", (name, group_id, birth, contact))
            conn.commit()
    return {"status": "ok"}

def update_student(student_id, name, group_id, birth, contact):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE students SET full_name=%s, group_id=%s, birth_date=%s, contact=%s WHERE student_id=%s", (name, group_id, birth, contact, student_id))
            conn.commit()
    return {"status": "ok"}

def delete_student(student_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
            conn.commit()
    return {"status": "ok"}

def get_groups():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT group_id as id, group_name as name FROM groups ORDER BY group_id")
            return cur.fetchall()

def get_disciplines():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT d.discipline_id as id, d.discipline_name as name, d.teacher_id, t.full_name as teacher_name
                FROM disciplines d LEFT JOIN teachers t ON d.teacher_id = t.teacher_id ORDER BY d.discipline_id ASC
            """)
            return cur.fetchall()

def add_discipline(name, teacher_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO disciplines (discipline_name, teacher_id) VALUES (%s, %s)", (name, teacher_id))
            conn.commit()
    return {"status": "ok"}

def update_discipline(d_id, name, teacher_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE disciplines SET discipline_name=%s, teacher_id=%s WHERE discipline_id=%s", (name, teacher_id, d_id))
            conn.commit()
    return {"status": "ok"}

def delete_discipline(d_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM disciplines WHERE discipline_id = %s", (d_id,))
            conn.commit()
    return {"status": "ok"}

def get_teachers():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT teacher_id as id, full_name as name FROM teachers ORDER BY teacher_id")
            return cur.fetchall()

def get_journal():
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT s.full_name as student_name, d.discipline_name, j.grade_value as grade, v.work_type
                FROM journal j
                JOIN students s ON j.student_id = s.student_id
                JOIN vedomosti v ON j.vedomost_id = v.vedomost_id
                JOIN disciplines d ON v.discipline_id = d.discipline_id
            """)
            return cur.fetchall()

def get_grade_matrix(group_id=None):
    """Спец-запрос для отчета Word (строки - студенты, столбцы - дисциплины)"""
    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            query = "SELECT student_id, full_name FROM students"
            params = []
            if group_id:
                query += " WHERE group_id = %s"
                params.append(group_id)
            query += " ORDER BY full_name"
            cur.execute(query, params)
            students = cur.fetchall()

            cur.execute("SELECT discipline_id, discipline_name FROM disciplines ORDER BY discipline_name")
            disciplines = cur.fetchall()

            cur.execute("""
                SELECT j.student_id, v.discipline_id, j.grade_value 
                FROM journal j JOIN vedomosti v ON j.vedomost_id = v.vedomost_id
            """)
            grades = cur.fetchall()

            matrix = {}
            for g in grades:
                if g['student_id'] not in matrix:
                    matrix[g['student_id']] = {}
                matrix[g['student_id']][g['discipline_id']] = g['grade_value']

            return students, disciplines, matrix

def add_grade(student_id, discipline_id, grade_value, work_type):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT vedomost_id FROM vedomosti WHERE discipline_id = %s LIMIT 1", (discipline_id,))
            row = cur.fetchone()
            if row:
                ved_id = row[0]
            else:
                cur.execute("SELECT group_id FROM students WHERE student_id = %s", (student_id,))
                grp_id = cur.fetchone()[0]
                cur.execute("INSERT INTO vedomosti (discipline_id, group_id, work_type, exam_date) VALUES (%s, %s, %s, CURRENT_DATE) RETURNING vedomost_id", (discipline_id, grp_id, work_type))
                ved_id = cur.fetchone()[0]
            
            cur.execute("""
                INSERT INTO journal (vedomost_id, student_id, grade_value) VALUES (%s, %s, %s)
                ON CONFLICT (vedomost_id, student_id) DO UPDATE SET grade_value = EXCLUDED.grade_value
            """, (ved_id, student_id, grade_value))
            conn.commit()
    return {"status": "ok"}
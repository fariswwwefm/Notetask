import os
import psycopg2
import psycopg2.extras

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "notetaskdb"),
    "user": os.getenv("DB_USER", "notetask"),
    "password": os.getenv("DB_PASSWORD", "notetask123"),
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

def query(sql, params=None, fetch=True):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            result = cur.fetchall() if fetch else None
        conn.commit()
        return result
    finally:
        conn.close()


# ---------- Subjects ----------
def get_subjects():
    return query("SELECT * FROM subjects ORDER BY name")


def add_subject(name, code, color):
    query(
        "INSERT INTO subjects (name, code, color) VALUES (%s, %s, %s)",
        (name, code, color),
        fetch=False,
    )


def update_subject(sid, name, code, color):
    query(
        "UPDATE subjects SET name=%s, code=%s, color=%s WHERE id=%s",
        (name, code, color, sid),
        fetch=False,
    )


def delete_subject(sid):
    query("DELETE FROM subjects WHERE id=%s", (sid,), fetch=False)

    # ---------- Assignments ----------
def get_assignments(subject_id=None):
    if subject_id:
        return query(
            "SELECT * FROM assignments WHERE subject_id=%s ORDER BY done, due_date",
            (subject_id,),
        )
    return query("SELECT * FROM assignments ORDER BY done, due_date")


def add_assignment(subject_id, title, description, due_date):
    query(
        "INSERT INTO assignments (subject_id, title, description, due_date) "
        "VALUES (%s, %s, %s, %s)",
        (subject_id, title, description, due_date),
        fetch=False,
    )


def set_assignment_done(aid, done):
    query("UPDATE assignments SET done=%s WHERE id=%s", (done, aid), fetch=False)


def delete_assignment(aid):
    query("DELETE FROM assignments WHERE id=%s", (aid,), fetch=False)


# ---------- Notes ----------
def get_notes(subject_id=None, search=""):
    sql = "SELECT * FROM notes WHERE 1=1"
    params = []
    if subject_id:
        sql += " AND subject_id=%s"
        params.append(subject_id)
    if search:
        sql += " AND (title ILIKE %s OR content ILIKE %s)"
        params += [f"%{search}%", f"%{search}%"]
    sql += " ORDER BY created_at DESC"
    return query(sql, tuple(params))


def add_note(subject_id, title, content):
    query(
        "INSERT INTO notes (subject_id, title, content) VALUES (%s, %s, %s)",
        (subject_id, title, content),
        fetch=False,
    )


def delete_note(nid):
    query("DELETE FROM notes WHERE id=%s", (nid,), fetch=False)


# ---------- Exams ----------
def get_exams(subject_id=None):
    if subject_id:
        return query(
            "SELECT * FROM exams WHERE subject_id=%s ORDER BY exam_date",
            (subject_id,),
        )
    return query("SELECT * FROM exams ORDER BY exam_date")


def add_exam(subject_id, exam_type, exam_date, location, notes):
    query(
        "INSERT INTO exams (subject_id, type, exam_date, location, notes) "
        "VALUES (%s, %s, %s, %s, %s)",
        (subject_id, exam_type, exam_date, location, notes),
        fetch=False,
    )


def delete_exam(eid):
    query("DELETE FROM exams WHERE id=%s", (eid,), fetch=False)
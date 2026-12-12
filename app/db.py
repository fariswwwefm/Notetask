import psycopg2
import psycopg2.extras

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "notetaskdb",
    "user": "notetask",
    "password": "notetask123",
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
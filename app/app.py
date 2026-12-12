import streamlit as st
from datetime import datetime, date, time
import db

st.set_page_config(page_title="NoteTask", layout="centered")

TEXT = {
    "ar": {
        "tab_home": "الرئيسية",
        "tab_subjects": "المواد",
        "tab_ocr": "التصوير الذكي",
        "tab_notes": "الملاحظات والاختبارات",
        "home_soon": "التنبيهات تجي في المهمة الجاية",
        "my_subjects": "موادي",
        "add_subject": "إضافة مادة جديدة",
        "subject_name": "اسم المادة",
        "subject_code": "رمز المادة",
        "subject_color": "لون المادة",
        "save_subject": "حفظ المادة",
        "enter_name": "اكتب اسم المادة",
        "delete": "حذف",
        "open": "فتح",
        "back": "رجوع للمواد",
        "no_subjects": "أضف مادة أولاً من تبويب المواد",
        "assignments": "الواجبات",
        "notes": "الملاحظات",
        "exams": "الاختبارات",
        "add_assignment": "إضافة واجب",
        "add_note": "إضافة ملاحظة",
        "add_exam": "إضافة اختبار",
        "title": "العنوان",
        "description": "الوصف",
        "content": "المحتوى",
        "due_date": "تاريخ التسليم",
        "due_time": "وقت التسليم",
        "exam_type": "نوع الاختبار",
        "exam_date": "تاريخ الاختبار",
        "exam_time": "وقت الاختبار",
        "location": "القاعة / المكان",
        "extra_notes": "ملاحظات",
        "save": "حفظ",
        "subject": "المادة",
        "search": "بحث",
        "all_subjects": "كل المواد",
        "none_yet": "لا يوجد شيء بعد",
        "type_mid": "ميد",
        "type_final": "فاينل",
        "type_quiz": "كويز",
        "ocr_soon": "OCR يجي لاحقاً",
    },
    "en": {
        "tab_home": "Home",
        "tab_subjects": "Subjects",
        "tab_ocr": "Smart Scan",
        "tab_notes": "Notes & Exams",
        "home_soon": "Alerts will be added in the next task",
        "my_subjects": "My Subjects",
        "add_subject": "Add a new subject",
        "subject_name": "Subject name",
        "subject_code": "Subject code",
        "subject_color": "Subject color",
        "save_subject": "Save subject",
        "enter_name": "Please enter the subject name",
        "delete": "Delete",
        "open": "Open",
        "back": "Back to subjects",
        "no_subjects": "Add a subject first from the Subjects tab",
        "assignments": "Assignments",
        "notes": "Notes",
        "exams": "Exams",
        "add_assignment": "Add assignment",
        "add_note": "Add note",
        "add_exam": "Add exam",
        "title": "Title",
        "description": "Description",
        "content": "Content",
        "due_date": "Due date",
        "due_time": "Due time",
        "exam_type": "Exam type",
        "exam_date": "Exam date",
        "exam_time": "Exam time",
        "location": "Room / Location",
        "extra_notes": "Notes",
        "save": "Save",
        "subject": "Subject",
        "search": "Search",
        "all_subjects": "All subjects",
        "none_yet": "Nothing here yet",
        "type_mid": "Midterm",
        "type_final": "Final",
        "type_quiz": "Quiz",
        "ocr_soon": "OCR coming soon",
    },
}

if "lang" not in st.session_state:
    st.session_state.lang = "ar"
if "open_subject" not in st.session_state:
    st.session_state.open_subject = None

choice = st.radio(
    "Language / اللغة",
    ["العربية", "English"],
    index=0 if st.session_state.lang == "ar" else 1,
    horizontal=True,
)
st.session_state.lang = "ar" if choice == "العربية" else "en"
lang = st.session_state.lang


def t(key):
    return TEXT[lang][key]


direction = "rtl" if lang == "ar" else "ltr"
align = "right" if lang == "ar" else "left"

st.markdown(
    f"""
    <style>
    .stApp {{ direction: {direction}; text-align: {align}; }}
    h1 {{ text-align: {align}; }}
    [data-testid="InputInstructions"] {{ display: none; }}
    [data-testid="stToolbar"] {{ display: none; }}
    [data-testid="stDecoration"] {{ display: none; }}
    footer {{ visibility: hidden; }}
    .subject-card {{
        background: rgba(255,255,255,0.04);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.25);
    }}
    .subject-card b {{ font-size: 1.05rem; }}
    .subject-card small {{ opacity: 0.7; }}
    .item-card {{
        background: rgba(255,255,255,0.04);
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 6px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("NoteTask")

subjects = db.get_subjects()
subj_map = {s["id"]: s for s in subjects}
EXAM_TYPES = {
    "Midterm": "type_mid",
    "Final": "type_final",
    "Quiz": "type_quiz",
}


def subject_label(s):
    return f"{s['name']} ({s['code']})" if s["code"] else s["name"]


def exam_type_label(value):
    return t(EXAM_TYPES[value]) if value in EXAM_TYPES else value


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M") if dt else "-"


def colored_border(subject_id):
    s = subj_map.get(subject_id)
    return s["color"] if s else "#888"


# ---------- Forms (reusable) ----------
def assignment_form(fixed_subject_id=None, key="asg"):
    with st.expander(t("add_assignment")):
        sid = fixed_subject_id
        if sid is None:
            sid = st.selectbox(
                t("subject"), list(subj_map.keys()),
                format_func=lambda i: subject_label(subj_map[i]),
                key=f"{key}_sid",
            )
        title = st.text_input(t("title"), key=f"{key}_title")
        desc = st.text_area(t("description"), key=f"{key}_desc")
        d = st.date_input(t("due_date"), key=f"{key}_d")
        tm = st.time_input(t("due_time"), value=time(23, 59), key=f"{key}_t")
        if st.button(t("save"), key=f"{key}_save"):
            if title.strip():
                db.add_assignment(sid, title.strip(), desc.strip(),
                                  datetime.combine(d, tm))
                st.rerun()
            else:
                st.warning(t("enter_name"))


def note_form(fixed_subject_id=None, key="note"):
    with st.expander(t("add_note")):
        sid = fixed_subject_id
        if sid is None:
            sid = st.selectbox(
                t("subject"), list(subj_map.keys()),
                format_func=lambda i: subject_label(subj_map[i]),
                key=f"{key}_sid",
            )
        title = st.text_input(t("title"), key=f"{key}_title")
        content = st.text_area(t("content"), key=f"{key}_content")
        if st.button(t("save"), key=f"{key}_save"):
            if title.strip():
                db.add_note(sid, title.strip(), content.strip())
                st.rerun()
            else:
                st.warning(t("enter_name"))


def exam_form(fixed_subject_id=None, key="exam"):
    with st.expander(t("add_exam")):
        sid = fixed_subject_id
        if sid is None:
            sid = st.selectbox(
                t("subject"), list(subj_map.keys()),
                format_func=lambda i: subject_label(subj_map[i]),
                key=f"{key}_sid",
            )
        etype = st.selectbox(
            t("exam_type"), list(EXAM_TYPES.keys()),
            format_func=exam_type_label, key=f"{key}_type",
        )
        d = st.date_input(t("exam_date"), key=f"{key}_d")
        tm = st.time_input(t("exam_time"), value=time(9, 0), key=f"{key}_t")
        loc = st.text_input(t("location"), key=f"{key}_loc")
        extra = st.text_area(t("extra_notes"), key=f"{key}_extra")
        if st.button(t("save"), key=f"{key}_save"):
            db.add_exam(sid, etype, datetime.combine(d, tm),
                        loc.strip(), extra.strip())
            st.rerun()


# ---------- Lists (reusable) ----------
def show_assignments(items, prefix):
    if not items:
        st.caption(t("none_yet"))
    for a in items:
        c_chk, c_info, c_del = st.columns([1, 8, 2], vertical_alignment="center")
        with c_chk:
            checked = st.checkbox("done", value=a["done"],
                                  key=f"{prefix}_chk{a['id']}",
                                  label_visibility="collapsed")
            if checked != a["done"]:
                db.set_assignment_done(a["id"], checked)
                st.rerun()
        with c_info:
            title = f"~~{a['title']}~~" if a["done"] else a["title"]
            st.markdown(
                f"<div class='item-card' style='border-{('right' if lang=='ar' else 'left')}:5px solid "
                f"{colored_border(a['subject_id'])}'>"
                f"<b>{a['title']}</b><br><small>{fmt(a['due_date'])}</small></div>"
                if not a["done"] else
                f"<div class='item-card' style='opacity:0.5; border-{('right' if lang=='ar' else 'left')}:5px solid "
                f"{colored_border(a['subject_id'])}'>"
                f"<s>{a['title']}</s><br><small>{fmt(a['due_date'])}</small></div>",
                unsafe_allow_html=True,
            )
        with c_del:
            if st.button(t("delete"), key=f"{prefix}_da{a['id']}", type="primary"):
                db.delete_assignment(a["id"])
                st.rerun()


def show_notes(items, prefix):
    if not items:
        st.caption(t("none_yet"))
    for n in items:
        c_info, c_del = st.columns([9, 2], vertical_alignment="center")
        with c_info:
            st.markdown(
                f"<div class='item-card' style='border-{('right' if lang=='ar' else 'left')}:5px solid "
                f"{colored_border(n['subject_id'])}'>"
                f"<b>{n['title']}</b><br>{n['content'] or ''}</div>",
                unsafe_allow_html=True,
            )
        with c_del:
            if st.button(t("delete"), key=f"{prefix}_dn{n['id']}", type="primary"):
                db.delete_note(n["id"])
                st.rerun()


def show_exams(items, prefix):
    if not items:
        st.caption(t("none_yet"))
    for e in items:
        c_info, c_del = st.columns([9, 2], vertical_alignment="center")
        with c_info:
            st.markdown(
                f"<div class='item-card' style='border-{('right' if lang=='ar' else 'left')}:5px solid "
                f"{colored_border(e['subject_id'])}'>"
                f"<b>{exam_type_label(e['type'])}</b> - {fmt(e['exam_date'])}<br>"
                f"<small>{e['location'] or ''} {e['notes'] or ''}</small></div>",
                unsafe_allow_html=True,
            )
        with c_del:
            if st.button(t("delete"), key=f"{prefix}_de{e['id']}", type="primary"):
                db.delete_exam(e["id"])
                st.rerun()


# ---------- Tabs ----------
tab_home, tab_subjects, tab_ocr, tab_notes = st.tabs(
    [t("tab_home"), t("tab_subjects"), t("tab_ocr"), t("tab_notes")]
)

with tab_home:
    st.info(t("home_soon"))

with tab_subjects:
    sid_open = st.session_state.open_subject

    if sid_open and sid_open in subj_map:
        # ----- صفحة المادة -----
        s = subj_map[sid_open]
        if st.button(t("back")):
            st.session_state.open_subject = None
            st.rerun()
        st.markdown(
            f"<div class='subject-card' style='border:3px solid {s['color']};'>"
            f"<b>{s['name']}</b><br><small>{s['code'] or ''}</small></div>",
            unsafe_allow_html=True,
        )
        st.subheader(t("assignments"))
        assignment_form(sid_open, key="sp_asg")
        show_assignments(db.get_assignments(sid_open), "sp")

        st.subheader(t("notes"))
        note_form(sid_open, key="sp_note")
        show_notes(db.get_notes(sid_open), "sp")

        st.subheader(t("exams"))
        exam_form(sid_open, key="sp_exam")
        show_exams(db.get_exams(sid_open), "sp")
    else:
        # ----- قائمة المواد -----
        st.subheader(t("my_subjects"))

        with st.expander(t("add_subject")):
            name = st.text_input(t("subject_name"))
            code = st.text_input(t("subject_code"))
            color = st.color_picker(t("subject_color"), "#3b82f6")
            if st.button(t("save_subject")):
                if name.strip():
                    db.add_subject(name.strip(), code.strip(), color)
                    st.rerun()
                else:
                    st.warning(t("enter_name"))

        for s in subjects:
            col_card, col_open, col_btn = st.columns(
                [6, 2, 2], vertical_alignment="center"
            )
            with col_card:
                st.markdown(
                    f"""
                    <div class="subject-card" style="border:3px solid {s['color']};">
                        <b>{s['name']}</b><br><small>{s['code'] or ''}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_open:
                if st.button(t("open"), key=f"open{s['id']}"):
                    st.session_state.open_subject = s["id"]
                    st.rerun()
            with col_btn:
                if st.button(t("delete"), key=f"del{s['id']}", type="primary"):
                    db.delete_subject(s["id"])
                    st.rerun()

with tab_ocr:
    st.info(t("ocr_soon"))

with tab_notes:
    if not subjects:
        st.info(t("no_subjects"))
    else:
        sub_notes, sub_exams = st.tabs([t("notes"), t("exams")])

        with sub_notes:
            note_form(key="gn")
            f1, f2 = st.columns(2)
            filter_id = f1.selectbox(
                t("subject"), [None] + list(subj_map.keys()),
                format_func=lambda i: t("all_subjects") if i is None
                else subject_label(subj_map[i]),
                key="gn_filter",
            )
            search = f2.text_input(t("search"), key="gn_search")
            show_notes(db.get_notes(filter_id, search), "gn")

        with sub_exams:
            exam_form(key="ge")
            show_exams(db.get_exams(), "ge")
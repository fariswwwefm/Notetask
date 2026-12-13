import streamlit as st
from datetime import datetime, time
import db
import ocr

st.set_page_config(page_title="NoteTask", layout="centered")

TEXT = {
    "ar": {
        "tab_home": "الرئيسية",
        "tab_subjects": "المواد",
        "tab_ocr": "التصوير الذكي",
        "tab_notes": "الملاحظات والاختبارات",
        "my_subjects": "موادي",
        "add_subject": "إضافة مادة جديدة",
        "subject_name": "اسم المادة",
        "subject_code": "رمز المادة",
        "subject_color": "لون المادة",
        "save_subject": "حفظ المادة",
        "enter_name": "اكتب العنوان أو الاسم",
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
        "alerts": "التنبيهات",
        "no_alerts": "لا توجد تنبيهات، كل شي تمام",
        "upcoming": "المهام القادمة",
        "assignment_word": "واجب",
        "exam_word": "اختبار",
        "due": "الموعد",
        "overdue": "متأخر",
        "ocr_upload": "ارفع صورة الواجب أو الإعلان",
        "ocr_extracted": "النص المستخرج",
        "ocr_reading": "جاري قراءة الصورة...",
        "ocr_no_subject": "ما قدرت أحدد المادة، اختارها يدوياً",
        "ocr_suggested": "تم اقتراح المادة تلقائياً",
        "ocr_no_date": "ما لقيت تاريخ، حدده يدوياً",
        "ocr_saved": "تم حفظ الواجب",
        "ocr_add_subject_first": "أضف مادة أولاً من تبويب المواد",
    },
    "en": {
        "tab_home": "Home",
        "tab_subjects": "Subjects",
        "tab_ocr": "Smart Scan",
        "tab_notes": "Notes & Exams",
        "my_subjects": "My Subjects",
        "add_subject": "Add a new subject",
        "subject_name": "Subject name",
        "subject_code": "Subject code",
        "subject_color": "Subject color",
        "save_subject": "Save subject",
        "enter_name": "Please enter a title or name",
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
        "alerts": "Alerts",
        "no_alerts": "No alerts, you are all caught up",
        "upcoming": "Upcoming tasks",
        "assignment_word": "Assignment",
        "exam_word": "Exam",
        "due": "Due",
        "overdue": "Overdue",
        "ocr_upload": "Upload an assignment or announcement image",
        "ocr_extracted": "Extracted text",
        "ocr_reading": "Reading the image...",
        "ocr_no_subject": "Could not detect the subject, please choose it",
        "ocr_suggested": "Subject suggested automatically",
        "ocr_no_date": "No date found, please set it manually",
        "ocr_saved": "Assignment saved",
        "ocr_add_subject_first": "Add a subject first from the Subjects tab",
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
side = "right" if lang == "ar" else "left"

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
EXAM_TYPES = {"Midterm": "type_mid", "Final": "type_final", "Quiz": "type_quiz"}


def subject_label(s):
    return f"{s['name']} ({s['code']})" if s["code"] else s["name"]


def exam_type_label(value):
    return t(EXAM_TYPES[value]) if value in EXAM_TYPES else value


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M") if dt else "-"


def colored_border(subject_id):
    s = subj_map.get(subject_id)
    return s["color"] if s else "#888"
def time_picker(label, default, key):
    """اختيار الوقت بنظام 12 ساعة مع AM/PM."""
    st.caption(label)
    h24 = default.hour
    ampm_default = 0 if h24 < 12 else 1
    h12_default = h24 % 12 or 12

    c1, c2, c3 = st.columns(3)
    h = c1.selectbox("h", list(range(1, 13)), index=h12_default - 1,
                     key=f"{key}_h", label_visibility="collapsed")
    m = c2.selectbox("m", list(range(0, 60, 5)),
                     index=min(default.minute // 5, 11),
                     format_func=lambda x: f"{x:02d}",
                     key=f"{key}_m", label_visibility="collapsed")
    p = c3.selectbox("p", ["AM", "PM"], index=ampm_default,
                     key=f"{key}_p", label_visibility="collapsed")

    hour = h % 12 + (12 if p == "PM" else 0)
    return time(hour, m)

# ---------- Forms ----------
def subject_picker(fixed_subject_id, key):
    if fixed_subject_id is not None:
        return fixed_subject_id
    return st.selectbox(
        t("subject"), list(subj_map.keys()),
        format_func=lambda i: subject_label(subj_map[i]),
        key=f"{key}_sid",
    )


def assignment_form(fixed_subject_id, key):
    with st.expander(t("add_assignment")):
        sid = subject_picker(fixed_subject_id, key)
        title = st.text_input(t("title"), key=f"{key}_title")
        desc = st.text_area(t("description"), key=f"{key}_desc")
        d = st.date_input(t("due_date"), key=f"{key}_d")
        tm = time_picker(t("due_time"), time(23, 59), f"{key}_t")
        if st.button(t("save"), key=f"{key}_save"):
            if title.strip():
                db.add_assignment(sid, title.strip(), desc.strip(),
                                  datetime.combine(d, tm))
                st.rerun()
            else:
                st.warning(t("enter_name"))


def note_form(fixed_subject_id, key):
    with st.expander(t("add_note")):
        sid = subject_picker(fixed_subject_id, key)
        title = st.text_input(t("title"), key=f"{key}_title")
        content = st.text_area(t("content"), key=f"{key}_content")
        if st.button(t("save"), key=f"{key}_save"):
            if title.strip():
                db.add_note(sid, title.strip(), content.strip())
                st.rerun()
            else:
                st.warning(t("enter_name"))


def exam_form(fixed_subject_id, key):
    with st.expander(t("add_exam")):
        sid = subject_picker(fixed_subject_id, key)
        etype = st.selectbox(
            t("exam_type"), list(EXAM_TYPES.keys()),
            format_func=exam_type_label, key=f"{key}_type",
        )
        d = st.date_input(t("exam_date"), key=f"{key}_d")
        tm = time_picker(t("exam_time"), time(9, 0), f"{key}_t")
        loc = st.text_input(t("location"), key=f"{key}_loc")
        extra = st.text_area(t("extra_notes"), key=f"{key}_extra")
        if st.button(t("save"), key=f"{key}_save"):
            db.add_exam(sid, etype, datetime.combine(d, tm),
                        loc.strip(), extra.strip())
            st.rerun()


# ---------- Lists ----------
def show_assignments(items, prefix):
    if not items:
        st.caption(t("none_yet"))
    for a in items:
        c_chk, c_info, c_del = st.columns([1, 8, 2], vertical_alignment="center")
        color = colored_border(a["subject_id"])
        with c_chk:
            checked = st.checkbox("done", value=a["done"],
                                  key=f"{prefix}_chk{a['id']}",
                                  label_visibility="collapsed")
            if checked != a["done"]:
                db.set_assignment_done(a["id"], checked)
                st.rerun()
        with c_info:
            title = f"<s>{a['title']}</s>" if a["done"] else f"<b>{a['title']}</b>"
            opacity = "0.5" if a["done"] else "1"
            st.markdown(
                f"<div class='item-card' style='opacity:{opacity}; "
                f"border-{side}:5px solid {color}'>"
                f"{title}<br><small>{fmt(a['due_date'])}</small></div>",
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
                f"<div class='item-card' style='border-{side}:5px solid "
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
                f"<div class='item-card' style='border-{side}:5px solid "
                f"{colored_border(e['subject_id'])}'>"
                f"<b>{exam_type_label(e['type'])}</b> - {fmt(e['exam_date'])}<br>"
                f"<small>{e['location'] or ''} {e['notes'] or ''}</small></div>",
                unsafe_allow_html=True,
            )
        with c_del:
            if st.button(t("delete"), key=f"{prefix}_de{e['id']}", type="primary"):
                db.delete_exam(e["id"])
                st.rerun()


# ---------- Alerts ----------
def build_alerts():
    now = datetime.now()
    critical, soon = [], []

    for a in db.get_assignments():
        if a["done"] or not a["due_date"]:
            continue
        hours = (a["due_date"] - now).total_seconds() / 3600
        item = (t("assignment_word"), a["title"], a["due_date"], a["subject_id"], hours)
        if hours < 24:
            critical.append(item)
        elif hours <= 72:
            soon.append(item)

    for e in db.get_exams():
        hours = (e["exam_date"] - now).total_seconds() / 3600
        if hours < 0:
            continue
        item = (t("exam_word"), exam_type_label(e["type"]), e["exam_date"],
                e["subject_id"], hours)
        if hours < 24:
            critical.append(item)
        elif hours <= 72:
            soon.append(item)

    return critical, soon


def alert_text(item):
    kind, title, when, sid, hours = item
    s = subj_map.get(sid)
    sname = s["name"] if s else ""
    status = f" ({t('overdue')})" if hours < 0 else ""
    return f"**{kind}:** {title} | {sname} | {t('due')}: {fmt(when)}{status}"


# ---------- Tabs ----------
tab_home, tab_subjects, tab_ocr, tab_notes = st.tabs(
    [t("tab_home"), t("tab_subjects"), t("tab_ocr"), t("tab_notes")]
)

with tab_home:
    st.subheader(t("alerts"))
    critical, soon = build_alerts()

    if not critical and not soon:
        st.success(t("no_alerts"))
    for item in sorted(critical, key=lambda x: x[4]):
        st.error(alert_text(item))
    for item in sorted(soon, key=lambda x: x[4]):
        st.warning(alert_text(item))

    st.subheader(t("upcoming"))
    pending = [a for a in db.get_assignments() if not a["done"]]
    show_assignments(pending, "home")

with tab_subjects:
    sid_open = st.session_state.open_subject

    if sid_open and sid_open in subj_map:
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
        assignment_form(sid_open, "sp_asg")
        show_assignments(db.get_assignments(sid_open), "sp")

        st.subheader(t("notes"))
        note_form(sid_open, "sp_note")
        show_notes(db.get_notes(sid_open), "sp")

        st.subheader(t("exams"))
        exam_form(sid_open, "sp_exam")
        show_exams(db.get_exams(sid_open), "sp")
    else:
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
    if not subjects:
        st.info(t("ocr_add_subject_first"))
    else:
        img_file = st.file_uploader(
            t("ocr_upload"), type=["png", "jpg", "jpeg"], key="ocr_file"
        )
        if img_file is not None:
            st.image(img_file)

            img_key = hash(img_file.getvalue())
            if st.session_state.get("ocr_name") != img_key:
                img_file.seek(0)
                with st.spinner(t("ocr_reading")):
                    text = ocr.extract_text(img_file)
                st.session_state.ocr_name = img_key
                st.session_state.ocr_text = text
                st.session_state.ocr_sid = ocr.match_subject(text, subjects)
                st.session_state.ocr_title = ocr.guess_title(text)
                st.session_state.ocr_desc = ocr.guess_description(
                    text, st.session_state.ocr_title)
                st.session_state.ocr_date = ocr.find_date(text)
                st.session_state.ocr_time = ocr.find_time(text)
                # نفرّغ حقول النموذج عشان تاخذ القيم الجديدة
                for k in ("ocr_title_in", "ocr_sel", "ocr_date_in",
                        "ocr_desc_in", "ocr_time_in_h", "ocr_time_in_m",
                        "ocr_time_in_p"):
                    if k in st.session_state:
                        del st.session_state[k]

                st.text_area(t("ocr_extracted"),
                            value=st.session_state.ocr_text, height=120,
                            disabled=True)

                if st.session_state.ocr_sid:
                    st.success(t("ocr_suggested"))
                else:
                    st.warning(t("ocr_no_subject"))
                if not st.session_state.ocr_date:
                    st.warning(t("ocr_no_date"))

                ids = list(subj_map.keys())
                default_idx = (ids.index(st.session_state.ocr_sid)
                            if st.session_state.ocr_sid in ids else 0)
                o_sid = st.selectbox(
                    t("subject"), ids, index=default_idx,
                    format_func=lambda i: subject_label(subj_map[i]),
                    key="ocr_sel",
                )
                o_title = st.text_input(t("title"),
                                        value=st.session_state.ocr_title,
                                        key="ocr_title_in")
                o_desc = st.text_area(t("description"),
                        value=st.session_state.ocr_desc,
                        key="ocr_desc_in")
            o_date = st.date_input(
                t("due_date"),
                value=st.session_state.ocr_date or datetime.now().date(),
                key="ocr_date_in",
            )
            o_time = time_picker(
                t("due_time"),
                st.session_state.ocr_time or time(23, 59),
                "ocr_time_in",
            )

            if st.button(t("save"), key="ocr_save"):
                if o_title.strip():
                    db.add_assignment(o_sid, o_title.strip(), o_desc.strip(),
                                      datetime.combine(o_date, o_time))
                    st.success(t("ocr_saved"))
                else:
                    st.warning(t("enter_name"))

with tab_notes:
    if not subjects:
        st.info(t("no_subjects"))
    else:
        sub_notes, sub_exams = st.tabs([t("notes"), t("exams")])

        with sub_notes:
            note_form(None, "gn")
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
            exam_form(None, "ge")
            show_exams(db.get_exams(), "ge")
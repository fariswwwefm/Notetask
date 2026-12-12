import streamlit as st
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
        "ocr_soon": "OCR يجي لاحقاً",
        "notes_soon": "الملاحظات والاختبارات تجي لاحقاً",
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
        "ocr_soon": "OCR coming soon",
        "notes_soon": "Notes and exams coming soon",
    },
}

if "lang" not in st.session_state:
    st.session_state.lang = "ar"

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
    /* اتجاه الصفحة */
    .stApp {{ direction: {direction}; text-align: {align}; }}
    h1 {{ text-align: {align}; }}

    /* إخفاء Press Enter to apply */
    [data-testid="InputInstructions"] {{ display: none; }}

    /* إخفاء زر Deploy والقائمة */
    [data-testid="stToolbar"] {{ display: none; }}
    [data-testid="stDecoration"] {{ display: none; }}
    footer {{ visibility: hidden; }}

    /* بطاقة المادة */
    .subject-card {{
        background: rgba(255,255,255,0.04);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.25);
    }}
    .subject-card b {{ font-size: 1.05rem; }}
    .subject-card small {{ opacity: 0.7; }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("NoteTask")

tab_home, tab_subjects, tab_ocr, tab_notes = st.tabs(
    [t("tab_home"), t("tab_subjects"), t("tab_ocr"), t("tab_notes")]
)

with tab_home:
    st.info(t("home_soon"))

with tab_subjects:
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

    for s in db.get_subjects():
        col_card, col_btn = st.columns([5, 1], vertical_alignment="center")
        with col_card:
            st.markdown(
                f"""
                <div class="subject-card" style="border:3px solid {s['color']};">
                    <b>{s['name']}</b><br><small>{s['code'] or ''}</small>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_btn:
            if st.button(t("delete"), key=f"del{s['id']}", type="primary"):
                db.delete_subject(s["id"])
                st.rerun()

with tab_ocr:
    st.info(t("ocr_soon"))

with tab_notes:
    st.info(t("notes_soon"))
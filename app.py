"""
app.py
------
Main entry point for the Student Management System.
Run with: streamlit run app.py
"""
import os
import sys
from dataclasses import asdict, is_dataclass
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from services.student_manager import StudentManager
from ui.pages import (
    page_add_student,
    page_delete_student,
    page_filter,
    page_search,
    page_update_student,
)

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    import plotly.express as px
except ImportError:
    px = None

st.set_page_config(
    page_title="SMS Pro | Student Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .stApp {
            background-color: #060913;
            background-image:
                radial-gradient(at 0% 0%, rgba(6, 182, 212, 0.14) 0px, transparent 45%),
                radial-gradient(at 100% 0%, rgba(139, 92, 246, 0.14) 0px, transparent 45%),
                radial-gradient(at 50% 100%, rgba(59, 130, 246, 0.10) 0px, transparent 50%);
            color: #F8FAFC;
        }

        [data-testid="stSidebar"] {
            background: rgba(9, 13, 26, 0.94);
            border-right: 1px solid rgba(255, 255, 255, 0.06);
        }
        [data-testid="stSidebar"] * {
            color: #E2E8F0 !important;
        }

        div[role="radiogroup"] > label {
            background: rgba(30, 41, 59, 0.42);
            padding: 13px 16px;
            min-height: 48px;
            border-radius: 13px;
            margin-bottom: 10px;
            border: 1px solid rgba(255, 255, 255, 0.07);
            transition: all 0.2s ease;
        }
        div[role="radiogroup"] > label p {
            font-size: 0.98rem !important;
            font-weight: 600 !important;
        }
        div[role="radiogroup"] > label:hover {
            background: linear-gradient(90deg, rgba(6, 182, 212, 0.20), rgba(59, 130, 246, 0.14));
            border-color: rgba(56, 189, 248, 0.5);
            transform: translateX(2px);
        }

        .bento-card {
            background: linear-gradient(145deg, rgba(17, 25, 46, 0.88) 0%, rgba(11, 17, 32, 0.96) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 20px;
            box-shadow: 0 10px 28px -10px rgba(0, 0, 0, 0.6);
            transition: transform 0.25s ease, border-color 0.25s ease;
        }
        .bento-card:hover {
            transform: translateY(-4px);
            border-color: rgba(6, 182, 212, 0.5);
        }
        .bento-label {
            font-size: 0.78rem;
            color: #94A3B8;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .bento-number {
            font-size: 2rem;
            font-weight: 800;
            color: #FFFFFF;
            margin: 6px 0;
        }
        .bento-badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
            background: rgba(6, 182, 212, 0.16);
            color: #38BDF8;
        }

        .performer-card {
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 14px;
            padding: 14px 16px;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        /* Larger action & form buttons across the app */
        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-secondary"] {
            background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
            padding: 0.72rem 1.35rem !important;
            min-height: 48px !important;
            box-shadow: 0 8px 20px -6px rgba(6, 182, 212, 0.45) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover,
        [data-testid="stBaseButton-primary"]:hover,
        [data-testid="stBaseButton-secondary"]:hover {
            transform: translateY(-2px) !important;
            filter: brightness(1.07) !important;
            box-shadow: 0 12px 24px -6px rgba(59, 130, 246, 0.55) !important;
        }

        [data-testid="stDataFrame"], .stForm {
            background: rgba(13, 20, 38, 0.78);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 14px;
        }

        h1, h2, h3, h4 {
            color: #F8FAFC !important;
            font-weight: 700;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)


def _student_to_dict(student):
    if isinstance(student, dict):
        raw = student
    elif is_dataclass(student) and not isinstance(student, type):
        raw = asdict(student)
    elif hasattr(student, "to_dict") and callable(student.to_dict):
        raw = student.to_dict()
    elif hasattr(student, "__dict__"):
        raw = vars(student)
    else:
        raw = {"value": student}

    cleaned = {}
    for key, val in raw.items():
        clean_key = str(key).lstrip("_")
        if isinstance(val, (str, int, float, bool)) or val is None:
            cleaned[clean_key] = val
        else:
            cleaned[clean_key] = str(val)
    return cleaned


def _safe_float(val):
    try:
        if val is None or str(val).strip() == "":
            return None
        return float(val)
    except (ValueError, TypeError):
        return None


@st.cache_resource
def get_manager():
    return StudentManager()


def page_dashboard(manager):
    today_str = datetime.now().strftime("%B %d, %Y")

    st.markdown(
        f"""
        <div style="background: linear-gradient(120deg, rgba(6,182,212,0.18) 0%, rgba(59,130,246,0.12) 55%, rgba(139,92,246,0.16) 100%);
                    border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; padding: 22px 28px;
                    margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
            <div>
                <span style="background: rgba(6,182,212,0.2); color: #38BDF8; padding: 4px 12px; border-radius: 999px;
                             font-size: 0.74rem; font-weight: 700;">ACADEMIC COMMAND CENTER</span>
                <h1 style="margin: 8px 0 4px 0; font-size: 1.9rem;">Student Analytics Dashboard</h1>
                <p style="margin: 0; color: #94A3B8; font-size: 0.92rem;">
                    Real-time enrollment metrics, performance trends, and student directory.
                </p>
            </div>
            <div style="background: rgba(15,23,42,0.65); padding: 10px 16px; border-radius: 12px;
                        border: 1px solid rgba(255,255,255,0.08);">
                <div style="font-size: 0.72rem; color: #64748B; font-weight: 700;">DATE</div>
                <div style="font-size: 0.95rem; color: #E2E8F0; font-weight: 700;">{today_str}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Large quick-action bar right on the dashboard
    act1, act2, act3, act4 = st.columns([1.4, 1.2, 1.2, 1.2])
    with act1:
        if st.button("➕ Add New Student", key="dash_add_student_btn", use_container_width=True):
            st.session_state["nav_choice"] = "Add Student"
            st.rerun()
    with act2:
        if st.button("✏️ Update Record", key="dash_update_student_btn", use_container_width=True):
            st.session_state["nav_choice"] = "Update Student"
            st.rerun()
    with act3:
        if st.button("🔍 Search Students", key="dash_search_btn", use_container_width=True):
            st.session_state["nav_choice"] = "Search"
            st.rerun()
    with act4:
        if st.button("🎛️ Filter Records", key="dash_filter_btn", use_container_width=True):
            st.session_state["nav_choice"] = "Filter"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    students = manager.list_students()
    if not students:
        st.info("Abhi koi student record nahi hai. 'Add New Student' button par click kar ke record shamil karein.")
        return

    rows = [_student_to_dict(s) for s in students]
    all_keys = []
    for r in rows:
        for k in r.keys():
            if k not in all_keys:
                all_keys.append(k)

    normalized_rows = [{k: r.get(k, "") for k in all_keys} for r in rows]

    perf_col = next(
        (c for c in ["gpa", "cgpa", "marks", "score", "percentage"] if c in all_keys),
        None,
    )
    cat_col = next(
        (c for c in ["course", "department", "major", "program", "grade", "class"] if c in all_keys),
        None,
    )
    age_col = "age" if "age" in all_keys else None
    name_col = next(
        (c for c in ["name", "student_name", "full_name"] if c in all_keys),
        all_keys[0] if all_keys else None,
    )

    total_students = len(normalized_rows)

    perf_values = [
        (_safe_float(r.get(perf_col)), str(r.get(name_col, "Student")), str(r.get(cat_col, "Active")), r)
        for r in normalized_rows
        if perf_col
    ]
    valid_perf = [item for item in perf_values if item[0] is not None]

    avg_perf = f"{sum(x[0] for x in valid_perf) / len(valid_perf):.2f}" if valid_perf else "Active"
    categories = [str(r.get(cat_col)) for r in normalized_rows if cat_col and r.get(cat_col) not in (None, "")]
    unique_cats = len(set(categories)) if cat_col else "All"

    age_values = [_safe_float(r.get(age_col)) for r in normalized_rows if age_col]
    valid_ages = [a for a in age_values if a is not None]
    avg_age = (
        f"{sum(valid_ages) / len(valid_ages):.1f} yrs"
        if valid_ages
        else (f"{max(x[0] for x in valid_perf):.2f}" if valid_perf else "Synced")
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"""
            <div class="bento-card">
                <div class="bento-label">Total Students</div>
                <div class="bento-number">{total_students}</div>
                <span class="bento-badge">Enrolled Records</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="bento-card">
                <div class="bento-label">Average {perf_col.upper() if perf_col else 'Standing'}</div>
                <div class="bento-number">{avg_perf}</div>
                <span class="bento-badge">Academic Metric</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="bento-card">
                <div class="bento-label">Active {cat_col.title() + 's' if cat_col else 'Programs'}</div>
                <div class="bento-number">{unique_cats}</div>
                <span class="bento-badge">Cohort Groups</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"""
            <div class="bento-card">
                <div class="bento-label">{'Average Age' if age_col else 'Top Score'}</div>
                <div class="bento-number">{avg_age}</div>
                <span class="bento-badge">Live Summary</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_mid, col_right = st.columns([1.15, 1.15, 0.9])

    with col_left:
        st.markdown("#### Program Breakdown")
        if categories and pd is not None and px is not None:
            cat_df = pd.Series(categories).value_counts().reset_index()
            cat_df.columns = [cat_col.title(), "Count"]
            fig = px.pie(
                cat_df,
                names=cat_col.title(),
                values="Count",
                hole=0.6,
                color_discrete_sequence=["#06B6D4", "#8B5CF6", "#3B82F6", "#10B981", "#F59E0B"],
            )
            fig.update_layout(
                paper_bgcolor="rgba(15,23,42,0.55)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E2E8F0"),
                margin=dict(t=20, b=20, l=10, r=10),
                height=320,
            )
            st.plotly_chart(fig, use_container_width=True)
        elif categories and pd is not None:
            cat_df = pd.Series(categories).value_counts()
            st.bar_chart(cat_df, height=300)
        else:
            st.info("Category data unavailable for chart.")

    with col_mid:
        st.markdown("#### Performance Curve")
        if valid_perf and pd is not None and px is not None:
            top_items = sorted(valid_perf, key=lambda x: x[0], reverse=True)[:10]
            perf_df = pd.DataFrame(
                [{"Student": x[1], perf_col.upper(): x[0]} for x in top_items]
            )
            fig_bar = px.bar(
                perf_df,
                x="Student",
                y=perf_col.upper(),
                color=perf_col.upper(),
                color_continuous_scale=["#3B82F6", "#06B6D4"],
            )
            fig_bar.update_layout(
                paper_bgcolor="rgba(15,23,42,0.55)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E2E8F0"),
                coloraxis_showscale=False,
                margin=dict(t=20, b=20, l=10, r=10),
                height=320,
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        elif valid_perf and pd is not None:
            top_items = sorted(valid_perf, key=lambda x: x[0], reverse=True)[:10]
            perf_df = pd.DataFrame(
                [{"Student": x[1], perf_col.upper(): x[0]} for x in top_items]
            ).set_index("Student")
            st.bar_chart(perf_df, height=300)
        else:
            st.info("Numeric performance column not found.")

    with col_right:
        st.markdown("#### Top Spotlight")
        medals = ["1st", "2nd", "3rd", "4th"]
        spotlight_source = (
            [x[3] for x in sorted(valid_perf, key=lambda x: x[0], reverse=True)[:4]]
            if valid_perf
            else normalized_rows[:4]
        )
        for idx, rec in enumerate(spotlight_source):
            s_name = rec.get(name_col, "Student") if name_col else "Student"
            s_cat = rec.get(cat_col, "Active") if cat_col else "Active"
            s_val = rec.get(perf_col, "Enrolled") if perf_col else "Enrolled"
            rank_label = medals[idx] if idx < len(medals) else f"#{idx + 1}"
            st.markdown(
                f"""
                <div class="performer-card">
                    <div>
                        <div style="font-weight: 700; color: #F8FAFC; font-size: 0.92rem;">{rank_label} · {s_name}</div>
                        <div style="font-size: 0.76rem; color: #94A3B8;">{s_cat}</div>
                    </div>
                    <span class="bento-badge">{s_val}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Student Directory")

    search_col, filter_col, export_col = st.columns([2.4, 1.4, 1.2])
    with search_col:
        query = st.text_input(
            "Search students",
            placeholder="Search by name, ID, or keyword...",
            label_visibility="collapsed",
        )
    with filter_col:
        if cat_col and categories:
            options = ["All " + cat_col.title() + "s"] + sorted(set(categories))
            selected_cat = st.selectbox("Filter category", options, label_visibility="collapsed")
        else:
            selected_cat = None

    filtered_rows = normalized_rows
    if selected_cat and not selected_cat.startswith("All "):
        filtered_rows = [r for r in filtered_rows if str(r.get(cat_col, "")) == selected_cat]
    if query:
        q_lower = query.lower()
        filtered_rows = [
            r for r in filtered_rows if any(q_lower in str(v).lower() for v in r.values())
        ]

    with export_col:
        if pd is not None:
            csv_bytes = pd.DataFrame(filtered_rows).to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇ Export CSV",
                data=csv_bytes,
                file_name="students_report.csv",
                mime="text/csv",
                use_container_width=True,
            )

    if pd is not None:
        st.dataframe(pd.DataFrame(filtered_rows), use_container_width=True, hide_index=True)
    else:
        st.dataframe(filtered_rows, use_container_width=True)


manager = get_manager()

if "nav_choice" not in st.session_state:
    st.session_state["nav_choice"] = "Dashboard"

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 12px 8px; text-align: center;">
            <div style="font-size: 1.3rem; font-weight: 800; color: #FFFFFF;">SMS PRO</div>
            <div style="font-size: 0.75rem; color: #94A3B8 !important;">Student Management System</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")

    total = len(manager.list_students())
    st.markdown(
        f"""
        <div style="background: rgba(6, 182, 212, 0.12); border: 1px solid rgba(6, 182, 212, 0.3);
                    border-radius: 12px; padding: 12px; text-align: center; margin-bottom: 14px;">
            <div style="font-size: 0.74rem; color: #94A3B8 !important; font-weight: 700;">TOTAL STUDENTS</div>
            <div style="font-size: 1.5rem; font-weight: 800; color: #38BDF8 !important;">{total}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav = st.radio(
        "Navigation",
        options=[
            "Dashboard",
            "Add Student",
            "Update Student",
            "Delete Student",
            "Search",
            "Filter",
        ],
        key="nav_choice",
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; font-size:0.72rem; color:#64748B !important;'>Built with Python OOP + Streamlit</div>",
        unsafe_allow_html=True,
    )

page_map = {
    "Dashboard": page_dashboard,
    "Add Student": page_add_student,
    "Update Student": page_update_student,
    "Delete Student": page_delete_student,
    "Search": page_search,
    "Filter": page_filter,
}

page_map[nav](manager)

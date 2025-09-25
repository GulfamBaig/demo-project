# streamlit_school_demo.py
import streamlit as st
import pandas as pd
import os
from datetime import date
from dotenv import load_dotenv

load_dotenv()

# --- Config / Paths ---
STUDENTS_FILE = "students.csv"
MARKS_FILE = "marks.csv"
ATTENDANCE_FOLDER = "attendance_records"
os.makedirs(ATTENDANCE_FOLDER, exist_ok=True)

# --- Utilities ---
@st.cache_data
def load_students():
    return pd.read_csv(STUDENTS_FILE, dtype=str)

@st.cache_data
def load_marks():
    return pd.read_csv(MARKS_FILE, dtype=str)

def save_attendance(df, class_name, att_date):
    fname = f"{ATTENDANCE_FOLDER}/attendance_{class_name}_{att_date}.csv"
    df.to_csv(fname, index=False)
    return fname

def send_sms_simulation(phone, message):
    # Simulation only — replace with Twilio code to send real SMS
    st.info(f"SIMULATED SMS to {phone}: {message}")

# --- App UI ---
st.set_page_config(page_title="School Demo", layout="wide")
st.title("🏫 School Management Demo (Streamlit)")

# Sidebar: choose role
role = st.sidebar.selectbox("Open as", ["Admin / Teacher", "Parent Demo", "Demo Presentation"])

students = load_students()
marks = load_marks()

if role == "Admin / Teacher":
    st.header("Dashboard")
    # simple KPIs
    total_students = len(students)
    classes = students["class"].nunique()
    st.metric("Total students", total_students)
    st.metric("Total classes", classes)

    # Show class wise
    st.subheader("Students by Class")
    st.dataframe(students.groupby(["class","section"]).size().reset_index(name="count"))

    st.subheader("Attendance Module (Demo)")
    col1, col2 = st.columns([2,1])
    with col1:
        sel_class = st.selectbox("Select class", sorted(students["class"].unique()))
        sel_section = st.selectbox("Select section", sorted(students[students["class"]==sel_class]["section"].unique()))
        cls_students = students[(students["class"]==sel_class) & (students["section"]==sel_section)].copy()
        cls_students["present"] = True  # default all present
        # convert present column to checkboxes UI
        for i, row in cls_students.iterrows():
            checked = st.checkbox(f"{row['student_id']} - {row['first_name']} {row['last_name']}", value=True, key=row['student_id'])
            cls_students.at[i, "present"] = checked

        if st.button("Save Attendance & Notify Absent"):
            today = date.today().isoformat()
            att_file = save_attendance(cls_students[["student_id","first_name","last_name","present"]], f"{sel_class}_{sel_section}", today)
            st.success(f"Attendance saved: {att_file}")

            # notify absent parents (simulation)
            absent = cls_students[cls_students["present"]==False]
            if absent.empty:
                st.info("No absent students today.")
            else:
                st.warning(f"{len(absent)} students absent. Sending notifications (simulation).")
                for _, a in absent.iterrows():
                    parent_phone = a.get("parent_phone", "N/A")
                    message = f"Dear parent, your child {a['first_name']} {a['last_name']} is absent on {today}."
                    send_sms_simulation(parent_phone, message)

    with col2:
        st.subheader("Recent Attendance Files")
        files = sorted(os.listdir(ATTENDANCE_FOLDER), reverse=True)
        for f in files[:10]:
            st.write(f)

    st.subheader("Quick Reports")
    if st.button("Generate simple fee/attendance report (demo)"):
        st.info("Report generated — you can export to Excel in real project (demo).")

elif role == "Parent Demo":
    st.header("Parent Login (Demo)")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        matched = students[(students["username"]==username) & (students["password"]==password)]
        if matched.empty:
            st.error("Login failed (demo credentials mismatch). Try aisha/pwd123 etc.")
        else:
            st.success("Login success!")
            student = matched.iloc[0]
            st.subheader(f"Welcome, parent of {student['first_name']} {student['last_name']}")
            st.write("Class:", student["class"], "Section:", student["section"])

            # Show last attendance record if exists
            att_files = sorted([f for f in os.listdir(ATTENDANCE_FOLDER) if f.startswith(f"attendance_{student['class']}_{student['section']}")], reverse=True)
            if att_files:
                latest = att_files[0]
                st.write("Latest attendance file:", latest)
                df = pd.read_csv(os.path.join(ATTENDANCE_FOLDER, latest))
                st.dataframe(df[df["student_id"]==student["student_id"]])
            else:
                st.info("No attendance records yet (run Attendance Module).")

            # Marksheet view
            st.subheader("Marksheet (Demo)")
            student_marks = marks[marks["student_id"]==student["student_id"]]
            if student_marks.empty:
                st.info("No marks available for this student.")
            else:
                # aggregate by term
                for term, df_term in student_marks.groupby("term"):
                    st.write(f"Term: {term}")
                    df_term = df_term.copy()
                    df_term["marks"] = pd.to_numeric(df_term["marks"])
                    df_term["max_marks"] = pd.to_numeric(df_term["max_marks"])
                    total = df_term["marks"].sum()
                    max_total = df_term["max_marks"].sum()
                    percent = (total / max_total) * 100 if max_total>0 else 0
                    st.write(df_term[["subject","marks","max_marks"]])
                    st.info(f"Total: {total}/{max_total}  —  Percentage: {percent:.2f}%")

elif role == "Demo Presentation":
    st.header("Presentation Mode")
    st.write("""
    Use this mode when showing the school owner:
    - Show Dashboard (quick stats)
    - Demonstrate Attendance + Instant parent notification (simulation)
    - Show Marksheet generation
    - Show Parent Login demo
    """)
    if st.button("Run presentation script (simulated)"):
        st.success("Presentation script: Greet → Show dashboard → Show attendance demo → Show parent login demo.")

# --- Footer / Notes ---
st.markdown("---")
st.caption("Demo app — data stored locally in CSV. For production: use DB (Postgres), secure auth, real SMS (Twilio) and hosted deployment.")

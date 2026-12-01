import streamlit as st
import pandas as pd
from datetime import date, time, datetime, timedelta
from database import (
    init_db, add_student, get_students, update_student, delete_student,
    add_instructor, get_instructors, update_instructor, delete_instructor,
    add_vehicle, get_vehicles, update_vehicle, delete_vehicle,
    add_lesson, get_lessons, update_lesson_status,
    add_payment, get_payments, dashboard_stats, get_available_slots
)

st.set_page_config(page_title="DSMS | Driving School Management", page_icon="🚗", layout="wide")
init_db()

st.markdown("""
<style>
.stApp {background:#f5f7fb}
.block-container {padding-top:1.5rem}
[data-testid="stMetric"] {background:white;padding:14px;border-radius:12px;border:1px solid #e5eaf1}
div[data-testid="stForm"] {background:white;padding:16px;border-radius:12px;border:1px solid #e5eaf1}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🚗 DSMS")
st.sidebar.caption("Driving School Management System")
page = st.sidebar.radio("MAIN MENU", [
    "Dashboard", "Student Management", "Instructor Management",
    "Vehicle Management", "Lesson Scheduling", "Payment Management", "Reports"
])
st.sidebar.divider()
st.sidebar.caption("Academic prototype | Python + Streamlit + SQLite")

def table(data, empty="No records found."):
    if data:
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
    else:
        st.info(empty)

def student_options():
    return {f'{x["name"]} (ID: {x["id"]})': x["id"] for x in get_students()}

if page == "Dashboard":
    st.title("Driving School Management Dashboard")
    st.write("Manage students, instructors, vehicles, lesson bookings and payments from one place.")
    s = dashboard_stats()
    cols = st.columns(4)
    for col, label, key in zip(cols, ["Students", "Instructors", "Vehicles", "Lessons"],
                               ["students", "instructors", "vehicles", "lessons"]):
        col.metric(label, s[key])
    c1, c2, c3 = st.columns(3)
    c1.metric("Payments Received", f'₹{s["paid"]:,.2f}')
    c2.metric("Pending Payments", f'₹{s["pending"]:,.2f}')
    c3.metric("Completed Lessons", s["completed"])
    st.subheader("Upcoming lessons")
    upcoming = [x for x in get_lessons() if x["status"] == "Scheduled" and x["lesson_date"] >= date.today().isoformat()]
    table(upcoming[:8], "No upcoming lessons. Create a lesson booking to see it here.")
    st.caption("Registration and login are intentionally excluded as allowed by the assignment instruction.")

elif page == "Student Management":
    st.title("Student Management")
    st.write("Add, view, edit and delete student records.")
    with st.expander("➕ Add New Student", expanded=True):
        with st.form("add_student", clear_on_submit=True):
            a, b = st.columns(2)
            name = a.text_input("Student full name *")
            phone = b.text_input("Phone number *")
            email = a.text_input("Email address")
            course = b.selectbox("Driving course", ["Beginner", "Intermediate", "Advanced", "Refresher"])
            address = st.text_area("Address")
            if st.form_submit_button("Save Student"):
                if not name.strip() or not phone.strip():
                    st.error("Name and phone number are required.")
                else:
                    add_student(name.strip(), phone.strip(), email.strip(), course, address.strip())
                    st.success("Student record saved.")
                    st.rerun()
    students = get_students()
    st.subheader("Student Records")
    table(students)
    if students:
        opts = {f'{x["name"]} (ID: {x["id"]})': x for x in students}
        chosen = st.selectbox("Choose a student to edit or delete", list(opts))
        rec = opts[chosen]
        with st.form("edit_student"):
            a, b = st.columns(2)
            ename = a.text_input("Name", rec["name"])
            ephone = b.text_input("Phone", rec["phone"])
            eemail = a.text_input("Email", rec["email"] or "")
            ecourse = b.selectbox("Course", ["Beginner", "Intermediate", "Advanced", "Refresher"],
                                  index=["Beginner", "Intermediate", "Advanced", "Refresher"].index(rec["course"]))
            eaddress = st.text_area("Address", rec["address"] or "")
            if st.form_submit_button("Update Student"):
                if ename.strip() and ephone.strip():
                    update_student(rec["id"], ename.strip(), ephone.strip(), eemail.strip(), ecourse, eaddress.strip())
                    st.success("Student updated.")
                    st.rerun()
                else:
                    st.error("Name and phone are required.")
        if st.button("Delete Selected Student", type="secondary"):
            try:
                delete_student(rec["id"])
                st.success("Student deleted.")
                st.rerun()
            except Exception:
                st.error("Cannot delete this student because lesson or payment records are linked to them.")

elif page == "Instructor Management":
    st.title("Instructor Management")
    with st.expander("➕ Add New Instructor", expanded=True):
        with st.form("add_instructor", clear_on_submit=True):
            a, b = st.columns(2)
            name = a.text_input("Instructor name *")
            phone = b.text_input("Phone number *")
            license_no = a.text_input("Driving licence number")
            experience = b.number_input("Experience (years)", 0, 60, 0)
            if st.form_submit_button("Save Instructor"):
                if not name.strip() or not phone.strip():
                    st.error("Name and phone are required.")
                else:
                    add_instructor(name.strip(), phone.strip(), license_no.strip(), int(experience))
                    st.success("Instructor saved.")
                    st.rerun()
    instructors = get_instructors()
    st.subheader("Instructor Records")
    table(instructors)
    if instructors:
        imap = {f'{x["name"]} (ID: {x["id"]})': x for x in instructors}
        label = st.selectbox("Select instructor to edit/delete", list(imap))
        rec = imap[label]
        with st.form("edit_instructor"):
            a, b = st.columns(2)
            name = a.text_input("Name", rec["name"])
            phone = b.text_input("Phone", rec["phone"])
            licence = a.text_input("Licence number", rec["license_no"] or "")
            exp = b.number_input("Experience (years)", 0, 60, int(rec["experience"] or 0))
            if st.form_submit_button("Update Instructor"):
                update_instructor(rec["id"], name, phone, licence, int(exp))
                st.success("Instructor updated.")
                st.rerun()
        if st.button("Delete Selected Instructor"):
            try:
                delete_instructor(rec["id"])
                st.success("Instructor deleted.")
                st.rerun()
            except Exception:
                st.error("Cannot delete an instructor with existing lesson bookings.")

elif page == "Vehicle Management":
    st.title("Vehicle Management")
    with st.expander("➕ Add New Vehicle", expanded=True):
        with st.form("add_vehicle", clear_on_submit=True):
            a, b = st.columns(2)
            reg = a.text_input("Registration number *")
            model = b.text_input("Vehicle model *")
            category = a.selectbox("Vehicle type", ["Car", "Motorcycle", "Scooter", "Other"])
            availability = b.selectbox("Availability", ["Available", "Under Maintenance"])
            if st.form_submit_button("Save Vehicle"):
                if not reg.strip() or not model.strip():
                    st.error("Registration number and model are required.")
                else:
                    try:
                        add_vehicle(reg.strip().upper(), model.strip(), category, availability)
                        st.success("Vehicle saved.")
                        st.rerun()
                    except Exception:
                        st.error("This vehicle registration number already exists.")
    vehicles = get_vehicles()
    st.subheader("Vehicle Records")
    table(vehicles)
    if vehicles:
        vmap = {f'{x["registration_no"]} - {x["model"]} (ID: {x["id"]})': x for x in vehicles}
        label = st.selectbox("Select vehicle to edit/delete", list(vmap))
        rec = vmap[label]
        with st.form("edit_vehicle"):
            a, b = st.columns(2)
            reg = a.text_input("Registration number", rec["registration_no"])
            model = b.text_input("Model", rec["model"])
            category = a.selectbox("Type", ["Car", "Motorcycle", "Scooter", "Other"],
                                   index=["Car", "Motorcycle", "Scooter", "Other"].index(rec["category"]))
            availability = b.selectbox("Availability", ["Available", "Under Maintenance"],
                                       index=["Available", "Under Maintenance"].index(rec["availability"]))
            if st.form_submit_button("Update Vehicle"):
                try:
                    update_vehicle(rec["id"], reg.strip().upper(), model.strip(), category, availability)
                    st.success("Vehicle updated.")
                    st.rerun()
                except Exception:
                    st.error("Could not update vehicle. Check registration number.")
        if st.button("Delete Selected Vehicle"):
            try:
                delete_vehicle(rec["id"])
                st.success("Vehicle deleted.")
                st.rerun()
            except Exception:
                st.error("Cannot delete a vehicle linked to lesson bookings.")

elif page == "Lesson Scheduling":
    st.title("Lesson Scheduling")
    students, instructors, vehicles = get_students(), get_instructors(), get_vehicles()
    available_vehicles = [v for v in vehicles if v["availability"] == "Available"]
    if not students or not instructors or not available_vehicles:
        st.warning("Add at least one student, instructor and available vehicle before scheduling.")
    else:
        smap = {f'{x["name"]} (ID: {x["id"]})': x["id"] for x in students}
        imap = {f'{x["name"]} (ID: {x["id"]})': x["id"] for x in instructors}
        vmap = {f'{x["registration_no"]} - {x["model"]}': x["id"] for x in available_vehicles}
        with st.form("book_lesson", clear_on_submit=True):
            a, b = st.columns(2)
            skey = a.selectbox("Student", list(smap))
            ikey = b.selectbox("Instructor", list(imap))
            vkey = a.selectbox("Available vehicle", list(vmap))
            ldate = b.date_input("Lesson date", min_value=date.today())
            ltime = a.time_input("Lesson time", value=time(10, 0))
            duration = b.selectbox("Duration (minutes)", [30, 45, 60, 90, 120], index=2)
            if st.form_submit_button("Confirm Lesson Booking"):
                result = get_available_slots(
                    smap[skey], imap[ikey], vmap[vkey],
                    ldate.isoformat(), ltime.strftime("%H:%M"), duration
                )
                if result:
                    add_lesson(smap[skey], imap[ikey], vmap[vkey],
                               ldate.isoformat(), ltime.strftime("%H:%M"), duration)
                    st.success("Lesson booked successfully.")
                    st.rerun()
                else:
                    st.error("Time conflict: this instructor or vehicle already has an overlapping lesson.")
    lessons = get_lessons()
    st.subheader("Lesson Bookings")
    table(lessons)
    if lessons:
        lmap = {f'Lesson {x["id"]}: {x["student"]} | {x["lesson_date"]} {x["lesson_time"]}': x["id"] for x in lessons}
        selected = st.selectbox("Select lesson to update status", list(lmap))
        status = st.selectbox("New status", ["Scheduled", "Completed", "Cancelled"])
        if st.button("Update Lesson Status"):
            update_lesson_status(lmap[selected], status)
            st.success("Lesson status updated.")
            st.rerun()

elif page == "Payment Management":
    st.title("Payment Management")
    students = get_students()
    if not students:
        st.warning("Add a student before recording payment.")
    else:
        smap = {f'{x["name"]} (ID: {x["id"]})': x["id"] for x in students}
        with st.form("payment_form", clear_on_submit=True):
            skey = st.selectbox("Student", list(smap))
            a, b = st.columns(2)
            amount = a.number_input("Amount (₹)", min_value=1.0, step=100.0)
            method = b.selectbox("Payment method", ["Cash", "UPI", "Card", "Bank Transfer"])
            status = a.selectbox("Payment status", ["Paid", "Pending"])
            pdate = b.date_input("Payment date", value=date.today())
            notes = st.text_input("Transaction reference / notes")
            if st.form_submit_button("Save Payment"):
                add_payment(smap[skey], amount, method, status, pdate.isoformat(), notes.strip())
                st.success("Payment recorded.")
                st.rerun()
    st.subheader("Payment Records")
    table(get_payments())

elif page == "Reports":
    st.title("Reports and Data Export")
    tabs = st.tabs(["Students", "Instructors", "Vehicles", "Lessons", "Payments"])
    datasets = [get_students(), get_instructors(), get_vehicles(), get_lessons(), get_payments()]
    names = ["students", "instructors", "vehicles", "lessons", "payments"]
    for tab, data, name in zip(tabs, datasets, names):
        with tab:
            table(data)
            if data:
                csv = pd.DataFrame(data).to_csv(index=False).encode("utf-8")
                st.download_button(f"Download {name.title()} CSV", csv,
                                   f"dsms_{name}.csv", "text/csv", key=f"dl_{name}")
    st.info("All records are stored in the local SQLite database file dsms.db.")
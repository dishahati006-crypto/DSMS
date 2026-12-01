# Driving School Management System (DSMS)

Academic working prototype built with Python, Streamlit and SQLite.

## Assignment requirements covered
- Front-end and back-end
- More than 50% of the core SRS-style functions are implemented
- Registration and login are excluded as permitted
- Runnable demonstration
- GitHub-ready source files

## Functional modules
1. Dashboard and summary statistics
2. Student Management: add, view, update and delete
3. Instructor Management: add, view, update and delete
4. Vehicle Management: add, view, update and delete
5. Lesson Scheduling: book lessons, prevent overlapping instructor/vehicle bookings, update status
6. Payment Management: record and view paid/pending payments
7. Reports: view and download CSV files

## Technology
- Python 3.9+
- Streamlit (front-end)
- SQLite (database/back-end)
- Pandas (CSV reports)

## Run in VS Code on Windows
1. Extract the ZIP.
2. In VS Code select File > Open Folder and choose the extracted `DSMS_Full_Prototype` folder.
3. Open Terminal > New Terminal.
4. Run these commands one at a time:

```powershell
python --version
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt terminal instead, or run:
`venv\Scripts\python.exe -m pip install -r requirements.txt`
then
`venv\Scripts\python.exe -m streamlit run app.py`

Browser address is usually http://localhost:8501.

## Run on Ubuntu
```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Demonstration steps
1. Dashboard: show initial counts.
2. Student Management: add a student.
3. Instructor Management: add an instructor.
4. Vehicle Management: add a vehicle with Available status.
5. Lesson Scheduling: book a lesson; try booking the same instructor/vehicle at an overlapping time to demonstrate conflict validation.
6. Change a lesson to Completed.
7. Payment Management: add a Paid payment and a Pending payment.
8. Reports: download CSV reports.

## Database
`dsms.db` is created automatically when the app first starts. It stores student, instructor, vehicle, lesson and payment records. Keep the app and database.py in the same folder.

## GitHub publishing
1. Sign in at https://github.com/.
2. Create a repository named `DSMS`.
3. Set it to Public if your instructor needs to access it without signing in.
4. Upload `app.py`, `database.py`, `requirements.txt`, `README.md`, and `.gitignore`.
5. Do not upload the `venv` folder or temporary `__pycache__` folder.
6. Copy the repository URL.

## Required submission text file
Create `DSMS.txt` and paste your real GitHub repository URL into it.
Example only: https://github.com/YOUR-USERNAME/DSMS
Replace the example with your actual repository URL before submitting.

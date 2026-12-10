# 🎓 Student Management System

A complete Student Management System built with **Python OOP** and **Streamlit** for managing student records, academic performance, and filtering cleanly through an interactive web interface.

🔗 **Live App:** https://student-managment-system-786.streamlit.app/

---

## 📁 Project Structure

```text
student_mgmt/
├── app.py                  # Main entry point
├── requirements.txt        # Python dependencies
├── data/
│   └── students.json       # JSON storage (auto-created with sample records)
├── models/
│   ├── __init__.py
│   └── student.py          # Student dataclass + field validation
├── services/
│   ├── __init__.py
│   └── student_manager.py  # CRUD, search, and filter logic
└── ui/
    ├── __init__.py
    ├── components.py       # Reusable UI widgets
    └── pages.py            # Page views and workflows

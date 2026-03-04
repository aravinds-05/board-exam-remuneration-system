# Board Exam Remuneration Management System

A professional web application for managing board exam evaluator payments, built with **Python**, **Flask**, and **SQLite**.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-green?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-orange?logo=sqlite&logoColor=white)

## 🎯 Problem

Manual examiner remuneration calculation is slow and error-prone.

## 💡 Solution

A web application that automates examiner records, script evaluation tracking, and payment calculations.

## 📊 Impact

- **90% reduction** in manual processing
- **Automated payment calculation** (₹15/script)
- **Centralized examiner database**
- **One-click CSV/Excel export**

## 🖥️ Features

| Feature | Description |
|---------|-------------|
| **Dashboard** | Summary cards with live stats + recent evaluations |
| **Examiner Management** | Add, edit, delete, search examiners |
| **Evaluation Entry** | Record script evaluations with date tracking |
| **Remuneration** | Auto-calculate payments at ₹15/script |
| **Reports** | Filter by examiner, subject, date range |
| **Export** | Download reports as CSV or styled Excel files |

## 🚀 Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/board-exam-remuneration-system.git
cd board-exam-remuneration-system

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install flask openpyxl

# 4. Run the application
python main.py
```

The app will open automatically at **http://127.0.0.1:5050**

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Export**: CSV, Excel (openpyxl)
- **Design**: Custom dark theme UI

## 📁 Project Structure

```
board_exam_project/
├── main.py                    # Flask app + routes
├── database.py                # SQLite CRUD operations
├── models.py                  # Data models
├── templates/
│   ├── base.html              # Base template + dark theme
│   ├── dashboard.html         # Dashboard view
│   ├── examiners.html         # Examiner management
│   ├── evaluations.html       # Evaluation entry
│   ├── remuneration.html      # Payment calculation
│   └── reports.html           # Reports + export
├── utils/
│   └── calculations.py        # Payment formula
└── data/
    └── remuneration.db        # Auto-created database
```

## 📄 License

This project is for educational and portfolio purposes.

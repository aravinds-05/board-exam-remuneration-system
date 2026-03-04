"""
Board Exam Remuneration Management System
Flask Web Application — main entry point.
"""

import os
import sys
import webbrowser
from threading import Timer
from datetime import date

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import database
from utils.calculations import RATE_PER_SCRIPT, calculate_remuneration, format_currency

app = Flask(__name__)
app.secret_key = "board_exam_remuneration_secret_key_2024"


# ─── Dashboard ────────────────────────────────────────────────────────────────

@app.route("/")
def dashboard():
    stats = database.get_dashboard_stats()
    recent = database.get_recent_evaluations(limit=10)
    return render_template("dashboard.html", stats=stats, recent=recent, active="dashboard")


# ─── Examiner Management ─────────────────────────────────────────────────────

@app.route("/examiners")
def examiners():
    query = request.args.get("q", "").strip()
    if query:
        data = database.search_examiners(query)
    else:
        data = database.get_all_examiners()
    return render_template("examiners.html", examiners=data, query=query, active="examiners")


@app.route("/examiners/add", methods=["POST"])
def add_examiner():
    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()

    if not name or not subject:
        flash("Name and Subject are required.", "error")
        return redirect(url_for("examiners"))

    database.add_examiner(name, subject, phone, email)
    flash(f"Examiner '{name}' added successfully!", "success")
    return redirect(url_for("examiners"))


@app.route("/examiners/edit/<int:examiner_id>", methods=["POST"])
def edit_examiner(examiner_id):
    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()

    if not name or not subject:
        flash("Name and Subject are required.", "error")
        return redirect(url_for("examiners"))

    database.update_examiner(examiner_id, name, subject, phone, email)
    flash(f"Examiner '{name}' updated successfully!", "success")
    return redirect(url_for("examiners"))


@app.route("/examiners/delete/<int:examiner_id>", methods=["POST"])
def delete_examiner(examiner_id):
    database.delete_examiner(examiner_id)
    flash("Examiner deleted successfully.", "success")
    return redirect(url_for("examiners"))


@app.route("/examiners/get/<int:examiner_id>")
def get_examiner(examiner_id):
    ex = database.get_examiner_by_id(examiner_id)
    if ex:
        return jsonify(ex)
    return jsonify({"error": "Not found"}), 404


# ─── Evaluation Entry ────────────────────────────────────────────────────────

@app.route("/evaluations")
def evaluations():
    examiners_list = database.get_examiner_names()
    evals = database.get_all_evaluations()
    return render_template("evaluations.html", examiners=examiners_list, evaluations=evals,
                           today=date.today().isoformat(), active="evaluations")


@app.route("/evaluations/add", methods=["POST"])
def add_evaluation():
    examiner_id = request.form.get("examiner_id", "").strip()
    scripts = request.form.get("scripts", "").strip()
    eval_date = request.form.get("date", "").strip()

    if not examiner_id or not scripts or not eval_date:
        flash("All fields are required.", "error")
        return redirect(url_for("evaluations"))

    try:
        scripts = int(scripts)
        if scripts <= 0:
            raise ValueError
    except ValueError:
        flash("Scripts must be a positive number.", "error")
        return redirect(url_for("evaluations"))

    database.add_evaluation(int(examiner_id), scripts, eval_date)
    flash(f"Evaluation saved: {scripts} scripts recorded!", "success")
    return redirect(url_for("evaluations"))


# ─── Remuneration ────────────────────────────────────────────────────────────

@app.route("/remuneration")
def remuneration():
    evals = database.get_all_evaluations()
    aggregated = {}
    for ev in evals:
        eid = ev["examiner_id"]
        if eid not in aggregated:
            aggregated[eid] = {
                "examiner_name": ev["examiner_name"],
                "subject": ev["subject"],
                "total_scripts": 0,
            }
        aggregated[eid]["total_scripts"] += ev["scripts_evaluated"]

    data = []
    total_scripts = 0
    total_payment = 0
    for eid, info in aggregated.items():
        scripts = info["total_scripts"]
        payment = calculate_remuneration(scripts)
        data.append({
            "examiner_id": eid,
            "examiner_name": info["examiner_name"],
            "subject": info["subject"],
            "total_scripts": scripts,
            "rate": RATE_PER_SCRIPT,
            "total_payment": payment,
        })
        total_scripts += scripts
        total_payment += payment

    return render_template("remuneration.html", data=data, total_scripts=total_scripts,
                           total_payment=total_payment, rate=RATE_PER_SCRIPT,
                           format_currency=format_currency, active="remuneration")


@app.route("/remuneration/generate", methods=["POST"])
def generate_payments():
    evals = database.get_all_evaluations()
    if not evals:
        flash("No evaluations found to generate payments.", "error")
        return redirect(url_for("remuneration"))

    aggregated = {}
    for ev in evals:
        eid = ev["examiner_id"]
        if eid not in aggregated:
            aggregated[eid] = 0
        aggregated[eid] += ev["scripts_evaluated"]

    today = date.today().isoformat()
    count = 0
    for eid, total_scripts in aggregated.items():
        payment = calculate_remuneration(total_scripts)
        database.add_payment(eid, total_scripts, RATE_PER_SCRIPT, payment, today)
        count += 1

    flash(f"Successfully generated {count} payment record(s)!", "success")
    return redirect(url_for("remuneration"))


# ─── Reports ─────────────────────────────────────────────────────────────────

@app.route("/reports")
def reports():
    examiner_filter = request.args.get("examiner", "All")
    subject_filter = request.args.get("subject", "All")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    data = database.get_report_data(
        examiner_filter if examiner_filter != "All" else None,
        subject_filter if subject_filter != "All" else None,
        date_from or None,
        date_to or None,
    )

    examiner_names = [n for _, n in database.get_examiner_names()]
    subjects = database.get_all_subjects()

    return render_template("reports.html", data=data, examiner_names=examiner_names,
                           subjects=subjects, format_currency=format_currency,
                           filters={"examiner": examiner_filter, "subject": subject_filter,
                                    "date_from": date_from, "date_to": date_to},
                           active="reports")


@app.route("/reports/export/csv")
def export_csv():
    import csv
    import io

    examiner_filter = request.args.get("examiner", "All")
    subject_filter = request.args.get("subject", "All")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    data = database.get_report_data(
        examiner_filter if examiner_filter != "All" else None,
        subject_filter if subject_filter != "All" else None,
        date_from or None,
        date_to or None,
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Examiner", "Subject", "Total Scripts", "Total Payment"])
    for row in data:
        writer.writerow([row["examiner_name"], row["subject"], row["total_scripts"], row["total_payment"]])

    output.seek(0)
    buf = io.BytesIO(output.getvalue().encode("utf-8"))
    return send_file(buf, mimetype="text/csv", as_attachment=True, download_name="remuneration_report.csv")


@app.route("/reports/export/excel")
def export_excel():
    import io
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    examiner_filter = request.args.get("examiner", "All")
    subject_filter = request.args.get("subject", "All")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    data = database.get_report_data(
        examiner_filter if examiner_filter != "All" else None,
        subject_filter if subject_filter != "All" else None,
        date_from or None,
        date_to or None,
    )

    wb = Workbook()
    ws = wb.active
    ws.title = "Remuneration Report"

    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill(start_color="0F3460", end_color="0F3460", fill_type="solid")

    headers = ["Examiner", "Subject", "Total Scripts", "Total Payment (₹)"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for idx, row in enumerate(data, 2):
        ws.cell(row=idx, column=1, value=row["examiner_name"])
        ws.cell(row=idx, column=2, value=row["subject"])
        ws.cell(row=idx, column=3, value=row["total_scripts"])
        ws.cell(row=idx, column=4, value=row["total_payment"])

    for col in ws.columns:
        max_length = max(len(str(cell.value or "")) for cell in col) + 4
        ws.column_dimensions[col[0].column_letter].width = max_length

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return send_file(buf, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     as_attachment=True, download_name="remuneration_report.xlsx")


# ─── Run ──────────────────────────────────────────────────────────────────────

def open_browser():
    webbrowser.open("http://127.0.0.1:5050")


if __name__ == "__main__":
    database.initialize_database()
    Timer(1.5, open_browser).start()
    print("\n  🚀 Board Exam Remuneration Management System")
    print("  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("  Running at: http://127.0.0.1:5050")
    print("  Press Ctrl+C to stop\n")
    app.run(debug=False, port=5050)

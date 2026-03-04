"""
Evaluation Entry screen — form to record script evaluations.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import date
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database


class EvaluationEntryFrame(ctk.CTkFrame):
    """Evaluation entry form and history table."""

    BG = "#1a1a2e"
    CARD_BG = "#16213e"
    ACCENT_BLUE = "#0f3460"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0aec0"
    TEXT_MUTED = "#718096"
    SUCCESS = "#2d6a4f"
    INPUT_BG = "#1e2a4a"

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, corner_radius=0, **kwargs)
        self.examiner_map = {}  # name -> id
        self.build_ui()

    def build_ui(self):
        # Header
        ctk.CTkLabel(
            self, text="📝  Evaluation Entry",
            font=("Segoe UI", 28, "bold"), text_color=self.TEXT_PRIMARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            self, text="Record examiner script evaluations",
            font=("Segoe UI", 14), text_color=self.TEXT_SECONDARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(0, 20))

        # Top row: form + info card
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=30, pady=(0, 15))
        top.columnconfigure(0, weight=2)
        top.columnconfigure(1, weight=1)

        # ── Form Card ──
        form = ctk.CTkFrame(top, fg_color=self.CARD_BG, corner_radius=14)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=5)

        ctk.CTkLabel(form, text="New Evaluation", font=("Segoe UI", 16, "bold"),
                     text_color=self.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(15, 12))

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x", padx=20, pady=(0, 10))
        fields.columnconfigure((0, 1, 2), weight=1)

        # Examiner dropdown
        f1 = ctk.CTkFrame(fields, fg_color="transparent")
        f1.grid(row=0, column=0, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(f1, text="Examiner", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.examiner_dropdown = ctk.CTkComboBox(
            f1, font=("Segoe UI", 13), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=38,
            dropdown_fg_color=self.CARD_BG, dropdown_hover_color=self.ACCENT_BLUE,
            state="readonly",
        )
        self.examiner_dropdown.pack(fill="x", pady=(3, 0))

        # Scripts count
        f2 = ctk.CTkFrame(fields, fg_color="transparent")
        f2.grid(row=0, column=1, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(f2, text="Scripts Evaluated", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.scripts_entry = ctk.CTkEntry(
            f2, font=("Segoe UI", 13), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=38,
            placeholder_text="e.g. 150",
        )
        self.scripts_entry.pack(fill="x", pady=(3, 0))

        # Date
        f3 = ctk.CTkFrame(fields, fg_color="transparent")
        f3.grid(row=0, column=2, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(f3, text="Evaluation Date", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.date_entry = ctk.CTkEntry(
            f3, font=("Segoe UI", 13), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=38,
            placeholder_text="YYYY-MM-DD",
        )
        self.date_entry.pack(fill="x", pady=(3, 0))
        self.date_entry.insert(0, date.today().isoformat())

        # Submit button
        ctk.CTkButton(
            form, text="✅  Save Evaluation", font=("Segoe UI", 14, "bold"),
            fg_color=self.SUCCESS, hover_color="#40916c", corner_radius=8,
            height=42, command=self._save_evaluation,
        ).pack(padx=20, pady=(5, 18), anchor="w")

        # ── Info Card ──
        info = ctk.CTkFrame(top, fg_color=self.CARD_BG, corner_radius=14)
        info.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=5)

        ctk.CTkLabel(info, text="ℹ️  Quick Guide", font=("Segoe UI", 16, "bold"),
                     text_color=self.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(15, 10))

        tips = [
            "1. Select an examiner from the dropdown",
            "2. Enter the number of scripts evaluated",
            "3. Set the evaluation date",
            "4. Click Save Evaluation",
            "",
            "💡 Examiners must be added first via",
            "   the Examiner Management section.",
        ]
        for tip in tips:
            ctk.CTkLabel(info, text=tip, font=("Segoe UI", 12),
                         text_color=self.TEXT_MUTED, anchor="w").pack(anchor="w", padx=20, pady=1)

        # ── History Table ──
        ctk.CTkLabel(
            self, text="🕒  Evaluation History", font=("Segoe UI", 20, "bold"),
            text_color=self.TEXT_PRIMARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(5, 10))

        table_container = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        columns = ["Examiner", "Subject", "Scripts", "Date"]
        header_frame = ctk.CTkFrame(table_container, fg_color=self.ACCENT_BLUE, corner_radius=8)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        for i, col in enumerate(columns):
            header_frame.columnconfigure(i, weight=1)
            ctk.CTkLabel(header_frame, text=col, font=("Segoe UI", 13, "bold"),
                         text_color=self.TEXT_PRIMARY).grid(row=0, column=i, padx=15, pady=10, sticky="w")

        self.table_scroll = ctk.CTkScrollableFrame(table_container, fg_color="transparent")
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for i in range(4):
            self.table_scroll.columnconfigure(i, weight=1)

        self._load_examiners()
        self._load_table()

    def _load_examiners(self):
        names = database.get_examiner_names()
        self.examiner_map = {name: eid for eid, name in names}
        display = [name for _, name in names] if names else ["No examiners"]
        self.examiner_dropdown.configure(values=display)
        if display:
            self.examiner_dropdown.set(display[0])

    def _load_table(self):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        evals = database.get_all_evaluations()
        if not evals:
            ctk.CTkLabel(self.table_scroll, text="No evaluations recorded yet.",
                         font=("Segoe UI", 13), text_color=self.TEXT_MUTED
                         ).grid(row=0, column=0, columnspan=4, pady=30)
            return

        for row_idx, ev in enumerate(evals):
            bg = self.CARD_BG if row_idx % 2 == 0 else "#1a2744"
            for col_idx, key in enumerate(["examiner_name", "subject", "scripts_evaluated", "evaluation_date"]):
                ctk.CTkLabel(self.table_scroll, text=str(ev[key]), font=("Segoe UI", 12),
                             text_color=self.TEXT_PRIMARY, fg_color=bg, corner_radius=4
                             ).grid(row=row_idx, column=col_idx, padx=5, pady=3, sticky="ew")

    def _save_evaluation(self):
        examiner_name = self.examiner_dropdown.get()
        scripts_str = self.scripts_entry.get().strip()
        eval_date = self.date_entry.get().strip()

        if not examiner_name or examiner_name == "No examiners":
            messagebox.showwarning("Validation", "Please select an examiner.")
            return

        if not scripts_str:
            messagebox.showwarning("Validation", "Please enter the number of scripts.")
            return

        try:
            scripts = int(scripts_str)
            if scripts <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validation", "Scripts must be a positive integer.")
            return

        if not eval_date:
            messagebox.showwarning("Validation", "Please enter the evaluation date.")
            return

        examiner_id = self.examiner_map.get(examiner_name)
        if not examiner_id:
            messagebox.showerror("Error", "Selected examiner not found.")
            return

        try:
            database.add_evaluation(examiner_id, scripts, eval_date)
            messagebox.showinfo("Success", f"Evaluation saved: {scripts} scripts by {examiner_name}")
            self.scripts_entry.delete(0, "end")
            self._load_table()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")

    def refresh(self):
        self._load_examiners()
        self._load_table()

"""
Remuneration Calculation screen — calculate and generate payments.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import date
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database
from utils.calculations import RATE_PER_SCRIPT, calculate_remuneration, format_currency


class RemunerationFrame(ctk.CTkFrame):
    """Remuneration calculation and payment generation view."""

    BG = "#1a1a2e"
    CARD_BG = "#16213e"
    ACCENT_BLUE = "#0f3460"
    ACCENT_PURPLE = "#533483"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0aec0"
    TEXT_MUTED = "#718096"
    SUCCESS = "#2d6a4f"

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, corner_radius=0, **kwargs)
        self.build_ui()

    def build_ui(self):
        # Header
        ctk.CTkLabel(
            self, text="💰  Remuneration Calculation",
            font=("Segoe UI", 28, "bold"), text_color=self.TEXT_PRIMARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            self, text=f"Payment rate: {format_currency(RATE_PER_SCRIPT)} per script",
            font=("Segoe UI", 14), text_color=self.TEXT_SECONDARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(0, 15))

        # Action bar
        action = ctk.CTkFrame(self, fg_color="transparent")
        action.pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkButton(
            action, text="🔄  Refresh", font=("Segoe UI", 13, "bold"),
            fg_color=self.ACCENT_BLUE, hover_color="#1a4a8a", corner_radius=8,
            height=38, command=self._load_table,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            action, text="💳  Generate All Payments", font=("Segoe UI", 13, "bold"),
            fg_color=self.SUCCESS, hover_color="#40916c", corner_radius=8,
            height=38, command=self._generate_payments,
        ).pack(side="left")

        # Summary cards
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=30, pady=(0, 15))
        cards.columnconfigure((0, 1, 2), weight=1, uniform="rcard")

        self.total_scripts_label = ctk.CTkLabel(cards, text="0", font=("Segoe UI", 24, "bold"),
                                                 text_color=self.TEXT_PRIMARY)
        self.total_payment_label = ctk.CTkLabel(cards, text="₹0.00", font=("Segoe UI", 24, "bold"),
                                                 text_color=self.TEXT_PRIMARY)
        self.examiners_count_label = ctk.CTkLabel(cards, text="0", font=("Segoe UI", 24, "bold"),
                                                    text_color=self.TEXT_PRIMARY)

        card_defs = [
            ("📝 Total Scripts", self.total_scripts_label, self.ACCENT_BLUE),
            ("💰 Total Payment", self.total_payment_label, self.SUCCESS),
            ("👨‍🏫 Examiners", self.examiners_count_label, self.ACCENT_PURPLE),
        ]
        for col, (title, label_widget, color) in enumerate(card_defs):
            c = ctk.CTkFrame(cards, fg_color=color, corner_radius=12, height=90)
            c.grid(row=0, column=col, padx=8, pady=5, sticky="nsew")
            c.pack_propagate(False)
            ctk.CTkLabel(c, text=title, font=("Segoe UI", 12),
                         text_color=self.TEXT_SECONDARY).pack(anchor="w", padx=15, pady=(12, 0))
            label_widget_copy = ctk.CTkLabel(c, text=label_widget.cget("text"),
                                              font=("Segoe UI", 24, "bold"),
                                              text_color=self.TEXT_PRIMARY)
            label_widget_copy.pack(anchor="w", padx=15, pady=(2, 10))
            if col == 0:
                self.total_scripts_display = label_widget_copy
            elif col == 1:
                self.total_payment_display = label_widget_copy
            else:
                self.examiners_count_display = label_widget_copy

        # Table
        table_container = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        columns = ["Examiner", "Subject", "Scripts Evaluated", "Rate/Script", "Total Payment"]
        header_frame = ctk.CTkFrame(table_container, fg_color=self.ACCENT_BLUE, corner_radius=8)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        for i, col in enumerate(columns):
            header_frame.columnconfigure(i, weight=1)
            ctk.CTkLabel(header_frame, text=col, font=("Segoe UI", 13, "bold"),
                         text_color=self.TEXT_PRIMARY).grid(row=0, column=i, padx=15, pady=10, sticky="w")

        self.table_scroll = ctk.CTkScrollableFrame(table_container, fg_color="transparent")
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for i in range(5):
            self.table_scroll.columnconfigure(i, weight=1)

        self._load_table()

    def _load_table(self):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        # Get all evaluations and aggregate by examiner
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

        data = list(aggregated.values())
        total_scripts = sum(d["total_scripts"] for d in data)
        total_payment = calculate_remuneration(total_scripts)

        # Update summary cards
        self.total_scripts_display.configure(text=f"{total_scripts:,}")
        self.total_payment_display.configure(text=format_currency(total_payment))
        self.examiners_count_display.configure(text=str(len(data)))

        if not data:
            ctk.CTkLabel(self.table_scroll, text="No evaluations to calculate. Add evaluations first.",
                         font=("Segoe UI", 13), text_color=self.TEXT_MUTED
                         ).grid(row=0, column=0, columnspan=5, pady=30)
            return

        for row_idx, d in enumerate(data):
            bg = self.CARD_BG if row_idx % 2 == 0 else "#1a2744"
            scripts = d["total_scripts"]
            payment = calculate_remuneration(scripts)

            values = [
                d["examiner_name"],
                d["subject"],
                str(scripts),
                format_currency(RATE_PER_SCRIPT),
                format_currency(payment),
            ]
            for col_idx, val in enumerate(values):
                ctk.CTkLabel(self.table_scroll, text=val, font=("Segoe UI", 12),
                             text_color=self.TEXT_PRIMARY, fg_color=bg, corner_radius=4
                             ).grid(row=row_idx, column=col_idx, padx=5, pady=3, sticky="ew")

    def _generate_payments(self):
        evals = database.get_all_evaluations()
        if not evals:
            messagebox.showinfo("No Data", "No evaluations found to generate payments.")
            return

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

        messagebox.showinfo("Payments Generated",
                            f"Successfully generated {count} payment record(s)!")
        self._load_table()

    def refresh(self):
        self._load_table()

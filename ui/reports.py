"""
Reports screen — filterable reports with CSV/Excel export.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database
from utils.calculations import format_currency


class ReportsFrame(ctk.CTkFrame):
    """Filterable reports with export to CSV/Excel."""

    BG = "#1a1a2e"
    CARD_BG = "#16213e"
    ACCENT_BLUE = "#0f3460"
    ACCENT_PURPLE = "#533483"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0aec0"
    TEXT_MUTED = "#718096"
    SUCCESS = "#2d6a4f"
    INPUT_BG = "#1e2a4a"

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, corner_radius=0, **kwargs)
        self.report_data = []
        self.build_ui()

    def build_ui(self):
        # Header
        ctk.CTkLabel(
            self, text="📊  Reports", font=("Segoe UI", 28, "bold"),
            text_color=self.TEXT_PRIMARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            self, text="Generate and export detailed reports",
            font=("Segoe UI", 14), text_color=self.TEXT_SECONDARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(0, 20))

        # Filters row
        filter_card = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=14)
        filter_card.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(filter_card, text="🔍  Filters", font=("Segoe UI", 16, "bold"),
                     text_color=self.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(15, 10))

        filters = ctk.CTkFrame(filter_card, fg_color="transparent")
        filters.pack(fill="x", padx=20, pady=(0, 15))
        filters.columnconfigure((0, 1, 2, 3), weight=1)

        # Examiner filter
        f1 = ctk.CTkFrame(filters, fg_color="transparent")
        f1.grid(row=0, column=0, padx=8, pady=5, sticky="ew")
        ctk.CTkLabel(f1, text="Examiner", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.examiner_filter = ctk.CTkComboBox(
            f1, values=["All"], font=("Segoe UI", 12), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=36,
            dropdown_fg_color=self.CARD_BG, dropdown_hover_color=self.ACCENT_BLUE,
        )
        self.examiner_filter.pack(fill="x", pady=(3, 0))
        self.examiner_filter.set("All")

        # Subject filter
        f2 = ctk.CTkFrame(filters, fg_color="transparent")
        f2.grid(row=0, column=1, padx=8, pady=5, sticky="ew")
        ctk.CTkLabel(f2, text="Subject", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.subject_filter = ctk.CTkComboBox(
            f2, values=["All"], font=("Segoe UI", 12), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=36,
            dropdown_fg_color=self.CARD_BG, dropdown_hover_color=self.ACCENT_BLUE,
        )
        self.subject_filter.pack(fill="x", pady=(3, 0))
        self.subject_filter.set("All")

        # Date from
        f3 = ctk.CTkFrame(filters, fg_color="transparent")
        f3.grid(row=0, column=2, padx=8, pady=5, sticky="ew")
        ctk.CTkLabel(f3, text="Date From", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.date_from = ctk.CTkEntry(
            f3, placeholder_text="YYYY-MM-DD", font=("Segoe UI", 12),
            fg_color=self.INPUT_BG, border_color="#2a3a5c", corner_radius=8, height=36,
        )
        self.date_from.pack(fill="x", pady=(3, 0))

        # Date to
        f4 = ctk.CTkFrame(filters, fg_color="transparent")
        f4.grid(row=0, column=3, padx=8, pady=5, sticky="ew")
        ctk.CTkLabel(f4, text="Date To", font=("Segoe UI", 12),
                     text_color=self.TEXT_SECONDARY).pack(anchor="w")
        self.date_to = ctk.CTkEntry(
            f4, placeholder_text="YYYY-MM-DD", font=("Segoe UI", 12),
            fg_color=self.INPUT_BG, border_color="#2a3a5c", corner_radius=8, height=36,
        )
        self.date_to.pack(fill="x", pady=(3, 0))

        # Filter + Export buttons
        btn_row = ctk.CTkFrame(filter_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkButton(
            btn_row, text="📋  Generate Report", font=("Segoe UI", 13, "bold"),
            fg_color=self.ACCENT_BLUE, hover_color="#1a4a8a", corner_radius=8,
            height=38, command=self._generate_report,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row, text="📁  Export CSV", font=("Segoe UI", 13, "bold"),
            fg_color=self.SUCCESS, hover_color="#40916c", corner_radius=8,
            height=38, command=self._export_csv,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row, text="📊  Export Excel", font=("Segoe UI", 13, "bold"),
            fg_color=self.ACCENT_PURPLE, hover_color="#6d28d9", corner_radius=8,
            height=38, command=self._export_excel,
        ).pack(side="left")

        # Table
        table_container = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        columns = ["Examiner", "Subject", "Total Scripts", "Total Payment"]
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

        self._load_filters()
        self._generate_report()

    def _load_filters(self):
        names = database.get_examiner_names()
        examiner_list = ["All"] + [n for _, n in names]
        self.examiner_filter.configure(values=examiner_list)

        subjects = database.get_all_subjects()
        subject_list = ["All"] + subjects
        self.subject_filter.configure(values=subject_list)

    def _generate_report(self):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        examiner = self.examiner_filter.get()
        subject = self.subject_filter.get()
        date_from = self.date_from.get().strip() or None
        date_to = self.date_to.get().strip() or None

        self.report_data = database.get_report_data(examiner, subject, date_from, date_to)

        if not self.report_data:
            ctk.CTkLabel(self.table_scroll, text="No data found for the selected filters.",
                         font=("Segoe UI", 13), text_color=self.TEXT_MUTED
                         ).grid(row=0, column=0, columnspan=4, pady=30)
            return

        for row_idx, row in enumerate(self.report_data):
            bg = self.CARD_BG if row_idx % 2 == 0 else "#1a2744"
            values = [
                row["examiner_name"],
                row["subject"],
                f'{row["total_scripts"]:,}',
                format_currency(row["total_payment"]),
            ]
            for col_idx, val in enumerate(values):
                ctk.CTkLabel(self.table_scroll, text=val, font=("Segoe UI", 12),
                             text_color=self.TEXT_PRIMARY, fg_color=bg, corner_radius=4
                             ).grid(row=row_idx, column=col_idx, padx=5, pady=3, sticky="ew")

    def _export_csv(self):
        if not self.report_data:
            messagebox.showinfo("No Data", "Generate a report first before exporting.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Save Report as CSV",
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Examiner", "Subject", "Total Scripts", "Total Payment"])
                for row in self.report_data:
                    writer.writerow([
                        row["examiner_name"], row["subject"],
                        row["total_scripts"], row["total_payment"],
                    ])
            messagebox.showinfo("Export Success", f"Report exported to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")

    def _export_excel(self):
        if not self.report_data:
            messagebox.showinfo("No Data", "Generate a report first before exporting.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Save Report as Excel",
        )
        if not filepath:
            return

        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment

            wb = Workbook()
            ws = wb.active
            ws.title = "Remuneration Report"

            # Header styling
            header_font = Font(bold=True, color="FFFFFF", size=12)
            header_fill = PatternFill(start_color="0F3460", end_color="0F3460", fill_type="solid")

            headers = ["Examiner", "Subject", "Total Scripts", "Total Payment (₹)"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")

            for row_idx, row in enumerate(self.report_data, 2):
                ws.cell(row=row_idx, column=1, value=row["examiner_name"])
                ws.cell(row=row_idx, column=2, value=row["subject"])
                ws.cell(row=row_idx, column=3, value=row["total_scripts"])
                ws.cell(row=row_idx, column=4, value=row["total_payment"])

            # Auto-width
            for col in ws.columns:
                max_length = max(len(str(cell.value or "")) for cell in col) + 4
                ws.column_dimensions[col[0].column_letter].width = max_length

            wb.save(filepath)
            messagebox.showinfo("Export Success", f"Report exported to:\n{filepath}")
        except ImportError:
            messagebox.showwarning(
                "Missing Dependency",
                "The 'openpyxl' package is required for Excel export.\n\n"
                "Install it with: pip install openpyxl"
            )
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")

    def refresh(self):
        self._load_filters()
        self._generate_report()

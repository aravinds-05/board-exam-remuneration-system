"""
Examiner Management screen — Add, Edit, Delete, Search examiners.
"""

import customtkinter as ctk
from tkinter import messagebox
import sys
import os
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database


class ExaminersFrame(ctk.CTkFrame):
    """Full examiner CRUD management view."""

    BG = "#1a1a2e"
    CARD_BG = "#16213e"
    ACCENT_BLUE = "#0f3460"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0aec0"
    TEXT_MUTED = "#718096"
    SUCCESS = "#2d6a4f"
    DANGER = "#e94560"
    INPUT_BG = "#1e2a4a"

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, corner_radius=0, **kwargs)
        self.editing_id = None
        self.build_ui()

    def build_ui(self):
        # Header
        ctk.CTkLabel(
            self, text="👨‍🏫  Examiner Management",
            font=("Segoe UI", 28, "bold"), text_color=self.TEXT_PRIMARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            self, text="Add, edit, and manage examiners",
            font=("Segoe UI", 14), text_color=self.TEXT_SECONDARY, anchor="w",
        ).pack(fill="x", padx=30, pady=(0, 20))

        # Main container: form on top, table below
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=30, pady=(0, 10))
        top_frame.columnconfigure(0, weight=3)
        top_frame.columnconfigure(1, weight=2)

        # ── Form ──
        form = ctk.CTkFrame(top_frame, fg_color=self.CARD_BG, corner_radius=14)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=5)

        ctk.CTkLabel(form, text="Examiner Details", font=("Segoe UI", 16, "bold"),
                     text_color=self.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(15, 10))

        fields_frame = ctk.CTkFrame(form, fg_color="transparent")
        fields_frame.pack(fill="x", padx=20, pady=(0, 10))
        fields_frame.columnconfigure((0, 1), weight=1)

        self.entries = {}
        field_defs = [
            ("Name", 0, 0), ("Subject", 0, 1),
            ("Phone", 1, 0), ("Email", 1, 1),
        ]
        for label, row, col in field_defs:
            frm = ctk.CTkFrame(fields_frame, fg_color="transparent")
            frm.grid(row=row, column=col, padx=8, pady=6, sticky="ew")
            ctk.CTkLabel(frm, text=label, font=("Segoe UI", 12),
                         text_color=self.TEXT_SECONDARY).pack(anchor="w")
            entry = ctk.CTkEntry(frm, font=("Segoe UI", 13), fg_color=self.INPUT_BG,
                                 border_color="#2a3a5c", corner_radius=8, height=38)
            entry.pack(fill="x", pady=(3, 0))
            self.entries[label.lower()] = entry

        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(5, 15))

        self.save_btn = ctk.CTkButton(
            btn_frame, text="➕  Add Examiner", font=("Segoe UI", 13, "bold"),
            fg_color=self.SUCCESS, hover_color="#40916c", corner_radius=8,
            height=38, command=self._save_examiner,
        )
        self.save_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_frame, text="🔄  Clear", font=("Segoe UI", 13),
            fg_color="#4a5568", hover_color="#718096", corner_radius=8,
            height=38, command=self._clear_form,
        ).pack(side="left")

        # ── Search ──
        search_card = ctk.CTkFrame(top_frame, fg_color=self.CARD_BG, corner_radius=14)
        search_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=5)

        ctk.CTkLabel(search_card, text="🔍 Search", font=("Segoe UI", 16, "bold"),
                     text_color=self.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(15, 10))

        self.search_entry = ctk.CTkEntry(
            search_card, placeholder_text="Search by name, subject...",
            font=("Segoe UI", 13), fg_color=self.INPUT_BG,
            border_color="#2a3a5c", corner_radius=8, height=38,
        )
        self.search_entry.pack(fill="x", padx=20, pady=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self._load_table())

        # Stats in search card
        self.stats_label = ctk.CTkLabel(
            search_card, text="", font=("Segoe UI", 13),
            text_color=self.TEXT_MUTED,
        )
        self.stats_label.pack(anchor="w", padx=20, pady=(5, 15))

        # ── Table ──
        table_container = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=30, pady=(5, 25))

        # Column headers
        columns = ["ID", "Name", "Subject", "Phone", "Email", "Actions"]
        header_frame = ctk.CTkFrame(table_container, fg_color=self.ACCENT_BLUE, corner_radius=8)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        col_weights = [1, 3, 2, 2, 3, 2]
        for i, (name, w) in enumerate(zip(columns, col_weights)):
            header_frame.columnconfigure(i, weight=w)
            ctk.CTkLabel(header_frame, text=name, font=("Segoe UI", 13, "bold"),
                         text_color=self.TEXT_PRIMARY).grid(row=0, column=i, padx=10, pady=10, sticky="w")

        self.table_scroll = ctk.CTkScrollableFrame(table_container, fg_color="transparent")
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for i, w in enumerate(col_weights):
            self.table_scroll.columnconfigure(i, weight=w)

        self._load_table()

    def _load_table(self):
        for widget in self.table_scroll.winfo_children():
            widget.destroy()

        query = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        data = database.search_examiners(query) if query else database.get_all_examiners()

        self.stats_label.configure(text=f"Total: {len(data)} examiner(s)")

        if not data:
            ctk.CTkLabel(
                self.table_scroll, text="No examiners found.",
                font=("Segoe UI", 13), text_color=self.TEXT_MUTED,
            ).grid(row=0, column=0, columnspan=6, pady=30)
            return

        for row_idx, ex in enumerate(data):
            bg = self.CARD_BG if row_idx % 2 == 0 else "#1a2744"
            keys = ["examiner_id", "name", "subject", "phone", "email"]
            for col_idx, key in enumerate(keys):
                ctk.CTkLabel(
                    self.table_scroll, text=str(ex[key]), font=("Segoe UI", 12),
                    text_color=self.TEXT_PRIMARY, fg_color=bg, corner_radius=4,
                ).grid(row=row_idx, column=col_idx, padx=5, pady=3, sticky="ew")

            # Action buttons
            action_frame = ctk.CTkFrame(self.table_scroll, fg_color=bg, corner_radius=4)
            action_frame.grid(row=row_idx, column=5, padx=5, pady=3, sticky="ew")

            eid = ex["examiner_id"]
            ctk.CTkButton(
                action_frame, text="✏️", width=35, height=28,
                fg_color="#2563eb", hover_color="#1d4ed8", corner_radius=6,
                font=("Segoe UI", 12), command=lambda e=ex: self._edit_examiner(e),
            ).pack(side="left", padx=(5, 3), pady=3)

            ctk.CTkButton(
                action_frame, text="🗑️", width=35, height=28,
                fg_color=self.DANGER, hover_color="#c53030", corner_radius=6,
                font=("Segoe UI", 12), command=lambda id_=eid: self._delete_examiner(id_),
            ).pack(side="left", padx=(0, 5), pady=3)

    def _save_examiner(self):
        name = self.entries["name"].get().strip()
        subject = self.entries["subject"].get().strip()
        phone = self.entries["phone"].get().strip()
        email = self.entries["email"].get().strip()

        if not name or not subject:
            messagebox.showwarning("Validation Error", "Name and Subject are required.")
            return

        if email and not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messagebox.showwarning("Validation Error", "Please enter a valid email address.")
            return

        try:
            if self.editing_id:
                database.update_examiner(self.editing_id, name, subject, phone, email)
                messagebox.showinfo("Success", f"Examiner '{name}' updated successfully!")
            else:
                database.add_examiner(name, subject, phone, email)
                messagebox.showinfo("Success", f"Examiner '{name}' added successfully!")
            self._clear_form()
            self._load_table()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save examiner: {e}")

    def _edit_examiner(self, ex):
        self.editing_id = ex["examiner_id"]
        self.entries["name"].delete(0, "end")
        self.entries["name"].insert(0, ex["name"])
        self.entries["subject"].delete(0, "end")
        self.entries["subject"].insert(0, ex["subject"])
        self.entries["phone"].delete(0, "end")
        self.entries["phone"].insert(0, ex["phone"] or "")
        self.entries["email"].delete(0, "end")
        self.entries["email"].insert(0, ex["email"] or "")
        self.save_btn.configure(text="💾  Update Examiner")

    def _delete_examiner(self, examiner_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this examiner?"):
            try:
                database.delete_examiner(examiner_id)
                messagebox.showinfo("Deleted", "Examiner deleted successfully.")
                self._load_table()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete: {e}")

    def _clear_form(self):
        self.editing_id = None
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.save_btn.configure(text="➕  Add Examiner")

    def refresh(self):
        self._load_table()

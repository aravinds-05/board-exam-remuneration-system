"""
Dashboard screen — summary cards and recent evaluations.
"""

import customtkinter as ctk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database


class DashboardFrame(ctk.CTkFrame):
    """Main dashboard with summary cards and recent evaluations."""

    # Color palette
    BG = "#1a1a2e"
    CARD_BG = "#16213e"
    ACCENT_BLUE = "#0f3460"
    ACCENT_PURPLE = "#533483"
    ACCENT_PINK = "#e94560"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0aec0"
    TEXT_MUTED = "#718096"

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, corner_radius=0, **kwargs)
        self.build_ui()

    def build_ui(self):
        """Build the dashboard layout."""
        # Header
        header = ctk.CTkLabel(
            self, text="📊  Dashboard", font=("Segoe UI", 28, "bold"),
            text_color=self.TEXT_PRIMARY, anchor="w",
        )
        header.pack(fill="x", padx=30, pady=(25, 5))

        subtitle = ctk.CTkLabel(
            self, text="Overview of your remuneration system",
            font=("Segoe UI", 14), text_color=self.TEXT_SECONDARY, anchor="w",
        )
        subtitle.pack(fill="x", padx=30, pady=(0, 20))

        # Stats cards row
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=30, pady=(0, 20))
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="card")

        stats = database.get_dashboard_stats()

        cards_data = [
            ("👨‍🏫", "Total Examiners", str(stats["total_examiners"]), self.ACCENT_BLUE),
            ("📝", "Scripts Evaluated", f'{stats["total_scripts"]:,}', self.ACCENT_PURPLE),
            ("💰", "Total Payments", f'₹{stats["total_payments"]:,.2f}', "#1b4332"),
            ("📅", "Recent Activity", "See below", self.ACCENT_PINK),
        ]

        for col, (icon, title, value, color) in enumerate(cards_data):
            card = self._create_card(cards_frame, icon, title, value, color)
            card.grid(row=0, column=col, padx=8, pady=5, sticky="nsew")

        # Recent evaluations table
        table_header = ctk.CTkLabel(
            self, text="🕒  Recent Evaluations", font=("Segoe UI", 20, "bold"),
            text_color=self.TEXT_PRIMARY, anchor="w",
        )
        table_header.pack(fill="x", padx=30, pady=(10, 10))

        # Table container
        table_container = ctk.CTkFrame(self, fg_color=self.CARD_BG, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        # Column headers
        columns = ["Examiner", "Subject", "Scripts", "Date"]
        header_frame = ctk.CTkFrame(table_container, fg_color=self.ACCENT_BLUE, corner_radius=8)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        for i, col_name in enumerate(columns):
            header_frame.columnconfigure(i, weight=1)
            ctk.CTkLabel(
                header_frame, text=col_name, font=("Segoe UI", 13, "bold"),
                text_color=self.TEXT_PRIMARY,
            ).grid(row=0, column=i, padx=15, pady=10, sticky="w")

        # Scrollable rows
        scroll = ctk.CTkScrollableFrame(table_container, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for i in range(4):
            scroll.columnconfigure(i, weight=1)

        recent = database.get_recent_evaluations(limit=10)
        if not recent:
            ctk.CTkLabel(
                scroll, text="No evaluations yet. Start by adding examiners and evaluations.",
                font=("Segoe UI", 13), text_color=self.TEXT_MUTED,
            ).grid(row=0, column=0, columnspan=4, pady=30)
        else:
            for row_idx, ev in enumerate(recent):
                bg = self.CARD_BG if row_idx % 2 == 0 else "#1a2744"
                for col_idx, key in enumerate(["examiner_name", "subject", "scripts_evaluated", "evaluation_date"]):
                    val = str(ev[key])
                    ctk.CTkLabel(
                        scroll, text=val, font=("Segoe UI", 13),
                        text_color=self.TEXT_PRIMARY,
                        fg_color=bg, corner_radius=4,
                    ).grid(row=row_idx, column=col_idx, padx=5, pady=3, sticky="ew")

    def _create_card(self, parent, icon, title, value, color):
        """Create a summary stat card."""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=14, height=130)
        card.pack_propagate(False)

        ctk.CTkLabel(
            card, text=icon, font=("Segoe UI", 30),
        ).pack(anchor="w", padx=20, pady=(18, 0))

        ctk.CTkLabel(
            card, text=title, font=("Segoe UI", 12),
            text_color=self.TEXT_SECONDARY,
        ).pack(anchor="w", padx=20, pady=(6, 0))

        ctk.CTkLabel(
            card, text=value, font=("Segoe UI", 22, "bold"),
            text_color=self.TEXT_PRIMARY,
        ).pack(anchor="w", padx=20, pady=(2, 15))

        return card

    def refresh(self):
        """Refresh the dashboard data."""
        for widget in self.winfo_children():
            widget.destroy()
        self.build_ui()

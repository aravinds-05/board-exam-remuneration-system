"""
Data models for Board Exam Remuneration Management System.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Examiner:
    examiner_id: Optional[int] = None
    name: str = ""
    subject: str = ""
    phone: str = ""
    email: str = ""


@dataclass
class Evaluation:
    evaluation_id: Optional[int] = None
    examiner_id: int = 0
    scripts_evaluated: int = 0
    evaluation_date: str = ""


@dataclass
class Payment:
    payment_id: Optional[int] = None
    examiner_id: int = 0
    total_scripts: int = 0
    rate_per_script: float = 15.0
    total_payment: float = 0.0
    payment_date: str = ""

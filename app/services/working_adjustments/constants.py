from __future__ import annotations

from dataclasses import dataclass

SYSTEM_DIFFERENCE_ACCOUNT_CODE = "SYS-DIFF"
SYSTEM_DIFFERENCE_ACCOUNT_NAME = "فروقات ضبط الميزان"
LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION = "فرق مرحّل من نسخة أقدم — يلزم ربطه بالحساب المتسبب عند المراجعة."
BALANCE_LAYER_LABELS = {
    "opening": "افتتاحي",
    "movement": "حركات",
}


@dataclass
class AdjustmentLineRef:
    account_code: str
    account_name: str
    debit: float
    credit: float
    balance_layer: str = "movement"

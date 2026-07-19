from __future__ import annotations

from .financial_position_notes import FINANCIAL_POSITION_NOTES
from .income_statement_notes import INCOME_STATEMENT_NOTES


STATEMENT_NOTE_NETWORK = {
    "balance-sheet": {
        "title": "قائمة المركز المالي",
        "note_keys": [note.key for note in FINANCIAL_POSITION_NOTES],
    },
    "income-statement": {
        "title": "قائمة الربح أو الخسارة",
        "note_keys": [note.key for note in INCOME_STATEMENT_NOTES],
    },
    "equity-statement": {
        "title": "قائمة التغيرات في حقوق الملكية",
        "note_keys": [],
    },
    "cash-flow": {
        "title": "قائمة التدفقات النقدية",
        "note_keys": [],
    },
}


ALL_NOTES = {note.key: note for note in (*FINANCIAL_POSITION_NOTES, *INCOME_STATEMENT_NOTES)}

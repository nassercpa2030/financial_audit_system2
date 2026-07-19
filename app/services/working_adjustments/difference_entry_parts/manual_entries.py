from __future__ import annotations


def create_manual_entry(
    self,
    engagement_file,
    *,
    balance_layer: str,
    source_account_code: str,
    source_account_name: str,
    target_account_code: str,
    target_account_name: str,
    amount: float,
    description: str,
) -> dict[str, object]:
    amount = abs(float(amount or 0.0))
    if amount <= 0.000001:
        raise ValueError("أدخل مبلغًا صحيحًا أكبر من صفر.")
    source_account_name = str(source_account_name or "").strip()
    target_account_name = str(target_account_name or "").strip()
    source_account_code = str(source_account_code or "").strip()
    target_account_code = str(target_account_code or "").strip()
    if not source_account_name or not target_account_name:
        raise ValueError("اختر الحسابين المصدر والوجهة أولًا.")
    if source_account_name == target_account_name and source_account_code == target_account_code:
        raise ValueError("لا يمكن إنشاء قيد بين نفس الحساب ونفسه.")
    balance_layer = "opening" if str(balance_layer) == "opening" else "movement"
    payload = self._load_payload(engagement_file)
    entry_id, sequence = self._next_entry_id(payload)
    title = "قيد تسوية افتتاحي" if balance_layer == "opening" else "قيد تسوية حركة"
    entry = {
        "entry_id": entry_id,
        "sequence": sequence,
        "entry_type": "manual_adjustment",
        "title": title,
        "status": "approved",
        "entry_date": self._now().date().isoformat(),
        "source": "manual",
        "source_label": "إدخال يدوي من المراجع",
        "balance_layer": balance_layer,
        "balance_layer_label": self._layer_label(balance_layer),
        "description": str(description or "").strip() or title,
        "difference_summary": None,
        "lines": [
            {
                "line_id": "1",
                "account_code": target_account_code,
                "account_name": target_account_name,
                "description": "الطرف المدين",
                "debit": amount,
                "credit": 0.0,
                "line_role": "entry",
            },
            {
                "line_id": "2",
                "account_code": source_account_code,
                "account_name": source_account_name,
                "description": "الطرف الدائن",
                "debit": 0.0,
                "credit": amount,
                "line_role": "entry",
            },
        ],
        "pdf_relative_path": None,
        "xlsx_relative_path": None,
        "created_at": self._now().isoformat(),
        "updated_at": self._now().isoformat(),
        "approved_at": self._now().isoformat(),
    }
    pdf_relative, xlsx_relative = self._build_entry_artifacts(engagement_file, entry)
    entry["pdf_relative_path"] = pdf_relative
    entry["xlsx_relative_path"] = xlsx_relative
    payload.setdefault("entries", []).append(entry)
    self._save_payload(engagement_file, payload)
    return entry

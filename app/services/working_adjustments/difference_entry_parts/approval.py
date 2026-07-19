from __future__ import annotations


def approve_difference_entry(
    self,
    engagement_file,
    *,
    entry_id: str,
    closing_account_code: str,
    closing_account_name: str,
    entry_description: str | None = None,
) -> dict[str, object]:
    payload = self._load_payload(engagement_file)
    target = None
    for entry in payload.get("entries", []):
        if str(entry.get("entry_id")) == str(entry_id):
            target = entry
            break
    if target is None:
        raise ValueError("قيد التسوية المطلوب غير موجود.")
    if str(target.get("entry_type")) != "difference_settlement":
        raise ValueError("هذا الإجراء متاح فقط لقيد تسوية الفروقات.")
    closing_account_name = str(closing_account_name or "").strip()
    closing_account_code = str(closing_account_code or "").strip()
    if not closing_account_name:
        raise ValueError("اختر حساب إغلاق القيد أولًا.")
    for line in target.get("lines", []):
        if str(line.get("line_role")) == "closing_account":
            line["account_code"] = closing_account_code
            line["account_name"] = closing_account_name
            line["description"] = line.get("description") or "حساب إغلاق القيد"
    target["status"] = "approved"
    target["description"] = str(entry_description or target.get("description") or "").strip() or "قيد تسوية فروقات الميزان"
    target["approved_at"] = self._now().isoformat()
    target["updated_at"] = self._now().isoformat()
    pdf_relative, xlsx_relative = self._build_entry_artifacts(engagement_file, target)
    target["pdf_relative_path"] = pdf_relative
    target["xlsx_relative_path"] = xlsx_relative
    self._save_payload(engagement_file, payload)
    return target

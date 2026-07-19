from __future__ import annotations

import json
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models.engagement_file import EngagementFile
from app.models.reporting_system import EngagementReportSettings, ReportLibraryItem


CURRENT_WORD_TEMPLATE_CODE = "company_financial_statements_ar_two_years"

REPORT_STRUCTURE_SECTIONS = [
    {"code": "cover", "title_ar": "\u0627\u0644\u063a\u0644\u0627\u0641", "display_order": 10},
    {"code": "contents", "title_ar": "\u0635\u0641\u062d\u0629 \u0627\u0644\u0645\u062d\u062a\u0648\u064a\u0627\u062a", "display_order": 20},
    {"code": "auditor_report", "title_ar": "\u062a\u0642\u0631\u064a\u0631 \u0645\u0631\u0627\u062c\u0639 \u0627\u0644\u062d\u0633\u0627\u0628\u0627\u062a", "display_order": 30},
    {"code": "financial_position", "title_ar": "\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u0645\u0631\u0643\u0632 \u0627\u0644\u0645\u0627\u0644\u064a", "display_order": 40},
    {"code": "profit_or_loss", "title_ar": "\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u0631\u0628\u062d \u0623\u0648 \u0627\u0644\u062e\u0633\u0627\u0631\u0629 \u0648\u0627\u0644\u062f\u062e\u0644 \u0627\u0644\u0634\u0627\u0645\u0644 \u0627\u0644\u0622\u062e\u0631", "display_order": 50},
    {"code": "changes_in_equity", "title_ar": "\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u062a\u063a\u064a\u0631\u0627\u062a \u0641\u064a \u062d\u0642\u0648\u0642 \u0627\u0644\u0645\u0644\u0643\u064a\u0629", "display_order": 60},
    {"code": "cash_flows", "title_ar": "\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u062a\u062f\u0641\u0642\u0627\u062a \u0627\u0644\u0646\u0642\u062f\u064a\u0629", "display_order": 70},
    {"code": "accounting_policies", "title_ar": "\u0627\u0644\u0633\u064a\u0627\u0633\u0627\u062a \u0627\u0644\u0645\u062d\u0627\u0633\u0628\u064a\u0629", "display_order": 80},
    {"code": "notes", "title_ar": "\u0627\u0644\u0625\u064a\u0636\u0627\u062d\u0627\u062a \u062d\u0648\u0644 \u0627\u0644\u0642\u0648\u0627\u0626\u0645 \u0627\u0644\u0645\u0627\u0644\u064a\u0629", "display_order": 90},
    {"code": "approval", "title_ar": "\u0627\u0639\u062a\u0645\u0627\u062f \u0627\u0644\u0642\u0648\u0627\u0626\u0645 \u0627\u0644\u0645\u0627\u0644\u064a\u0629", "display_order": 100},
]

SEED_LIBRARY_ITEMS = [
    {
        "item_type": "opinion",
        "section_code": "auditor_report",
        "code": "unmodified",
        "title_ar": "\u0631\u0623\u064a \u063a\u064a\u0631 \u0645\u0639\u062f\u0644",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0646\u0635 \u0627\u0644\u0631\u0623\u064a \u063a\u064a\u0631 \u0627\u0644\u0645\u0639\u062f\u0644 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 10,
    },
    {
        "item_type": "opinion",
        "section_code": "auditor_report",
        "code": "qualified",
        "title_ar": "\u0631\u0623\u064a \u0645\u062a\u062d\u0641\u0638",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0646\u0635 \u0627\u0644\u0631\u0623\u064a \u0627\u0644\u0645\u062a\u062d\u0641\u0638 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": False,
        "display_order": 20,
    },
    {
        "item_type": "opinion_basis",
        "section_code": "auditor_report",
        "code": "standard_basis",
        "title_ar": "\u0623\u0633\u0627\u0633 \u0627\u0644\u0631\u0623\u064a",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0646\u0635 \u0623\u0633\u0627\u0633 \u0627\u0644\u0631\u0623\u064a \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 10,
    },
    {
        "item_type": "opinion_basis",
        "section_code": "auditor_report",
        "code": "qualified_basis",
        "title_ar": "\u0623\u0633\u0627\u0633 \u0627\u0644\u0631\u0623\u064a \u0627\u0644\u0645\u062a\u062d\u0641\u0638",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0646\u0635 \u0623\u0633\u0627\u0633 \u0627\u0644\u0631\u0623\u064a \u0627\u0644\u0645\u062a\u062d\u0641\u0638 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": False,
        "display_order": 20,
    },
    {
        "item_type": "accounting_policy",
        "section_code": "accounting_policies",
        "code": "cash",
        "title_ar": "\u0627\u0644\u0646\u0642\u062f \u0648\u0645\u0627 \u0641\u064a \u062d\u0643\u0645\u0647",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0633\u064a\u0627\u0633\u0629 \u0627\u0644\u0646\u0642\u062f \u0648\u0645\u0627 \u0641\u064a \u062d\u0643\u0645\u0647 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 10,
    },
    {
        "item_type": "accounting_policy",
        "section_code": "accounting_policies",
        "code": "receivables",
        "title_ar": "\u0627\u0644\u0630\u0645\u0645 \u0627\u0644\u0645\u062f\u064a\u0646\u0629",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0633\u064a\u0627\u0633\u0629 \u0627\u0644\u0630\u0645\u0645 \u0627\u0644\u0645\u062f\u064a\u0646\u0629 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 20,
    },
    {
        "item_type": "accounting_policy",
        "section_code": "accounting_policies",
        "code": "ppe",
        "title_ar": "\u0627\u0644\u0645\u0645\u062a\u0644\u0643\u0627\u062a \u0648\u0627\u0644\u0622\u0644\u0627\u062a \u0648\u0627\u0644\u0645\u0639\u062f\u0627\u062a",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0633\u064a\u0627\u0633\u0629 \u0627\u0644\u0645\u0645\u062a\u0644\u0643\u0627\u062a \u0648\u0627\u0644\u0622\u0644\u0627\u062a \u0648\u0627\u0644\u0645\u0639\u062f\u0627\u062a \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 30,
    },
    {
        "item_type": "accounting_policy",
        "section_code": "accounting_policies",
        "code": "revenue",
        "title_ar": "\u0627\u0644\u0625\u064a\u0631\u0627\u062f\u0627\u062a",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0633\u064a\u0627\u0633\u0629 \u0627\u0644\u0625\u064a\u0631\u0627\u062f\u0627\u062a \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 40,
    },
    {
        "item_type": "financial_note",
        "section_code": "notes",
        "code": "cash_note",
        "title_ar": "\u0627\u0644\u0646\u0642\u062f \u0648\u0645\u0627 \u0641\u064a \u062d\u0643\u0645\u0647",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0625\u064a\u0636\u0627\u062d \u0627\u0644\u0646\u0642\u062f \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 10,
    },
    {
        "item_type": "financial_note",
        "section_code": "notes",
        "code": "zakat_note",
        "title_ar": "\u0645\u062e\u0635\u0635 \u0627\u0644\u0632\u0643\u0627\u0629 \u0627\u0644\u0634\u0631\u0639\u064a\u0629",
        "body_ar": "\u0633\u064a\u062a\u0645 \u0625\u0636\u0627\u0641\u0629 \u0625\u064a\u0636\u0627\u062d \u0627\u0644\u0632\u0643\u0627\u0629 \u0644\u0627\u062d\u0642\u064b\u0627.",
        "is_default": True,
        "display_order": 20,
    },
]


@dataclass(frozen=True)
class ReportLibraryContext:
    template_code: str
    sections: list[dict]
    settings: EngagementReportSettings
    opinion_items: list[ReportLibraryItem]
    opinion_basis_items: list[ReportLibraryItem]
    policy_items: list[ReportLibraryItem]
    note_items: list[ReportLibraryItem]
    selected_policy_codes: list[str]
    selected_note_codes: list[str]
    custom_overrides: dict


class ReportLibraryService:
    def __init__(self, session: Session):
        self.session = session

    def ensure_seed_items(self, organization_id: int | None = None) -> None:
        organization_filter = (
            ReportLibraryItem.organization_id.is_(None)
            if organization_id is None
            else ReportLibraryItem.organization_id == organization_id
        )

        for item in SEED_LIBRARY_ITEMS:
            exists = (
                self.session.query(ReportLibraryItem)
                .filter(
                    organization_filter,
                    ReportLibraryItem.template_code == CURRENT_WORD_TEMPLATE_CODE,
                    ReportLibraryItem.item_type == item["item_type"],
                    ReportLibraryItem.code == item["code"],
                )
                .first()
            )
            if exists:
                exists.section_code = item["section_code"]
                exists.title_ar = item["title_ar"]
                exists.body_ar = item["body_ar"]
                exists.is_default = item["is_default"]
                exists.is_active = True
                exists.display_order = item["display_order"]
                self.session.add(exists)
                continue

            self.session.add(
                ReportLibraryItem(
                    organization_id=organization_id,
                    template_code=CURRENT_WORD_TEMPLATE_CODE,
                    item_type=item["item_type"],
                    section_code=item["section_code"],
                    code=item["code"],
                    title_ar=item["title_ar"],
                    body_ar=item["body_ar"],
                    is_default=item["is_default"],
                    is_active=True,
                    display_order=item["display_order"],
                )
            )
        self.session.commit()

    def get_or_create_settings(self, engagement_file: EngagementFile) -> EngagementReportSettings:
        settings = (
            self.session.query(EngagementReportSettings)
            .filter(EngagementReportSettings.file_id == engagement_file.id)
            .first()
        )
        if settings:
            return settings

        settings = EngagementReportSettings(
            file_id=engagement_file.id,
            template_code=CURRENT_WORD_TEMPLATE_CODE,
            opinion_code="unmodified",
            opinion_basis_code="standard_basis",
            selected_policy_codes_json=json.dumps(["cash", "receivables", "ppe", "revenue"], ensure_ascii=False),
            selected_note_codes_json=json.dumps(["cash_note", "zakat_note"], ensure_ascii=False),
            custom_overrides_json=json.dumps({}, ensure_ascii=False),
        )
        self.session.add(settings)
        self.session.commit()
        self.session.refresh(settings)
        return settings

    def build_context(self, engagement_file: EngagementFile) -> ReportLibraryContext:
        self.ensure_seed_items(organization_id=getattr(engagement_file, "organization_id", None))
        settings = self.get_or_create_settings(engagement_file)
        items = (
            self.session.query(ReportLibraryItem)
            .filter(
                ReportLibraryItem.template_code == settings.template_code,
                ReportLibraryItem.is_active.is_(True),
            )
            .filter(
                (ReportLibraryItem.organization_id.is_(None))
                | (ReportLibraryItem.organization_id == getattr(engagement_file, "organization_id", None))
            )
            .order_by(ReportLibraryItem.item_type, ReportLibraryItem.display_order, ReportLibraryItem.title_ar)
            .all()
        )

        selected_policy_codes = _load_json_list(settings.selected_policy_codes_json)
        selected_note_codes = _load_json_list(settings.selected_note_codes_json)
        custom_overrides = _load_json_dict(settings.custom_overrides_json)

        return ReportLibraryContext(
            template_code=settings.template_code,
            sections=REPORT_STRUCTURE_SECTIONS,
            settings=settings,
            opinion_items=[item for item in items if item.item_type == "opinion"],
            opinion_basis_items=[item for item in items if item.item_type == "opinion_basis"],
            policy_items=[item for item in items if item.item_type == "accounting_policy"],
            note_items=[item for item in items if item.item_type == "financial_note"],
            selected_policy_codes=selected_policy_codes,
            selected_note_codes=selected_note_codes,
            custom_overrides=custom_overrides,
        )

    def update_settings(
        self,
        engagement_file: EngagementFile,
        *,
        opinion_code: str | None,
        opinion_basis_code: str | None,
        selected_policy_codes: list[str],
        selected_note_codes: list[str],
        custom_overrides: dict | None = None,
    ) -> EngagementReportSettings:
        settings = self.get_or_create_settings(engagement_file)
        settings.opinion_code = opinion_code or None
        settings.opinion_basis_code = opinion_basis_code or None
        settings.selected_policy_codes_json = json.dumps(selected_policy_codes, ensure_ascii=False)
        settings.selected_note_codes_json = json.dumps(selected_note_codes, ensure_ascii=False)
        if custom_overrides is not None:
            settings.custom_overrides_json = json.dumps(custom_overrides, ensure_ascii=False)
        self.session.add(settings)
        self.session.commit()
        self.session.refresh(settings)
        return settings


def _load_json_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]



def _load_json_dict(raw: str | None) -> dict:
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}

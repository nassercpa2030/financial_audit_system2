from types import SimpleNamespace

from app.ui.file_view_context import build_file_detail_context


class FakeService:
    def __init__(self):
        self.calls = []
        self.repository = SimpleNamespace(session=object())
        self.odt_export_service = SimpleNamespace(build_reports_context=self._reports_context)
        self.review_service = SimpleNamespace(
            get_materiality=self._get_materiality,
            build_scope_context=self._build_scope_context,
        )

    def _record(self, name):
        self.calls.append(name)

    def get_archive_summary(self, _file):
        self._record("get_archive_summary")
        return {
            "archive_status_label": "غير مؤرشف",
            "total_versions_count": 0,
            "retained_versions_count": 0,
            "current_storage_mode_label": "كامل",
            "final_json_available": False,
            "supporting_archive_available": False,
            "archived_at_label": "—",
            "can_archive": False,
            "can_reopen": False,
            "archive_hint": "",
            "manifest_name": None,
            "final_json_name": None,
            "current_compressed_name": None,
            "supporting_archive_name": None,
            "download_links": {},
        }

    def get_partner_entries(self, _file):
        self._record("get_partner_entries")
        return [{"name": "A", "ratio": 100, "ratio_display": "100"}]

    def list_trial_balance_versions(self, _file_id):
        self._record("list_trial_balance_versions")
        return []

    def get_current_version_carry_forward_summary(self, _file):
        self._record("get_current_version_carry_forward_summary")
        return None

    def get_classification_memory_summary(self, _file):
        self._record("get_classification_memory_summary")
        return {}

    def get_statements_workspace(self, _file):
        self._record("get_statements_workspace")
        return {"available": True, "income_statement": {"summary": {}}, "balance_sheet": {"summary": {}}}

    def get_trial_balance_standardized_model(self, _file):
        self._record("get_trial_balance_standardized_model")
        return {"rows": []}

    def get_opening_balance_comparison(self, _file):
        self._record("get_opening_balance_comparison")
        return {"available": False, "rows": [], "summary": {}}

    def get_trial_balance_preview(self, _file, selected_sheet_name=None, header_row_number=None):
        self._record("get_trial_balance_preview")
        return {"rows": []}

    def _reports_context(self, _file, _workspace):
        self._record("build_reports_context")
        return {}

    def _get_materiality(self, _file, statements_workspace=None):
        self._record("get_materiality")
        return {
            "benchmark": "profit_before_tax",
            "benchmark_cards": {"profit_before_tax": {"label": "ربح قبل الضريبة", "value": 100, "display_value": "100"}},
            "percentage": 5,
            "performance_percent": 75,
            "performance_materiality": 75,
            "overall_materiality": 100,
            "qualitative": {},
            "qualitative_options": [],
            "approval_note": "",
            "approved_at": "",
        }

    def _build_scope_context(self, _file, standard_model=None, statements_workspace=None):
        self._record("build_scope_context")
        return {"summary": {}, "rows": []}


class DummyRole:
    code = "system_admin"
    name_ar = "مسؤول النظام"


class DummyUser:
    role = DummyRole()
    team = None
    organization = None


class DummyFile(SimpleNamespace):
    pass


def make_file():
    return DummyFile(
        id=1,
        file_status="draft",
        fiscal_year_label="2025",
        client_name="عميل اختبار",
        trial_balance_selected_sheet=None,
        trial_balance_header_row_index=None,
        trial_balance_original_name=None,
        show_comparative_columns=False,
        country_code="SA",
        reporting_framework="SOCPA_IFRS",
        tax_profile="zakat",
        retained_earnings_method="after_zakat_direct",
        report_language="ar",
        system_language="ar",
        zakat_period_mode="normal",
    )


def test_overview_screen_loads_only_its_needed_context():
    service = FakeService()
    context = build_file_detail_context(
        service=service,
        engagement_file=make_file(),
        active_section="overview",
        current_user=DummyUser(),
        acting_user_id=None,
        active_subpage_override="overview",
    )

    assert context["content_template"] == "files/screens/file/overview.html"
    assert "get_archive_summary" in service.calls
    assert "get_partner_entries" not in service.calls
    assert "get_materiality" not in service.calls
    assert "get_statements_workspace" not in service.calls


def test_review_scope_screen_loads_only_review_dependencies():
    service = FakeService()
    context = build_file_detail_context(
        service=service,
        engagement_file=make_file(),
        active_section="review",
        current_user=DummyUser(),
        acting_user_id=None,
        active_subpage_override="examination-scope",
    )

    assert context["content_template"] == "files/screens/review/examination_scope.html"
    assert "get_statements_workspace" in service.calls
    assert "get_trial_balance_standardized_model" in service.calls
    assert "get_materiality" in service.calls
    assert "build_scope_context" in service.calls
    assert "get_archive_summary" not in service.calls

from __future__ import annotations

from app.repositories.classification_memory_repository import ClassificationMemoryRepository
from app.repositories.engagement_file_repository import EngagementFileRepository
from app.repositories.trial_balance_version_repository import TrialBalanceVersionRepository
from app.services.classification_service import ClassificationService
from app.services.carry_forward_service import CarryForwardService
from app.services.file_service_carry_forward_mixin import FileServiceCarryForwardMixin
from app.services.file_service_classification_metadata_mixin import FileServiceClassificationMetadataMixin
from app.services.file_service_archive_mixin import FileServiceArchiveMixin
from app.services.file_service_core_mixin import FileServiceCoreMixin
from app.services.file_service_standard_model_mixin import FileServiceStandardModelMixin
from app.services.mapping_service import MappingService
from app.services.standardized_model_service import StandardizedModelService
from app.services.review.review_service import ReviewService
from app.services.file_service_trial_balance_ops_mixin import FileServiceTrialBalanceOpsMixin
from app.services.odt_export_service import ODTExportService
from app.services.statements import StatementsWorkspaceBuilder
from app.services.tb_parser_service import TBParserService
from app.services.excel import StandardizedMappingExcelService
from app.services.working_adjustment_service import WorkingAdjustmentService


class FileService(
    FileServiceArchiveMixin,
    FileServiceCarryForwardMixin,
    FileServiceClassificationMetadataMixin,
    FileServiceStandardModelMixin,
    FileServiceTrialBalanceOpsMixin,
    FileServiceCoreMixin,
):
    COLUMN_MAPPING_FIELDS = [
        ("account_display", "عمود الحساب كما يظهر"),
        ("account_code", "عمود رقم الحساب"),
        ("account_name", "عمود اسم الحساب"),
        ("opening_debit", "عمود الرصيد الافتتاحي المدين"),
        ("opening_credit", "عمود الرصيد الافتتاحي الدائن"),
        ("period_debit", "عمود حركة الفترة المدين"),
        ("period_credit", "عمود حركة الفترة الدائن"),
        ("closing_debit", "عمود الرصيد النهائي المدين"),
        ("closing_credit", "عمود الرصيد النهائي الدائن"),
        ("closing_balance", "عمود الرصيد النهائي الصافي"),
    ]

    def __init__(self, repository: EngagementFileRepository) -> None:
        self.repository = repository
        self.version_repository = TrialBalanceVersionRepository(repository.session)
        self.classification_memory_repository = ClassificationMemoryRepository(repository.session)
        self.mapping_service = MappingService()
        self.classification_service = ClassificationService(self)
        self.carry_forward_service = CarryForwardService(self)
        self.standardized_model_service = StandardizedModelService(self)
        self.review_service = ReviewService(self)
        self.statements_workspace_builder = StatementsWorkspaceBuilder()
        self.odt_export_service = ODTExportService()
        self.standardized_excel_service = StandardizedMappingExcelService(self)
        self.working_adjustment_service = WorkingAdjustmentService(self)
        self.tb_parser = TBParserService(
            standardized_model_builder=self._build_standardized_model,
            load_mapping=self._load_mapping,
            load_account_tabs=self._load_account_tabs,
            get_mapping_fields=self.get_mapping_fields,
            mapping_service=self.mapping_service,
        )

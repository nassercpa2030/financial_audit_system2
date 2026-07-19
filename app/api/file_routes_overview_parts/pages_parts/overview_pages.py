from __future__ import annotations

from fastapi import Query, Request

from .common import render_standard_workspace


def file_overview_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section="overview", acting_user_id=acting_user_id)


def file_profile_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section="overview", acting_user_id=acting_user_id, active_subpage_override="profile")


def file_partners_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section="overview", acting_user_id=acting_user_id, active_subpage_override="partners")


def file_assets_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section="overview", acting_user_id=acting_user_id, active_subpage_override="assets")

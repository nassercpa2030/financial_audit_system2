from __future__ import annotations

import json
from collections import Counter

from sqlalchemy import desc, select

from app.models.access_control import User
from app.models.audit_log import AuditEvent


def _safe_json_loads(value: str | None) -> dict:
    if not value:
        return {}
    try:
        loaded = json.loads(value)
        return loaded if isinstance(loaded, dict) else {}
    except Exception:
        return {}


def load_file_audit_history(session, engagement_file, *, limit: int = 100) -> dict:
    if session is None or not hasattr(session, "execute"):
        return {
            "available": False,
            "events": [],
            "summary_cards": [
                {"label": "إجمالي الأحداث", "value": 0, "icon": "ti ti-activity-heartbeat"},
                {"label": "أحدث جهة تعديل", "value": "—", "icon": "ti ti-user-check"},
                {"label": "آخر حدث", "value": "—", "icon": "ti ti-clock-hour-4"},
                {"label": "أكثر قسم نشاطًا", "value": "—", "icon": "ti ti-folders"},
            ],
            "area_options": [{"key": "", "label": "كل الأقسام"}],
            "action_options": [{"key": "", "label": "كل العمليات"}],
            "latest_event": None,
        }
    rows = session.execute(
        select(AuditEvent, User.full_name)
        .outerjoin(User, User.id == AuditEvent.user_id)
        .where(AuditEvent.engagement_file_id == engagement_file.id)
        .order_by(desc(AuditEvent.created_at), desc(AuditEvent.id))
        .limit(limit)
    ).all()

    events = []
    area_counts: Counter[str] = Counter()
    action_counts: Counter[str] = Counter()
    latest_event = None

    for event, full_name in rows:
        details = _safe_json_loads(getattr(event, 'details_json', None))
        actor_name = full_name or 'عملية نظامية'
        item = {
            'id': event.id,
            'public_code': event.public_code or '',
            'area_key': event.area_key,
            'action_key': event.action_key,
            'summary': event.summary,
            'details': details,
            'details_items': list(details.items()),
            'actor_name': actor_name,
            'request_method': event.request_method or '—',
            'request_path': event.request_path or '—',
            'created_at': event.created_at,
            'created_at_display': event.created_at.strftime('%Y-%m-%d %H:%M') if event.created_at else '—',
        }
        if latest_event is None:
            latest_event = item
        area_counts[event.area_key] += 1
        action_counts[event.action_key] += 1
        events.append(item)

    summary_cards = [
        {'label': 'إجمالي الأحداث', 'value': len(events), 'icon': 'ti ti-activity-heartbeat'},
        {'label': 'أحدث جهة تعديل', 'value': latest_event['actor_name'] if latest_event else '—', 'icon': 'ti ti-user-check'},
        {'label': 'آخر حدث', 'value': latest_event['created_at_display'] if latest_event else '—', 'icon': 'ti ti-clock-hour-4'},
        {'label': 'أكثر قسم نشاطًا', 'value': (area_counts.most_common(1)[0][0] if area_counts else '—'), 'icon': 'ti ti-folders'},
    ]
    area_options = [{'key': '', 'label': 'كل الأقسام'}] + [
        {'key': key, 'label': key, 'count': count} for key, count in area_counts.most_common()
    ]
    action_options = [{'key': '', 'label': 'كل العمليات'}] + [
        {'key': key, 'label': key, 'count': count} for key, count in action_counts.most_common()
    ]
    return {
        'available': True,
        'events': events,
        'summary_cards': summary_cards,
        'area_options': area_options,
        'action_options': action_options,
        'latest_event': latest_event,
    }


def load_latest_file_activity(session, engagement_file) -> dict:
    payload = load_file_audit_history(session, engagement_file, limit=1)
    latest_event = payload.get('latest_event')
    if latest_event:
        return latest_event
    updated_at = getattr(engagement_file, 'updated_at', None)
    return {
        'actor_name': '—',
        'summary': 'آخر تحديث محفوظ للملف',
        'created_at': updated_at,
        'created_at_display': updated_at.strftime('%Y-%m-%d %H:%M') if updated_at else '—',
        'area_key': '',
        'action_key': '',
        'request_method': '—',
        'request_path': '—',
        'details': {},
        'details_items': [],
    }

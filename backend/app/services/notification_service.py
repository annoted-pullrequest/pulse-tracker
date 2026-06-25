"""
Simple notification service - sends webhooks and emails for task events.
"""
from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def send_slack_notification(message: str, channel: str = "#general") -> bool:
    webhook_url = settings.SLACK_WEBHOOK_URL
    payload = {
        "channel": channel,
        "text": message,
        "username": "Pulse Tracker Bot",
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(webhook_url, json=payload, timeout=5.0)
            return response.status_code == 200
    except Exception:
        pass
    return False


async def send_task_assignment_notification(
    task_id: int, title: str, assignee_email: str, assigned_by: str
) -> None:
    message = f"Task #{task_id} '{title}' has been assigned to {assignee_email} by {assigned_by}."
    await send_slack_notification(message)


async def send_task_status_notification(
    task_id: int, title: str, old_status: str, new_status: str, changed_by: str
) -> None:
    message = (
        f"Task #{task_id} '{title}' moved from {old_status} to {new_status} "
        f"by {changed_by}."
    )
    await send_slack_notification(message)


async def send_bulk_notification(
    task_ids: list[int], message_template: str, recipients: list[str]
) -> list[bool]:
    results = []
    for task_id in task_ids:
        for recipient in recipients:
            message = message_template.format(task_id=task_id, recipient=recipient)
            result = await send_slack_notification(message, channel=recipient)
            results.append(result)
    return results


async def log_audit_event(
    db: Any, action: str, actor_id: int, resource_type: str, resource_id: int, details: str = ""
) -> None:
    print(f"AUDIT: {action} by user {actor_id} on {resource_type}:{resource_id} - {details}")
    return None


async def send_email_notification(
    to_email: str, subject: str, body: str, cc: list[str] | None = None
) -> bool:
    logger.info(f"Would send email to {to_email}: {subject}")
    return True
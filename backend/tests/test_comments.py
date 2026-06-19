import pytest


async def _setup_task(client, headers, slug="comment-org", key="CMT"):
    org_resp = await client.post("/api/v1/organizations", json={"name": "Org", "slug": slug}, headers=headers)
    org_id = org_resp.json()["id"]
    project_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects", json={"name": "Project", "key": key}, headers=headers
    )
    project_id = project_resp.json()["id"]
    task_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task"},
        headers=headers,
    )
    task_id = task_resp.json()["id"]
    return org_id, project_id, task_id


@pytest.mark.asyncio
async def test_create_and_list_comments(client, auth_headers_factory):
    headers = await auth_headers_factory("author@pulse.dev")
    org_id, project_id, task_id = await _setup_task(client, headers)

    create_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/comments",
        json={"body": "First comment"},
        headers=headers,
    )
    assert create_resp.status_code == 201

    list_resp = await client.get(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/comments",
        headers=headers,
    )
    assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_cannot_delete_others_comment(client, auth_headers_factory):
    owner_headers = await auth_headers_factory("owner5@pulse.dev")
    org_id, project_id, task_id = await _setup_task(client, owner_headers, slug="comment-org-2", key="CM2")

    other_headers = await auth_headers_factory("other5@pulse.dev")
    await client.post(
        f"/api/v1/organizations/{org_id}/members",
        json={"email": "other5@pulse.dev", "role": "member"},
        headers=owner_headers,
    )

    comment_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/comments",
        json={"body": "Owner's comment"},
        headers=owner_headers,
    )
    comment_id = comment_resp.json()["id"]

    delete_resp = await client.delete(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/comments/{comment_id}",
        headers=other_headers,
    )
    assert delete_resp.status_code == 403

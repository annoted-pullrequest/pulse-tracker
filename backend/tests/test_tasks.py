import pytest


async def _setup_org_and_project(client, headers, slug="task-org", key="TSK"):
    org_resp = await client.post("/api/v1/organizations", json={"name": "Org", "slug": slug}, headers=headers)
    org_id = org_resp.json()["id"]
    project_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects",
        json={"name": "Project", "key": key},
        headers=headers,
    )
    project_id = project_resp.json()["id"]
    return org_id, project_id


@pytest.mark.asyncio
async def test_create_task_assigns_sequential_numbers(client, auth_headers_factory):
    headers = await auth_headers_factory("creator@pulse.dev")
    org_id, project_id = await _setup_org_and_project(client, headers)

    first = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task one"},
        headers=headers,
    )
    second = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task two"},
        headers=headers,
    )
    assert first.json()["task_number"] == 1
    assert second.json()["task_number"] == 2


@pytest.mark.asyncio
async def test_cannot_assign_task_to_non_member(client, auth_headers_factory):
    headers = await auth_headers_factory("creator2@pulse.dev")
    outsider_headers = await auth_headers_factory("outsider2@pulse.dev")
    org_id, project_id = await _setup_org_and_project(client, headers, slug="task-org-2", key="TS2")

    me_resp = await client.get("/api/v1/auth/me", headers=outsider_headers)
    outsider_id = me_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task", "assignee_id": outsider_id},
        headers=headers,
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_invalid_status_transition_rejected(client, auth_headers_factory):
    headers = await auth_headers_factory("creator3@pulse.dev")
    org_id, project_id = await _setup_org_and_project(client, headers, slug="task-org-3", key="TS3")

    task_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task"},
        headers=headers,
    )
    task_id = task_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/status",
        json={"status": "done"},
        headers=headers,
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_valid_status_transition_chain(client, auth_headers_factory):
    headers = await auth_headers_factory("creator4@pulse.dev")
    org_id, project_id = await _setup_org_and_project(client, headers, slug="task-org-4", key="TS4")

    task_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
        json={"title": "Task"},
        headers=headers,
    )
    task_id = task_resp.json()["id"]

    base = f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks/{task_id}/status"
    for next_status in ("in_progress", "in_review", "done"):
        resp = await client.patch(base, json={"status": next_status}, headers=headers)
        assert resp.status_code == 200, resp.text
        assert resp.json()["status"] == next_status


@pytest.mark.asyncio
async def test_task_pagination(client, auth_headers_factory):
    headers = await auth_headers_factory("creator5@pulse.dev")
    org_id, project_id = await _setup_org_and_project(client, headers, slug="task-org-5", key="TS5")

    for i in range(5):
        await client.post(
            f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks",
            json={"title": f"Task {i}"},
            headers=headers,
        )

    resp = await client.get(
        f"/api/v1/organizations/{org_id}/projects/{project_id}/tasks?page=1&page_size=2",
        headers=headers,
    )
    body = resp.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert body["page"] == 1

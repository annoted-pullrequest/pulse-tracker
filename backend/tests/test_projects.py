import pytest


async def _create_org(client, headers, slug="proj-org"):
    resp = await client.post("/api/v1/organizations", json={"name": "Org", "slug": slug}, headers=headers)
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_create_and_list_projects(client, auth_headers_factory):
    headers = await auth_headers_factory("pm@pulse.dev")
    org_id = await _create_org(client, headers)

    create_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects",
        json={"name": "Engineering", "key": "ENG", "description": "core"},
        headers=headers,
    )
    assert create_resp.status_code == 201

    list_resp = await client.get(f"/api/v1/organizations/{org_id}/projects", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_duplicate_project_key_in_same_org_rejected(client, auth_headers_factory):
    headers = await auth_headers_factory("pm2@pulse.dev")
    org_id = await _create_org(client, headers, slug="proj-org-2")

    payload = {"name": "Engineering", "key": "ENG"}
    first = await client.post(f"/api/v1/organizations/{org_id}/projects", json=payload, headers=headers)
    second = await client.post(f"/api/v1/organizations/{org_id}/projects", json=payload, headers=headers)
    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.asyncio
async def test_project_not_found_in_wrong_org(client, auth_headers_factory):
    headers = await auth_headers_factory("pm3@pulse.dev")
    org_a = await _create_org(client, headers, slug="org-a")
    org_b = await _create_org(client, headers, slug="org-b")

    project_resp = await client.post(
        f"/api/v1/organizations/{org_a}/projects", json={"name": "A Project", "key": "APJ"}, headers=headers
    )
    project_id = project_resp.json()["id"]

    # Same caller, same org membership, but project belongs to org_a not org_b.
    resp = await client.get(f"/api/v1/organizations/{org_b}/projects/{project_id}", headers=headers)
    assert resp.status_code == 404

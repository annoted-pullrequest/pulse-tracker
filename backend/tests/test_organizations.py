import pytest


@pytest.mark.asyncio
async def test_create_org_makes_creator_admin(client, auth_headers_factory):
    headers = await auth_headers_factory("owner@pulse.dev")
    resp = await client.post(
        "/api/v1/organizations", json={"name": "Acme", "slug": "acme"}, headers=headers
    )
    assert resp.status_code == 201
    org_id = resp.json()["id"]

    members_resp = await client.get(f"/api/v1/organizations/{org_id}/members", headers=headers)
    assert members_resp.status_code == 200
    members = members_resp.json()
    assert len(members) == 1
    assert members[0]["role"] == "admin"


@pytest.mark.asyncio
async def test_duplicate_org_slug_rejected(client, auth_headers_factory):
    headers = await auth_headers_factory("owner2@pulse.dev")
    await client.post("/api/v1/organizations", json={"name": "Acme", "slug": "dup-slug"}, headers=headers)
    second = await client.post(
        "/api/v1/organizations", json={"name": "Acme Two", "slug": "dup-slug"}, headers=headers
    )
    assert second.status_code == 409


@pytest.mark.asyncio
async def test_non_member_cannot_access_org(client, auth_headers_factory):
    owner_headers = await auth_headers_factory("owner3@pulse.dev")
    outsider_headers = await auth_headers_factory("outsider@pulse.dev")

    org_resp = await client.post(
        "/api/v1/organizations", json={"name": "Acme", "slug": "acme3"}, headers=owner_headers
    )
    org_id = org_resp.json()["id"]

    resp = await client.get(f"/api/v1/organizations/{org_id}/projects", headers=outsider_headers)
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_member_cannot_invite_others(client, auth_headers_factory):
    owner_headers = await auth_headers_factory("owner4@pulse.dev")
    member_headers = await auth_headers_factory("member4@pulse.dev")

    org_resp = await client.post(
        "/api/v1/organizations", json={"name": "Acme", "slug": "acme4"}, headers=owner_headers
    )
    org_id = org_resp.json()["id"]

    await client.post(
        f"/api/v1/organizations/{org_id}/members",
        json={"email": "member4@pulse.dev", "role": "member"},
        headers=owner_headers,
    )

    resp = await client.post(
        f"/api/v1/organizations/{org_id}/members",
        json={"email": "owner4@pulse.dev", "role": "member"},
        headers=member_headers,
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_cannot_remove_last_admin(client, auth_headers_factory):
    owner_headers = await auth_headers_factory("solo-admin@pulse.dev")
    org_resp = await client.post(
        "/api/v1/organizations", json={"name": "Solo", "slug": "solo-admin-org"}, headers=owner_headers
    )
    org_id = org_resp.json()["id"]

    members_resp = await client.get(f"/api/v1/organizations/{org_id}/members", headers=owner_headers)
    membership_id = members_resp.json()[0]["id"]

    resp = await client.delete(
        f"/api/v1/organizations/{org_id}/members/{membership_id}", headers=owner_headers
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_list_my_organizations_only_returns_memberships(client, auth_headers_factory):
    alice_headers = await auth_headers_factory("alice-orgs@pulse.dev")
    bob_headers = await auth_headers_factory("bob-orgs@pulse.dev")

    await client.post("/api/v1/organizations", json={"name": "Alice Org", "slug": "alice-org"}, headers=alice_headers)
    await client.post("/api/v1/organizations", json={"name": "Bob Org", "slug": "bob-org"}, headers=bob_headers)

    alice_orgs = await client.get("/api/v1/organizations", headers=alice_headers)
    assert alice_orgs.status_code == 200
    slugs = [o["slug"] for o in alice_orgs.json()]
    assert "alice-org" in slugs
    assert "bob-org" not in slugs

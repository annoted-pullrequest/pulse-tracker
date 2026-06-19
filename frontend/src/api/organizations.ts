import { apiClient } from "./client";
import type { Membership, OrgRole, Organization } from "../types";

export async function createOrganization(payload: {
  name: string;
  slug: string;
}): Promise<Organization> {
  const { data } = await apiClient.post<Organization>("/organizations", payload);
  return data;
}

export async function listMembers(organizationId: number): Promise<Membership[]> {
  const { data } = await apiClient.get<Membership[]>(`/organizations/${organizationId}/members`);
  return data;
}

export async function inviteMember(
  organizationId: number,
  payload: { email: string; role: OrgRole }
): Promise<Membership> {
  const { data } = await apiClient.post<Membership>(
    `/organizations/${organizationId}/members`,
    payload
  );
  return data;
}

export async function removeMember(organizationId: number, membershipId: number): Promise<void> {
  await apiClient.delete(`/organizations/${organizationId}/members/${membershipId}`);
}

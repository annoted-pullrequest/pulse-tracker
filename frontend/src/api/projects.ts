import { apiClient } from "./client";
import type { Project } from "../types";

export async function listProjects(organizationId: number): Promise<Project[]> {
  const { data } = await apiClient.get<Project[]>(`/organizations/${organizationId}/projects`);
  return data;
}

export async function getProject(organizationId: number, projectId: number): Promise<Project> {
  const { data } = await apiClient.get<Project>(
    `/organizations/${organizationId}/projects/${projectId}`
  );
  return data;
}

export async function createProject(
  organizationId: number,
  payload: { name: string; key: string; description?: string }
): Promise<Project> {
  const { data } = await apiClient.post<Project>(
    `/organizations/${organizationId}/projects`,
    payload
  );
  return data;
}

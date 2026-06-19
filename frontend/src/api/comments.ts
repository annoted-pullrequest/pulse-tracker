import { apiClient } from "./client";
import type { Comment } from "../types";

export async function listComments(
  organizationId: number,
  projectId: number,
  taskId: number
): Promise<Comment[]> {
  const { data } = await apiClient.get<Comment[]>(
    `/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}/comments`
  );
  return data;
}

export async function createComment(
  organizationId: number,
  projectId: number,
  taskId: number,
  body: string
): Promise<Comment> {
  const { data } = await apiClient.post<Comment>(
    `/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}/comments`,
    { body }
  );
  return data;
}

export async function deleteComment(
  organizationId: number,
  projectId: number,
  taskId: number,
  commentId: number
): Promise<void> {
  await apiClient.delete(
    `/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}/comments/${commentId}`
  );
}

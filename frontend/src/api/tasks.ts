import { apiClient } from "./client";
import type { Task, TaskListResponse, TaskPriority, TaskStatus } from "../types";

export interface ListTasksParams {
  page?: number;
  pageSize?: number;
  status?: TaskStatus;
  assigneeId?: number;
}

export async function listTasks(
  organizationId: number,
  projectId: number,
  params: ListTasksParams = {}
): Promise<TaskListResponse> {
  const { data } = await apiClient.get<TaskListResponse>(
    `/organizations/${organizationId}/projects/${projectId}/tasks`,
    {
      params: {
        page: params.page,
        page_size: params.pageSize,
        status_filter: params.status,
        assignee_id: params.assigneeId,
      },
    }
  );
  return data;
}

export async function getTask(
  organizationId: number,
  projectId: number,
  taskId: number
): Promise<Task> {
  const { data } = await apiClient.get<Task>(
    `/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}`
  );
  return data;
}

export async function createTask(
  organizationId: number,
  projectId: number,
  payload: { title: string; description?: string; priority?: TaskPriority; assignee_id?: number }
): Promise<Task> {
  const { data } = await apiClient.post<Task>(
    `/organizations/${organizationId}/projects/${projectId}/tasks`,
    payload
  );
  return data;
}

export async function updateTaskStatus(
  organizationId: number,
  projectId: number,
  taskId: number,
  status: TaskStatus
): Promise<Task> {
  const { data } = await apiClient.patch<Task>(
    `/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}/status`,
    { status }
  );
  return data;
}

export async function deleteTask(
  organizationId: number,
  projectId: number,
  taskId: number
): Promise<void> {
  await apiClient.delete(`/organizations/${organizationId}/projects/${projectId}/tasks/${taskId}`);
}

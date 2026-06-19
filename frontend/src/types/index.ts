export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
}

export type OrgRole = "admin" | "member";

export interface Organization {
  id: number;
  name: string;
  slug: string;
}

export interface Membership {
  id: number;
  role: OrgRole;
  user: User;
}

export interface Project {
  id: number;
  organization_id: number;
  name: string;
  key: string;
  description: string | null;
  is_archived: boolean;
}

export type TaskStatus = "todo" | "in_progress" | "in_review" | "done";
export type TaskPriority = "low" | "medium" | "high" | "urgent";

export interface Task {
  id: number;
  project_id: number;
  task_number: number;
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  assignee: User | null;
  created_by_id: number;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  page: number;
  page_size: number;
}

export interface Comment {
  id: number;
  task_id: number;
  body: string;
  author: User;
}

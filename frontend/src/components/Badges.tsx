import type { TaskPriority, TaskStatus } from "../types";

const STATUS_LABELS: Record<TaskStatus, string> = {
  todo: "To Do",
  in_progress: "In Progress",
  in_review: "In Review",
  done: "Done",
};

const STATUS_COLORS: Record<TaskStatus, string> = {
  todo: "#9aa1ae",
  in_progress: "#5b8def",
  in_review: "#d9a441",
  done: "#4caf7d",
};

const PRIORITY_COLORS: Record<TaskPriority, string> = {
  low: "#9aa1ae",
  medium: "#5b8def",
  high: "#d9a441",
  urgent: "#e25c5c",
};

export function StatusBadge({ status }: { status: TaskStatus }) {
  return (
    <span className="badge" style={{ borderColor: STATUS_COLORS[status], color: STATUS_COLORS[status] }}>
      {STATUS_LABELS[status]}
    </span>
  );
}

export function PriorityBadge({ priority }: { priority: TaskPriority }) {
  return (
    <span
      className="badge"
      style={{ borderColor: PRIORITY_COLORS[priority], color: PRIORITY_COLORS[priority] }}
    >
      {priority.toUpperCase()}
    </span>
  );
}

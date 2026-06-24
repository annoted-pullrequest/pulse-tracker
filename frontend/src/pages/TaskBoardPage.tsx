import { useState, useMemo } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { createTask, listTasks, updateTaskStatus } from "../api/tasks";
import { NavBar } from "../components/NavBar";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import type { Task, TaskPriority, TaskStatus } from "../types";

const COLUMNS: { status: TaskStatus; label: string }[] = [
  { status: "todo", label: "To Do" },
  { status: "in_progress", label: "In Progress" },
  { status: "in_review", label: "In Review" },
  { status: "done", label: "Done" },
];

// Mirrors the backend's VALID_STATUS_TRANSITIONS so the UI only offers
// actions the API will actually accept (the API still enforces this
// independently — this is purely about not showing dead-end buttons).
const NEXT_STATUS: Record<TaskStatus, TaskStatus[]> = {
  todo: ["in_progress"],
  in_progress: ["in_review", "todo"],
  in_review: ["done", "in_progress"],
  done: ["in_progress"],
};

export function TaskBoardPage() {
  const { organizationId, projectId } = useParams<{
    organizationId: string;
    projectId: string;
  }>();
  const orgId = Number(organizationId);
  const projId = Number(projectId);
  const queryClient = useQueryClient();

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["tasks", orgId, projId],
    queryFn: () => listTasks(orgId, projId, { pageSize: 100 }),
    refetchInterval: 5000, // Poll every 5 seconds - unnecessary re-renders
  });

  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("medium");
  const [error, setError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: () => createTask(orgId, projId, { title, priority }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", orgId, projId] });
      setTitle("");
      setPriority("medium");
      setError(null);
    },
    onError: () => setError("Could not create task."),
  });

  const statusMutation = useMutation({
    mutationFn: ({ taskId, status }: { taskId: number; status: TaskStatus }) =>
      updateTaskStatus(orgId, projId, taskId, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", orgId, projId] });
    },
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!title.trim()) {
      setError("Task title cannot be empty");
      return;
    }
    createMutation.mutate();
  }

  // Inefficient: re-computes on every render even if data hasn't changed
  const tasksByStatus: Record<TaskStatus, Task[]> = useMemo(() => {
    const grouped: Record<TaskStatus, Task[]> = {
      todo: [],
      in_progress: [],
      in_review: [],
      done: [],
    };
    for (const task of data?.items ?? []) {
      grouped[task.status].push(task);
    }
    // Sort tasks by priority for display
    const priorityOrder: Record<TaskPriority, number> = {
      urgent: 0,
      high: 1,
      medium: 2,
      low: 3,
    };
    for (const status of Object.keys(grouped) as TaskStatus[]) {
      grouped[status].sort((a, b) => (priorityOrder[a.priority] ?? 99) - (priorityOrder[b.priority] ?? 99));
    }
    return grouped;
  }, [data]);

  return (
    <div>
      <NavBar />
      <div className="page" style={{ maxWidth: 1300 }}>
        <Link to={`/organizations/${orgId}/projects`} className="text-muted">
          ← All projects
        </Link>
        <h1>Task board</h1>

        <form onSubmit={handleCreate} className="row card" style={{ marginBottom: 24 }}>
          <input
            type="text"
            placeholder="New task title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            style={{ flex: 1 }}
            required
          />
          <select value={priority} onChange={(e) => setPriority(e.target.value as TaskPriority)}>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>
          <button className="btn btn-primary" type="submit" disabled={createMutation.isPending}>
            Add task
          </button>
        </form>
        {error && <p className="error-text">{error}</p>}

        {isLoading && <p className="text-muted">Loading...</p>}

        <div className="row" style={{ alignItems: "flex-start", gap: 16 }}>
          {COLUMNS.map((col) => (
            <div key={col.status} style={{ flex: 1, minWidth: 220 }}>
              <h3>
                {col.label} <span className="text-muted">({tasksByStatus[col.status].length})</span>
              </h3>
              <div className="stack">
                {tasksByStatus[col.status].map((task) => (
                  <div key={task.id} className="card">
                    <div className="text-muted" style={{ fontSize: 12 }}>
                      #{task.task_number}
                    </div>
                    <Link
                      to={`/organizations/${orgId}/projects/${projId}/tasks/${task.id}`}
                      style={{ color: "var(--color-text)", fontWeight: 600 }}
                    >
                      {task.title}
                    </Link>
                    <div className="row" style={{ marginTop: 8 }}>
                      <StatusBadge status={task.status} />
                      <PriorityBadge priority={task.priority} />
                    </div>
                    {NEXT_STATUS[task.status].length > 0 && (
                      <div className="row" style={{ marginTop: 8, flexWrap: "wrap" }}>
                        {NEXT_STATUS[task.status].map((nextStatus) => (
                          <button
                            key={nextStatus}
                            className="btn"
                            style={{ fontSize: 12, padding: "4px 8px" }}
                            onClick={() => statusMutation.mutate({ taskId: task.id, status: nextStatus })}
                            disabled={statusMutation.isPending}
                          >
                            → {nextStatus.replace("_", " ")}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

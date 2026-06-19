import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { getTask } from "../api/tasks";
import { createComment, listComments } from "../api/comments";
import { NavBar } from "../components/NavBar";
import { PriorityBadge, StatusBadge } from "../components/Badges";

export function TaskDetailPage() {
  const { organizationId, projectId, taskId } = useParams<{
    organizationId: string;
    projectId: string;
    taskId: string;
  }>();
  const orgId = Number(organizationId);
  const projId = Number(projectId);
  const tId = Number(taskId);
  const queryClient = useQueryClient();

  const { data: task } = useQuery({
    queryKey: ["task", orgId, projId, tId],
    queryFn: () => getTask(orgId, projId, tId),
  });

  const { data: comments, isLoading: commentsLoading } = useQuery({
    queryKey: ["comments", orgId, projId, tId],
    queryFn: () => listComments(orgId, projId, tId),
  });

  const [body, setBody] = useState("");

  const createCommentMutation = useMutation({
    mutationFn: () => createComment(orgId, projId, tId, body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["comments", orgId, projId, tId] });
      setBody("");
    },
  });

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (body.trim().length === 0) return;
    createCommentMutation.mutate();
  }

  return (
    <div>
      <NavBar />
      <div className="page" style={{ maxWidth: 700 }}>
        <Link to={`/organizations/${orgId}/projects/${projId}/tasks`} className="text-muted">
          ← Task board
        </Link>

        {task && (
          <div className="card" style={{ marginTop: 12 }}>
            <div className="text-muted">Task #{task.task_number}</div>
            <h2 style={{ marginTop: 4 }}>{task.title}</h2>
            <div className="row">
              <StatusBadge status={task.status} />
              <PriorityBadge priority={task.priority} />
            </div>
            {task.description && <p style={{ marginTop: 12 }}>{task.description}</p>}
            <p className="text-muted">
              Assignee: {task.assignee ? task.assignee.full_name : "Unassigned"}
            </p>
          </div>
        )}

        <h3 style={{ marginTop: 24 }}>Comments</h3>
        {commentsLoading && <p className="text-muted">Loading comments...</p>}
        <div className="stack">
          {comments?.map((comment) => (
            <div key={comment.id} className="card">
              <strong>{comment.author.full_name}</strong>
              <p style={{ marginBottom: 0 }}>{comment.body}</p>
            </div>
          ))}
          {comments?.length === 0 && <p className="text-muted">No comments yet.</p>}
        </div>

        <form onSubmit={handleSubmit} className="row" style={{ marginTop: 16 }}>
          <input
            type="text"
            placeholder="Add a comment..."
            value={body}
            onChange={(e) => setBody(e.target.value)}
            style={{ flex: 1 }}
          />
          <button className="btn btn-primary" type="submit" disabled={createCommentMutation.isPending}>
            Post
          </button>
        </form>
      </div>
    </div>
  );
}

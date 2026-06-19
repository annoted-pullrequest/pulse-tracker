import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { createProject, listProjects } from "../api/projects";
import { NavBar } from "../components/NavBar";

export function ProjectsPage() {
  const { organizationId } = useParams<{ organizationId: string }>();
  const orgId = Number(organizationId);
  const queryClient = useQueryClient();

  const { data: projects, isLoading } = useQuery({
    queryKey: ["projects", orgId],
    queryFn: () => listProjects(orgId),
  });

  const [name, setName] = useState("");
  const [key, setKey] = useState("");
  const [error, setError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: () => createProject(orgId, { name, key }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects", orgId] });
      setName("");
      setKey("");
      setError(null);
    },
    onError: () => setError("Could not create project. The key may already be in use."),
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    createMutation.mutate();
  }

  return (
    <div>
      <NavBar />
      <div className="page">
        <Link to="/organizations" className="text-muted">
          ← All organizations
        </Link>
        <h1>Projects</h1>

        {isLoading && <p className="text-muted">Loading...</p>}

        <div className="stack" style={{ marginBottom: 24 }}>
          {projects?.map((project) => (
            <Link
              key={project.id}
              to={`/organizations/${orgId}/projects/${project.id}/tasks`}
              className="card"
            >
              <div className="row" style={{ justifyContent: "space-between" }}>
                <strong>{project.name}</strong>
                <span className="badge">{project.key}</span>
              </div>
              {project.description && <p className="text-muted">{project.description}</p>}
            </Link>
          ))}
          {projects?.length === 0 && <p className="text-muted">No projects yet.</p>}
        </div>

        <div className="card" style={{ maxWidth: 400 }}>
          <h3 style={{ marginTop: 0 }}>New project</h3>
          <form onSubmit={handleCreate} className="stack">
            <input
              type="text"
              placeholder="Project name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
            <input
              type="text"
              placeholder="Key (e.g. ENG)"
              value={key}
              onChange={(e) => setKey(e.target.value.toUpperCase())}
              pattern="^[A-Z0-9]+$"
              maxLength={10}
              required
            />
            {error && <p className="error-text">{error}</p>}
            <button className="btn btn-primary" type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? "Creating..." : "Create project"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

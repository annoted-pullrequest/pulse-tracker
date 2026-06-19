import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { apiClient } from "../api/client";
import { createOrganization } from "../api/organizations";
import type { Organization } from "../types";
import { NavBar } from "../components/NavBar";

async function fetchMyOrganizations(): Promise<Organization[]> {
  const { data } = await apiClient.get<Organization[]>("/organizations");
  return data;
}

export function OrganizationsPage() {
  const queryClient = useQueryClient();
  const { data: organizations, isLoading } = useQuery({
    queryKey: ["organizations"],
    queryFn: fetchMyOrganizations,
  });

  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [error, setError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: () => createOrganization({ name, slug }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
      setName("");
      setSlug("");
      setError(null);
    },
    onError: () => setError("Could not create organization. The slug may already be taken."),
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    createMutation.mutate();
  }

  return (
    <div>
      <NavBar />
      <div className="page">
        <h1>Your organizations</h1>

        {isLoading && <p className="text-muted">Loading...</p>}

        <div className="stack" style={{ marginBottom: 24 }}>
          {organizations?.map((org) => (
            <Link key={org.id} to={`/organizations/${org.id}/projects`} className="card">
              <strong>{org.name}</strong>
              <div className="text-muted">/{org.slug}</div>
            </Link>
          ))}
          {organizations?.length === 0 && (
            <p className="text-muted">
              No organizations yet. Create one below, or ask a teammate to invite you to theirs.
            </p>
          )}
        </div>

        <div className="card" style={{ maxWidth: 400 }}>
          <h3 style={{ marginTop: 0 }}>Create a new organization</h3>
          <form onSubmit={handleCreate} className="stack">
            <input
              type="text"
              placeholder="Organization name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
            <input
              type="text"
              placeholder="slug (e.g. acme-corp)"
              value={slug}
              onChange={(e) => setSlug(e.target.value.toLowerCase())}
              pattern="^[a-z0-9-]+$"
              required
            />
            {error && <p className="error-text">{error}</p>}
            <button className="btn btn-primary" type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? "Creating..." : "Create organization"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

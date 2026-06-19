import { Navigate, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { OrganizationsPage } from "./pages/OrganizationsPage";
import { ProjectsPage } from "./pages/ProjectsPage";
import { TaskBoardPage } from "./pages/TaskBoardPage";
import { TaskDetailPage } from "./pages/TaskDetailPage";

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route element={<ProtectedRoute />}>
        <Route path="/organizations" element={<OrganizationsPage />} />
        <Route path="/organizations/:organizationId/projects" element={<ProjectsPage />} />
        <Route
          path="/organizations/:organizationId/projects/:projectId/tasks"
          element={<TaskBoardPage />}
        />
        <Route
          path="/organizations/:organizationId/projects/:projectId/tasks/:taskId"
          element={<TaskDetailPage />}
        />
      </Route>

      <Route path="/" element={<Navigate to="/organizations" replace />} />
      <Route path="*" element={<Navigate to="/organizations" replace />} />
    </Routes>
  );
}

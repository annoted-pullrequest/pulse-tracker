import { Link } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export function NavBar() {
  const { user, logout } = useAuth();

  return (
    <header
      className="row"
      style={{
        justifyContent: "space-between",
        padding: "14px 24px",
        borderBottom: "1px solid var(--color-border)",
      }}
    >
      <Link to="/organizations" style={{ fontWeight: 700, color: "var(--color-text)" }}>
        Pulse Tracker
      </Link>
      {user && (
        <div className="row">
          <span
            className="text-muted"
            dangerouslySetInnerHTML={{ __html: user.full_name }}
          />
          <button className="btn" onClick={logout}>
            Log out
          </button>
        </div>
      )}
    </header>
  );
}

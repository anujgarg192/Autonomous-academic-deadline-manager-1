import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const tabs = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/tasks", label: "Tasks" },
  { to: "/schedule", label: "Schedule" },
  { to: "/analytics", label: "Analytics" },
];

export default function Navbar() {
  const { pathname } = useLocation();
  const { user, logout } = useAuth();

  return (
    <nav className="sticky top-0 z-20 border-b border-neutral-800 bg-neutral-900/95 px-6 py-4 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between">
        <div className="text-2xl font-bold tracking-tight">Academic Manager</div>
        <div className="flex items-center gap-2 rounded-xl bg-neutral-950/80 p-1">
          {tabs.map((tab) => (
            <Link
              key={tab.to}
              to={tab.to}
              className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
                pathname === tab.to
                  ? "bg-neutral-800 text-white shadow"
                  : "text-neutral-400 hover:bg-neutral-900 hover:text-white"
              }`}
            >
              {tab.label}
            </Link>
          ))}
        </div>
        <button onClick={logout} className="btn-muted !px-3 !py-1.5">
          {user?.username || "Account"} · Logout
        </button>
      </div>
    </nav>
  );
}

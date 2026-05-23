import type { ReactNode } from "react";
import type { HealthData } from "../api/types";
import { API_BASE_URL } from "../api/client";
import { ApiStatusBadge } from "./ApiStatusBadge";

export type PageKey = "command" | "home" | "network";

interface LayoutProps {
  page: PageKey;
  health?: HealthData | null;
  children: ReactNode;
  onNavigate: (page: PageKey) => void;
}

const navItems: Array<{ key: PageKey; label: string }> = [
  { key: "command", label: "Command Center" },
  { key: "home", label: "Home Status" },
  { key: "network", label: "Network Ops" },
];

export function Layout({ page, health, children, onNavigate }: LayoutProps) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-block">
          <div className="brand-mark">KH</div>
          <div>
            <h1>Kevin Home AI OS</h1>
            <p>Home AI Operating System Lab</p>
          </div>
        </div>
        <nav className="nav-list" aria-label="Primary">
          {navItems.map((item) => (
            <button
              key={item.key}
              className={page === item.key ? "nav-item active" : "nav-item"}
              onClick={() => onNavigate(item.key)}
            >
              {item.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <span>Session 2 Frontend MVP</span>
          <span>Backend: {API_BASE_URL.replace("http://", "")}</span>
        </div>
      </aside>
      <main className="main-panel">
        <header className="topbar">
          <div>
            <span className="eyebrow">Mock Home Lab</span>
            <h2>{navItems.find((item) => item.key === page)?.label}</h2>
          </div>
          <ApiStatusBadge status={health?.status} mode={health?.mode || "Mock Home Lab"} />
        </header>
        {children}
      </main>
    </div>
  );
}


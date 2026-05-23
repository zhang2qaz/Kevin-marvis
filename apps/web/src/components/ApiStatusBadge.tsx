interface ApiStatusBadgeProps {
  status?: string;
  mode?: string;
}

export function ApiStatusBadge({ status, mode }: ApiStatusBadgeProps) {
  const healthy = status === "healthy";
  return (
    <div className="status-badge" aria-label="Backend status">
      <span className={healthy ? "status-dot status-dot-ok" : "status-dot status-dot-off"} />
      <span>{healthy ? "healthy" : "offline"}</span>
      <span className="badge-divider" />
      <span>{mode || "mock"}</span>
    </div>
  );
}


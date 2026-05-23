import { useEffect, useState } from "react";
import { ApiClientError, getHealth } from "./api/client";
import type { ApiError, HealthData } from "./api/types";
import { Layout, type PageKey } from "./components/Layout";
import { CommandCenter } from "./pages/CommandCenter";
import { HomeStatus } from "./pages/HomeStatus";
import { NetworkOps } from "./pages/NetworkOps";

function toApiError(error: unknown): ApiError {
  if (error instanceof ApiClientError) {
    return {
      code: error.code,
      message: error.message,
      details: error.details,
      request_id: error.requestId,
    };
  }

  return {
    code: "frontend_error",
    message: error instanceof Error ? error.message : "前端发生未知错误。",
  };
}

export default function App() {
  const [page, setPage] = useState<PageKey>("command");
  const [health, setHealth] = useState<HealthData | null>(null);
  const [healthError, setHealthError] = useState<ApiError | null>(null);
  const [pendingCommand, setPendingCommand] = useState<string | undefined>();

  async function refreshHealth() {
    try {
      setHealth(await getHealth());
      setHealthError(null);
    } catch (error) {
      setHealth(null);
      setHealthError(toApiError(error));
    }
  }

  useEffect(() => {
    void refreshHealth();
  }, []);

  function handleRouterCommand(command: string) {
    setPendingCommand(command);
    setPage("command");
  }

  return (
    <Layout page={page} health={health} onNavigate={setPage}>
      {healthError ? (
        <div className="top-error">
          <strong>{healthError.code}</strong>
          <span>{healthError.message}</span>
          {healthError.request_id ? <small>request_id: {healthError.request_id}</small> : null}
        </div>
      ) : null}

      {page === "command" ? (
        <CommandCenter
          initialCommand={pendingCommand}
          onInitialCommandConsumed={() => setPendingCommand(undefined)}
        />
      ) : null}
      {page === "home" ? <HomeStatus /> : null}
      {page === "network" ? <NetworkOps onTestRouterCommand={handleRouterCommand} /> : null}
    </Layout>
  );
}


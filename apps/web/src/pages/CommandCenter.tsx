import { useEffect, useState } from "react";
import {
  API_BASE_URL,
  ApiClientError,
  confirmCommand,
  generateReport,
  getLogs,
  postCommand,
} from "../api/client";
import type { ApiError, CommandResult, ConfirmationResult, LogItem, ReportResult } from "../api/types";
import { ConfirmationCard } from "../components/ConfirmationCard";
import { ErrorBanner } from "../components/ErrorBanner";
import { ResponseCard } from "../components/ResponseCard";

interface CommandCenterProps {
  initialCommand?: string;
  onInitialCommandConsumed: () => void;
}

const commandShortcuts = [
  "家里现在怎么样",
  "重启路由器",
  "孩子房间温度怎么样",
];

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

export function CommandCenter({
  initialCommand,
  onInitialCommandConsumed,
}: CommandCenterProps) {
  const [command, setCommand] = useState("家里现在怎么样");
  const [commandResult, setCommandResult] = useState<CommandResult | null>(null);
  const [reportResult, setReportResult] = useState<ReportResult | null>(null);
  const [confirmResult, setConfirmResult] = useState<ConfirmationResult | null>(null);
  const [logs, setLogs] = useState<LogItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [logsLoading, setLogsLoading] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  async function refreshLogs() {
    setLogsLoading(true);
    try {
      const data = await getLogs();
      setLogs((data.command_logs || []).slice(0, 5));
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setLogsLoading(false);
    }
  }

  useEffect(() => {
    void refreshLogs();
  }, []);

  useEffect(() => {
    if (initialCommand) {
      setCommand(initialCommand);
      onInitialCommandConsumed();
    }
  }, [initialCommand, onInitialCommandConsumed]);

  async function submitCommand(nextCommand = command) {
    if (!nextCommand.trim()) {
      return;
    }

    setLoading(true);
    setError(null);
    setReportResult(null);
    setConfirmResult(null);
    try {
      const result = await postCommand(nextCommand.trim(), "web", "kevin");
      setCommandResult(result);
      await refreshLogs();
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setLoading(false);
    }
  }

  async function submitDailyReport() {
    setLoading(true);
    setError(null);
    setCommandResult(null);
    setConfirmResult(null);
    try {
      const report = await generateReport("daily");
      setReportResult(report);
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setLoading(false);
    }
  }

  async function submitConfirmation() {
    if (!commandResult?.confirmation_id || !commandResult.confirmation_code_for_dev_only) {
      return;
    }

    setConfirming(true);
    setError(null);
    try {
      const result = await confirmCommand(
        commandResult.confirmation_id,
        commandResult.confirmation_code_for_dev_only,
      );
      setConfirmResult(result);
      await refreshLogs();
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setConfirming(false);
    }
  }

  return (
    <div className="page-grid">
      <section className="panel command-panel">
        <div className="section-heading">
          <div>
            <h2>Command Center</h2>
            <p>API base URL: {API_BASE_URL}</p>
          </div>
          <span className="mode-chip">source: web</span>
        </div>
        <ErrorBanner error={error} />
        <label className="command-input-label" htmlFor="command-input">
          Command
        </label>
        <textarea
          id="command-input"
          value={command}
          placeholder="输入指令，例如：家里现在怎么样 / 重启路由器 / 生成一份家庭日报"
          onChange={(event) => setCommand(event.target.value)}
          rows={4}
        />
        <div className="shortcut-row">
          {commandShortcuts.map((shortcut) => (
            <button
              key={shortcut}
              className="secondary-button"
              onClick={() => {
                setCommand(shortcut);
                void submitCommand(shortcut);
              }}
              disabled={loading}
            >
              {shortcut}
            </button>
          ))}
          <button className="secondary-button" onClick={submitDailyReport} disabled={loading}>
            生成家庭日报
          </button>
        </div>
        <button className="primary-button" onClick={() => void submitCommand()} disabled={loading}>
          {loading ? "发送中..." : "发送指令"}
        </button>
      </section>

      <div className="stack">
        <ResponseCard title="Command Result" result={commandResult} />
        <ConfirmationCard
          command={commandResult || {}}
          result={confirmResult}
          confirming={confirming}
          onConfirm={() => void submitConfirmation()}
        />
        <ResponseCard title="Report Result" result={reportResult} />
      </div>

      <section className="panel wide-panel">
        <div className="section-heading">
          <div>
            <h2>Recent Command Logs</h2>
            <p>{logsLoading ? "刷新中..." : "最近 5 条 command log"}</p>
          </div>
          <button className="secondary-button" onClick={() => void refreshLogs()}>
            刷新日志
          </button>
        </div>
        <div className="log-list">
          {logs.length === 0 ? (
            <p className="empty-state">暂无日志。</p>
          ) : (
            logs.map((log) => (
              <article className="log-item" key={log.id || `${log.timestamp}-${log.command_text}`}>
                <strong>{log.command_text || "暂无数据"}</strong>
                <span>{log.parsed_intent || "unknown"}</span>
                <span>{log.risk_level || "unknown"}</span>
                <span>{log.status || "unknown"}</span>
                <time>{log.timestamp || "暂无时间"}</time>
              </article>
            ))
          )}
        </div>
      </section>
    </div>
  );
}


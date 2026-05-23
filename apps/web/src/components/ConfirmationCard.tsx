import type { CommandResult, ConfirmationResult } from "../api/types";

interface ConfirmationCardProps {
  command: CommandResult;
  result?: ConfirmationResult | null;
  confirming?: boolean;
  onConfirm: () => void;
}

export function ConfirmationCard({
  command,
  result,
  confirming = false,
  onConfirm,
}: ConfirmationCardProps) {
  if (!command.confirmation_required) {
    return null;
  }

  return (
    <section className="confirmation-card">
      <div className="card-title-row">
        <div>
          <h3>高风险确认</h3>
          <p>{command.message || "此动作需要二次确认。"}</p>
        </div>
        <span className="risk-pill">{command.risk_level}</span>
      </div>
      <div className="confirmation-grid">
        <div>
          <span>confirmation_id</span>
          <strong>{command.confirmation_id || "暂无数据"}</strong>
        </div>
        <div>
          <span>dev code</span>
          <strong>{command.confirmation_code_for_dev_only || "暂无数据"}</strong>
        </div>
      </div>
      <p className="warning-text">MVP 本地开发显示确认码，生产环境不能这样做。</p>
      <button className="primary-button danger-button" onClick={onConfirm} disabled={confirming}>
        {confirming ? "确认中..." : "确认 dry-run"}
      </button>
      {result ? (
        <div className="confirm-result">
          <strong>{result.confirmed ? "confirmed" : "not confirmed"}</strong>
          <span>{result.status}</span>
          <p>{result.message}</p>
        </div>
      ) : null}
    </section>
  );
}


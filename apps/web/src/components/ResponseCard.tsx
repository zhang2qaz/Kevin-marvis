import type { CommandResult, ReportResult } from "../api/types";

interface ResponseCardProps {
  title: string;
  result?: CommandResult | ReportResult | null;
  requestId?: string;
}

function isReport(result: CommandResult | ReportResult): result is ReportResult {
  return "content" in result;
}

export function ResponseCard({ title, result, requestId }: ResponseCardProps) {
  if (!result) {
    return (
      <section className="response-card muted-card">
        <h3>{title}</h3>
        <p>暂无结果。</p>
      </section>
    );
  }

  if (isReport(result)) {
    return (
      <section className="response-card">
        <div className="card-title-row">
          <h3>{result.title}</h3>
          <span className="state-pill">{result.source}</span>
        </div>
        <pre>{result.content}</pre>
      </section>
    );
  }

  return (
    <section className="response-card">
      <div className="card-title-row">
        <h3>{title}</h3>
        <span className="state-pill">{result.risk_level || "unknown"}</span>
      </div>
      <div className="response-meta">
        <span>intent: {result.intent || "暂无数据"}</span>
        <span>status: {result.status || "暂无数据"}</span>
        {requestId ? <span>request_id: {requestId}</span> : null}
      </div>
      <p className="response-text">{result.response_text || result.message || result.summary || "暂无数据"}</p>
    </section>
  );
}


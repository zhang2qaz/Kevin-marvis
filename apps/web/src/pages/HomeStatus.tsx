import { useEffect, useMemo, useState } from "react";
import {
  ApiClientError,
  getDevices,
  getEnvironmentCurrent,
  getHomeAssistantStatus,
  getHomeStatus,
} from "../api/client";
import type {
  ApiError,
  Device,
  EnvironmentCurrentData,
  EnvironmentRoom,
  HomeAssistantStatusData,
  HomeStatusData,
} from "../api/types";
import { DeviceCard } from "../components/DeviceCard";
import { ErrorBanner } from "../components/ErrorBanner";
import { MetricCard } from "../components/MetricCard";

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

function findChildRoom(environment?: EnvironmentCurrentData | null): EnvironmentRoom | undefined {
  return environment?.rooms?.find((room) => room.room === "儿童房");
}

export function HomeStatus() {
  const [status, setStatus] = useState<HomeStatusData | null>(null);
  const [haStatus, setHaStatus] = useState<HomeAssistantStatusData | null>(null);
  const [haError, setHaError] = useState<ApiError | null>(null);
  const [devices, setDevices] = useState<Device[]>([]);
  const [environment, setEnvironment] = useState<EnvironmentCurrentData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      const [homeStatus, devicesData, environmentData] = await Promise.all([
        getHomeStatus(),
        getDevices(),
        getEnvironmentCurrent(),
      ]);
      setStatus(homeStatus);
      setDevices(devicesData.items || []);
      setEnvironment(environmentData);
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setLoading(false);
    }

    try {
      setHaStatus(await getHomeAssistantStatus());
      setHaError(null);
    } catch (err) {
      setHaError(toApiError(err));
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  const childRoom = useMemo(() => findChildRoom(environment), [environment]);
  const anomalies = status?.anomalies || [];
  const recommendations = status?.recommendations || environment?.recommendations || [];

  return (
    <div className="stack">
      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>家庭整体摘要</h2>
            <p>{status?.household_summary?.headline || "暂无数据"}</p>
          </div>
          <button className="secondary-button" onClick={() => void refresh()} disabled={loading}>
            {loading ? "刷新中..." : "刷新"}
          </button>
        </div>
        <ErrorBanner error={error} />
        <div className="summary-strip">
          <span>status: {status?.household_summary?.status || "暂无数据"}</span>
          <span>updated_at: {status?.household_summary?.updated_at || "暂无数据"}</span>
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>Home Assistant</h2>
            <p>
              {haStatus?.mode === "real_readonly"
                ? "Home Assistant 只读接入已启用"
                : "当前仍在 Mock Home Lab 模式"}
            </p>
          </div>
          <span className="state-pill">{haStatus?.mode || "mock"}</span>
        </div>
        <ErrorBanner error={haError} />
        <div className="ha-status-grid">
          <span>configured: {String(haStatus?.configured ?? false)}</span>
          <span>reachable: {String(haStatus?.reachable ?? false)}</span>
          <span>entity_count: {haStatus?.entity_count ?? 0}</span>
          <span>base_url: {haStatus?.base_url || "暂无数据"}</span>
        </div>
        {haStatus?.last_error ? <p className="warning-text">{haStatus.last_error}</p> : null}
      </section>

      <section className="metrics-grid">
        <MetricCard label="设备总数" value={status?.devices?.total ?? devices.length} />
        <MetricCard label="在线设备" value={status?.devices?.online ?? "暂无数据"} />
        <MetricCard label="离线设备" value={status?.devices?.offline ?? "暂无数据"} />
        <MetricCard label="儿童房温度" value={childRoom?.temperature ? `${childRoom.temperature}°C` : "暂无数据"} />
        <MetricCard label="儿童房湿度" value={childRoom?.humidity ? `${childRoom.humidity}%` : "暂无数据"} />
        <MetricCard label="舒适度评分" value={childRoom?.comfort_score ?? "暂无数据"} />
      </section>

      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>环境区域</h2>
            <p>当前仅使用 mock 儿童房温湿度数据。</p>
          </div>
          <span className="state-pill">{childRoom?.status || "暂无数据"}</span>
        </div>
        <div className="room-card">
          <strong>{childRoom?.room || "儿童房"}</strong>
          <span>{childRoom?.temperature ?? "暂无数据"}°C</span>
          <span>{childRoom?.humidity ?? "暂无数据"}%</span>
          <span>comfort {childRoom?.comfort_score ?? "暂无数据"}</span>
        </div>
      </section>

      <section className="section-block">
        <div className="section-heading">
          <div>
            <h2>设备列表</h2>
            <p>来自 Session 1 mock devices。</p>
          </div>
        </div>
        <div className="device-grid">
          {devices.map((device) => (
            <DeviceCard key={device.id} device={device} />
          ))}
        </div>
      </section>

      <section className="two-column">
        <div className="panel">
          <h2>Anomalies</h2>
          {anomalies.length === 0 ? (
            <p className="empty-state">当前没有明显异常。</p>
          ) : (
            <ul>{anomalies.map((item, index) => <li key={index}>{String(item.title || item)}</li>)}</ul>
          )}
        </div>
        <div className="panel">
          <h2>Recommendations</h2>
          <ul className="recommendation-list">
            {recommendations.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}

import { useEffect, useState } from "react";
import { ApiClientError, getNetworkDevices, getNetworkStatus } from "../api/client";
import type { ApiError, NetworkDevice, NetworkStatusData } from "../api/types";
import { DeviceCard } from "../components/DeviceCard";
import { ErrorBanner } from "../components/ErrorBanner";
import { MetricCard } from "../components/MetricCard";

interface NetworkOpsProps {
  onTestRouterCommand: (command: string) => void;
}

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

export function NetworkOps({ onTestRouterCommand }: NetworkOpsProps) {
  const [status, setStatus] = useState<NetworkStatusData | null>(null);
  const [devices, setDevices] = useState<NetworkDevice[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      const [networkStatus, networkDevices] = await Promise.all([
        getNetworkStatus(),
        getNetworkDevices(),
      ]);
      setStatus(networkStatus);
      setDevices(networkDevices.items || []);
    } catch (err) {
      setError(toApiError(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  return (
    <div className="stack">
      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>网络状态摘要</h2>
            <p>{status?.router_name || "AX1600 router stub"}</p>
          </div>
          <div className="button-row">
            <button className="secondary-button" onClick={() => void refresh()} disabled={loading}>
              {loading ? "刷新中..." : "刷新网络状态"}
            </button>
            <button className="secondary-button" onClick={() => onTestRouterCommand("重启路由器")}>
              测试“重启路由器”
            </button>
          </div>
        </div>
        <ErrorBanner error={error} />
        {status?.readonly ? (
          <div className="readonly-alert">当前 AX1600 处于只读监控模式，不执行真实路由器控制。</div>
        ) : null}
      </section>

      <section className="metrics-grid">
        <MetricCard label="gateway_ip" value={status?.gateway_ip || "暂无数据"} />
        <MetricCard label="status" value={status?.status || "暂无数据"} />
        <MetricCard label="readonly" value={status?.readonly ? "true" : "false"} />
        <MetricCard label="lan_cidr" value={status?.lan_cidr || "暂无数据"} />
        <MetricCard label="latency" value={status?.latency_ms ? `${status.latency_ms}ms` : "暂无数据"} />
        <MetricCard label="DNS" value={status?.dns_status || "暂无数据"} />
        <MetricCard label="unknown devices" value={status?.unknown_device_count ?? 0} />
      </section>

      <section className="section-block">
        <div className="section-heading">
          <div>
            <h2>LAN Devices</h2>
            <p>Mock network inventory from Session 1.</p>
          </div>
        </div>
        <div className="device-grid">
          {devices.map((device) => (
            <DeviceCard key={device.id} device={device} />
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>Recommendations</h2>
        <ul className="recommendation-list">
          {(status?.recommendations || ["暂无建议。"]).map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}

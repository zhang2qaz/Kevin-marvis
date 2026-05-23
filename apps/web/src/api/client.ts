import type {
  ApiError,
  ApiResponse,
  CommandResult,
  ConfirmationResult,
  DevicesData,
  EnvironmentCurrentData,
  HealthData,
  HomeAssistantEntitiesData,
  HomeAssistantMappedDevicesData,
  HomeAssistantStatusData,
  HomeStatusData,
  LogsData,
  NetworkDevicesData,
  NetworkStatusData,
  ReportResult,
  SettingsSummary,
} from "./types";

type ViteImportMeta = ImportMeta & {
  env?: {
    VITE_API_BASE_URL?: string;
  };
};

export const API_BASE_URL =
  ((import.meta as ViteImportMeta).env?.VITE_API_BASE_URL || "http://127.0.0.1:8765").replace(
    /\/$/,
    "",
  );

export class ApiClientError extends Error {
  code: string;
  requestId?: string;
  details?: Record<string, unknown>;

  constructor(error: ApiError) {
    super(error.message);
    this.name = "ApiClientError";
    this.code = error.code;
    this.requestId = error.request_id;
    this.details = error.details;
  }
}

async function request<T>(method: "GET" | "POST", path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiClientError({
      code: "network_error",
      message: "无法连接 Kevin Home AI OS 后端，请确认 127.0.0.1:8765 已启动。",
    });
  }

  let payload: ApiResponse<T>;
  try {
    payload = (await response.json()) as ApiResponse<T>;
  } catch {
    throw new ApiClientError({
      code: "invalid_response",
      message: `后端返回了无法解析的响应，HTTP ${response.status}。`,
    });
  }

  if (!payload.ok) {
    throw new ApiClientError({
      code: payload.error?.code || "api_error",
      message: payload.error?.message || "后端返回错误。",
      details: payload.error?.details,
      request_id: payload.meta?.request_id,
    });
  }

  return payload.data as T;
}

export function apiGet<T>(path: string): Promise<T> {
  return request<T>("GET", path);
}

export function apiPost<T>(path: string, body: unknown): Promise<T> {
  return request<T>("POST", path, body);
}

export const getHealth = () => apiGet<HealthData>("/api/health");
export const getHomeStatus = () => apiGet<HomeStatusData>("/api/home/status");
export const getDevices = () => apiGet<DevicesData>("/api/devices");
export const getNetworkStatus = () => apiGet<NetworkStatusData>("/api/network/status");
export const getNetworkDevices = () => apiGet<NetworkDevicesData>("/api/network/devices");
export const getEnvironmentCurrent = () =>
  apiGet<EnvironmentCurrentData>("/api/environment/current");
export const postCommand = (command: string, source = "web", userId = "kevin") =>
  apiPost<CommandResult>("/api/command", { command, source, user_id: userId });
export const confirmCommand = (confirmationId: string, code: string) =>
  apiPost<ConfirmationResult>("/api/confirm", {
    confirmation_id: confirmationId,
    code,
  });
export const generateReport = (type: string) =>
  apiPost<ReportResult>("/api/reports/generate", { type });
export const getLogs = () => apiGet<LogsData>("/api/logs");
export const getSettings = () => apiGet<SettingsSummary>("/api/settings");
export const getHomeAssistantStatus = () =>
  apiGet<HomeAssistantStatusData>("/api/home-assistant/status");
export const getHomeAssistantEntities = () =>
  apiGet<HomeAssistantEntitiesData>("/api/home-assistant/entities");
export const getHomeAssistantMappedDevices = () =>
  apiGet<HomeAssistantMappedDevicesData>("/api/home-assistant/mapped-devices");

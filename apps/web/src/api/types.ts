export interface ApiMeta {
  request_id: string;
  timestamp: string;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
  request_id?: string;
}

export interface ApiResponse<T> {
  ok: boolean;
  data: T | null;
  error: ApiError | null;
  meta: ApiMeta;
}

export interface HealthData {
  app_name: string;
  version: string;
  status: "healthy" | string;
  mode: "mock" | "real_configured" | string;
}

export interface Device {
  id: string;
  name: string;
  room: string;
  domain: string;
  state: string;
  source?: string;
  source_brand?: string;
  entity_id?: string;
  last_changed?: string;
  mapped_capabilities?: string[];
  mapping_confidence?: number;
  attributes: Record<string, unknown>;
}

export interface DevicesData {
  items: Device[];
  total: number;
}

export interface HouseholdSummary {
  status: string;
  headline: string;
  updated_at: string;
}

export interface EnvironmentRoom {
  room: string;
  temperature?: number;
  humidity?: number;
  comfort_score?: number;
  status?: string;
  source_device_id?: string;
}

export interface HomeStatusData {
  household_summary?: HouseholdSummary;
  devices?: {
    total?: number;
    online?: number;
    offline?: number;
    items?: Device[];
  };
  network?: {
    router_name?: string;
    gateway_ip?: string;
    status?: string;
    readonly?: boolean;
    unknown_devices?: number;
  };
  environment?: {
    rooms?: EnvironmentRoom[];
    overall_comfort_score?: number;
  };
  anomalies?: Array<Record<string, unknown>>;
  recommendations?: string[];
}

export interface NetworkStatusData {
  router_name?: string;
  gateway_ip?: string;
  status?: string;
  readonly?: boolean;
  lan_cidr?: string;
  device_count?: number;
  unknown_device_count?: number;
  latency_ms?: number;
  dns_status?: string;
  recommendations?: string[];
}

export interface NetworkDevice {
  id: string;
  name: string;
  ip?: string;
  device_id?: string;
  type?: string;
  role?: string;
  domain?: string;
  status?: string;
  state?: string;
  trusted?: boolean;
}

export interface NetworkDevicesData {
  items: NetworkDevice[];
  total: number;
}

export interface EnvironmentCurrentData {
  rooms?: EnvironmentRoom[];
  overall_comfort_score?: number;
  recommendations?: string[];
}

export interface CommandRequest {
  command: string;
  source: string;
  user_id: string;
}

export interface CommandResult {
  intent?: string;
  risk_level?: string;
  confirmation_required?: boolean;
  confirmation_id?: string;
  confirmation_code_for_dev_only?: string;
  message?: string;
  status?: string;
  response_text?: string;
  summary?: string;
  executed?: boolean;
}

export interface ConfirmationResult {
  confirmation_id?: string;
  confirmed?: boolean;
  status?: string;
  message?: string;
}

export interface ReportResult {
  type: string;
  title: string;
  content: string;
  generated_at: string;
  source: "template" | string;
}

export interface LogItem {
  id?: number;
  timestamp?: string;
  source?: string;
  user_id?: string;
  command_text?: string;
  parsed_intent?: string;
  risk_level?: string;
  status?: string;
  result_summary?: string;
}

export interface LogsData {
  command_logs: LogItem[];
  audit_logs?: Array<Record<string, unknown>>;
  total?: number;
}

export interface SettingsSummary {
  app_name: string;
  app_env: string;
  app_version: string;
  home_assistant_mock: boolean;
  router_type: string;
  router_readonly: boolean;
  lan_cidr: string;
  llm_provider: string;
  llm_summary_enabled: boolean;
  high_risk_actions_enabled: boolean;
  confirmation_required: boolean;
  home_assistant_configured?: boolean;
  home_assistant_url_present?: boolean;
  home_assistant_token_present?: boolean;
}

export interface HomeAssistantStatusData {
  configured: boolean;
  mock_enabled: boolean;
  reachable: boolean;
  mode: "mock" | "real_readonly" | "fallback_mock" | string;
  base_url?: string;
  entity_count: number;
  last_error?: string | null;
}

export interface HomeAssistantEntity {
  entity_id: string;
  domain?: string;
  state: string;
  friendly_name?: string;
  attributes?: Record<string, unknown>;
  last_changed?: string;
  last_updated?: string;
  source?: "home_assistant" | string;
}

export interface HomeAssistantEntitiesData {
  mode: "mock" | "real_readonly" | "fallback_mock" | string;
  entity_count: number;
  items: HomeAssistantEntity[];
  message?: string;
  warning?: string;
}

export interface HomeAssistantMappedDevicesData {
  mode: "mock" | "real_readonly" | "fallback_mock" | string;
  device_count: number;
  items: Device[];
  warning?: string;
}

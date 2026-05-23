import type { Device, NetworkDevice } from "../api/types";

type DisplayDevice = Device | NetworkDevice;

interface DeviceCardProps {
  device: DisplayDevice;
}

function attributeEntries(device: DisplayDevice): Array<[string, unknown]> {
  if ("attributes" in device) {
    return Object.entries(device.attributes || {});
  }

  return Object.entries({
    ip: device.ip,
    type: device.type,
    status: device.status,
    trusted: device.trusted,
  }).filter(([, value]) => value !== undefined);
}

export function DeviceCard({ device }: DeviceCardProps) {
  const state = "state" in device ? device.state : device.status || "unknown";
  const room = "room" in device ? device.room : device.type || "LAN";
  const domain = "domain" in device ? device.domain : device.role || device.type || "network";

  return (
    <section className="device-card">
      <div className="card-title-row">
        <div>
          <h3>{device.name || device.id}</h3>
          <p>{room}</p>
        </div>
        <span className={`state-pill state-${state}`}>{state}</span>
      </div>
      <div className="device-meta">
        <span>{domain}</span>
        <span>{device.id}</span>
      </div>
      {"source" in device && device.source ? (
        <div className="device-source-grid">
          <span>source: {device.source}</span>
          {device.entity_id ? <span>entity: {device.entity_id}</span> : null}
          {device.source_brand ? <span>brand: {device.source_brand}</span> : null}
          {typeof device.mapping_confidence === "number" ? (
            <span>confidence: {device.mapping_confidence}</span>
          ) : null}
        </div>
      ) : null}
      {"mapped_capabilities" in device && device.mapped_capabilities?.length ? (
        <div className="capability-row">
          {device.mapped_capabilities.map((capability) => (
            <span key={capability}>{capability}</span>
          ))}
        </div>
      ) : null}
      <dl>
        {attributeEntries(device).map(([key, value]) => (
          <div key={key}>
            <dt>{key}</dt>
            <dd>{String(value)}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

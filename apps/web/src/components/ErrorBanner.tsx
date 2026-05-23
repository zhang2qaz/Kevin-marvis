import type { ApiError } from "../api/types";

interface ErrorBannerProps {
  error?: ApiError | null;
}

export function ErrorBanner({ error }: ErrorBannerProps) {
  if (!error) {
    return null;
  }

  return (
    <div className="error-banner" role="alert">
      <strong>{error.code}</strong>
      <span>{error.message}</span>
      {error.request_id ? <small>request_id: {error.request_id}</small> : null}
    </div>
  );
}


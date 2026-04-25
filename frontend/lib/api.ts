import type { Dashboard, Report, TokenResponse, UploadRecord } from "@/types/api";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

function token() {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("pharmaflow_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const authToken = token();
  if (authToken) {
    headers.set("Authorization", `Bearer ${authToken}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
    cache: "no-store"
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body.detail || "Request failed");
  }
  return response.json() as Promise<T>;
}

export const api = {
  register(payload: { email: string; password: string; pharmacy_name: string }) {
    return request<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  login(payload: { email: string; password: string }) {
    return request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  upload(file: File, columnMapping: Record<string, string>) {
    const form = new FormData();
    form.append("file", file);
    form.append("column_mapping", JSON.stringify(columnMapping));
    return request<{ upload: UploadRecord; message: string; retry_safe: boolean }>("/upload", {
      method: "POST",
      body: form
    });
  },
  dashboard() {
    return request<Dashboard>("/dashboard");
  },
  history() {
    return request<UploadRecord[]>("/history");
  },
  reports() {
    return request<Report[]>("/reports");
  },
  async downloadReport(reportId: string) {
    const headers = new Headers();
    const authToken = token();
    if (authToken) {
      headers.set("Authorization", `Bearer ${authToken}`);
    }
    const response = await fetch(`${API_BASE_URL}/reports/${reportId}/download`, {
      headers,
      cache: "no-store"
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new ApiError(response.status, body.detail || "Download failed");
    }
    return response.blob();
  }
};

export type User = {
  id: string;
  email: string;
  pharmacy_name: string;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
  user: User;
};

export type UploadRecord = {
  id: string;
  original_filename: string;
  status: "pending" | "processing" | "completed" | "failed" | string;
  checksum: string;
  row_count: number;
  detected_schema: Record<string, string | null> | null;
  column_mapping: Record<string, string> | null;
  error_message: string | null;
  created_at: string;
  processed_at: string | null;
};

export type Dashboard = {
  low_stock_count: number;
  expiring_count: number;
  top_medicines: Array<{ medicine_name: string; total_quantity_sold: number }>;
  forecast_chart: Array<{
    medicine_name: string;
    horizon_days: number;
    predicted_quantity: number;
  }>;
  latest_upload_id: string | null;
  generated_at: string | null;
};

export type Report = {
  id: string;
  upload_id: string;
  title: string;
  storage_path: string;
  payload: Record<string, unknown>;
  generated_at: string;
};

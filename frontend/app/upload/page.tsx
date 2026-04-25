"use client";

import { FormEvent, useState } from "react";
import { CheckCircle2, UploadCloud } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { StatusBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { UploadRecord } from "@/types/api";

const columns = [
  "date",
  "medicine_name",
  "quantity_sold",
  "current_stock",
  "expiry_date",
  "supplier_name",
  "purchase_price",
  "selling_price"
];

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [mapping, setMapping] = useState<Record<string, string>>({});
  const [upload, setUpload] = useState<UploadRecord | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function updateMapping(key: string, value: string) {
    setMapping((current) => ({ ...current, [key]: value }));
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    setLoading(true);
    setError("");
    setMessage("");
    try {
      const response = await api.upload(file, mapping);
      setUpload(response.upload);
      setMessage(response.message);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-normal">Upload</h1>
        <p className="text-sm text-muted-foreground">CSV or XLSX inventory and sales file</p>
      </div>
      <form className="grid gap-4 lg:grid-cols-[1fr_1.2fr]" onSubmit={submit}>
        <Card>
          <CardHeader><CardTitle>File</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="file">Source file</Label>
              <Input
                id="file"
                type="file"
                accept=".csv,.xlsx"
                onChange={(event) => setFile(event.target.files?.[0] || null)}
                required
              />
            </div>
            {error && <p className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
            {message && (
              <div className="flex items-start gap-2 rounded-md border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
                <CheckCircle2 className="mt-0.5 h-4 w-4" />
                <span>{message}</span>
              </div>
            )}
            {upload && (
              <div className="space-y-2 rounded-md border bg-white p-3 text-sm">
                <div className="flex items-center justify-between gap-3">
                  <span className="truncate font-medium">{upload.original_filename}</span>
                  <StatusBadge status={upload.status} />
                </div>
                <p className="text-muted-foreground">{upload.row_count} rows detected</p>
              </div>
            )}
            <Button type="submit" disabled={!file || loading}>
              <UploadCloud className="h-4 w-4" />
              {loading ? "Uploading..." : "Upload"}
            </Button>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Column mapping</CardTitle></CardHeader>
          <CardContent>
            <div className="grid gap-3 sm:grid-cols-2">
              {columns.map((column) => (
                <div key={column} className="space-y-2">
                  <Label htmlFor={column}>{column}</Label>
                  <Input
                    id={column}
                    value={mapping[column] || ""}
                    onChange={(event) => updateMapping(column, event.target.value)}
                    placeholder={column}
                  />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </form>
    </AppShell>
  );
}

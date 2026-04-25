"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { UploadRecord } from "@/types/api";

export default function HistoryPage() {
  const [items, setItems] = useState<UploadRecord[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.history().then(setItems).catch((err) => setError(err.message));
  }, []);

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-normal">History</h1>
        <p className="text-sm text-muted-foreground">Upload processing timeline</p>
      </div>
      {error && <p className="mb-4 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      <Card>
        <CardHeader><CardTitle>Uploads</CardTitle></CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead>
                <tr className="border-b text-muted-foreground">
                  <th className="py-3 font-medium">File</th>
                  <th className="py-3 font-medium">Status</th>
                  <th className="py-3 font-medium">Rows</th>
                  <th className="py-3 font-medium">Created</th>
                  <th className="py-3 font-medium">Processed</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id} className="border-b last:border-0">
                    <td className="max-w-xs truncate py-3 font-medium">{item.original_filename}</td>
                    <td className="py-3"><StatusBadge status={item.status} /></td>
                    <td className="py-3">{item.row_count}</td>
                    <td className="py-3">{new Date(item.created_at).toLocaleString()}</td>
                    <td className="py-3">{item.processed_at ? new Date(item.processed_at).toLocaleString() : "-"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </AppShell>
  );
}

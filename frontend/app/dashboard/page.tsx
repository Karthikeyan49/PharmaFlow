"use client";

import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Activity, AlertTriangle, PackageCheck, UploadCloud } from "lucide-react";
import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Dashboard } from "@/types/api";

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.dashboard().then(setDashboard).catch((err) => setError(err.message));
  }, []);

  const chartData = dashboard?.forecast_chart.map((item) => ({
    name: `${item.medicine_name} ${item.horizon_days}d`,
    demand: item.predicted_quantity
  }));

  return (
    <AppShell>
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-normal">Dashboard</h1>
          <p className="text-sm text-muted-foreground">Latest inventory intelligence</p>
        </div>
        <Button asChild>
          <Link href="/upload">
            <UploadCloud className="h-4 w-4" />
            Upload file
          </Link>
        </Button>
      </div>
      {error && <p className="mb-4 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><AlertTriangle className="h-4 w-4 text-amber-600" /> Low stock</CardTitle>
          </CardHeader>
          <CardContent><p className="text-3xl font-semibold">{dashboard?.low_stock_count ?? 0}</p></CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><PackageCheck className="h-4 w-4 text-red-600" /> Expiring</CardTitle>
          </CardHeader>
          <CardContent><p className="text-3xl font-semibold">{dashboard?.expiring_count ?? 0}</p></CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Activity className="h-4 w-4 text-primary" /> Latest upload</CardTitle>
          </CardHeader>
          <CardContent><p className="truncate text-sm font-medium">{dashboard?.latest_upload_id || "No completed upload"}</p></CardContent>
        </Card>
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-[1.6fr_1fr]">
        <Card>
          <CardHeader><CardTitle>Demand forecast</CardTitle></CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-20} textAnchor="end" height={80} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="demand" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Top medicines</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-3">
              {(dashboard?.top_medicines || []).map((item) => (
                <div key={item.medicine_name} className="flex items-center justify-between gap-3 border-b pb-2 last:border-0">
                  <span className="truncate text-sm font-medium">{item.medicine_name}</span>
                  <span className="text-sm text-muted-foreground">{item.total_quantity_sold}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}

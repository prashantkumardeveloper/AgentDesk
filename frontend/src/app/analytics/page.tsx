"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Loader2,
  MessageSquare,
  RefreshCw,
  TrendingUp,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AppShell } from "@/components/AppShell";
import { ProtectedGate } from "@/components/ProtectedGate";
import { apiClient } from "@/lib/api";
import type { AnalyticsResponse } from "@/types/api";

export default function AnalyticsDashboardPage() {
  return (
    <ProtectedGate requireAdmin>
      <AnalyticsDashboardInner />
    </ProtectedGate>
  );
}

function AnalyticsDashboardInner() {
  const [data, setData] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAnalytics = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.getAnalytics();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load analytics");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  return (
    <AppShell
      title="Analytics Dashboard"
      subtitle="Resolution rates, agent performance telemetry, and support ticket metrics"
      actions={
        <button
          onClick={loadAnalytics}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-sm transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>Refresh</span>
        </button>
      }
    >
      {error && (
        <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-200">
          {error}
        </div>
      )}

      {loading && !data ? (
        <div className="flex items-center justify-center py-20 text-sm text-slate-500">
          <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Loading analytics...
        </div>
      ) : data ? (
        <div className="space-y-6">
          {/* KPI Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
                <span>Total Conversations</span>
                <MessageSquare className="h-4 w-4 text-indigo-500" />
              </div>
              <div className="mt-2 text-3xl font-bold text-slate-900 dark:text-white">
                {data.summary.total_conversations}
              </div>
              <p className="mt-1 text-xs text-slate-500">Live workspace sessions</p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
                <span>Resolved Queries</span>
                <CheckCircle2 className="h-4 w-4 text-emerald-500" />
              </div>
              <div className="mt-2 text-3xl font-bold text-emerald-600 dark:text-emerald-400">
                {data.summary.resolved_queries}
              </div>
              <p className="mt-1 text-xs text-slate-500">Handled autonomously by AI</p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
                <span>Escalated Queries</span>
                <AlertTriangle className="h-4 w-4 text-amber-500" />
              </div>
              <div className="mt-2 text-3xl font-bold text-amber-600 dark:text-amber-400">
                {data.summary.escalated_queries}
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {data.summary.open_tickets} open ticket(s) in queue
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
                <span>AI Resolution Rate</span>
                <TrendingUp className="h-4 w-4 text-violet-500" />
              </div>
              <div className="mt-2 text-3xl font-bold text-slate-900 dark:text-white">
                {data.summary.resolution_rate}%
              </div>
              <p className="mt-1 text-xs text-slate-500">Auto-resolved without handoff</p>
            </div>
          </div>

          {/* Charts Grid */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
                <TrendingUp className="h-4 w-4 text-indigo-500" />
                Resolution Rate Trend (7 Days)
              </h2>
              <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
                {data.note}
              </p>
              <div className="mt-4 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.resolution_trend}>
                    <defs>
                      <linearGradient id="rateFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#6366f1" stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                    <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} unit="%" />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="rate"
                      name="Resolution Rate %"
                      stroke="#6366f1"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#rateFill)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
                <BarChart3 className="h-4 w-4 text-emerald-500" />
                Agent Usage Analytics
              </h2>
              <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
                Total queries &amp; routing executions handled per specialized agent
              </p>
              <div className="mt-4 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.agent_usage}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                    <XAxis dataKey="agent_type" tick={{ fontSize: 12 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="queries" name="Handled" fill="#4f46e5" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Agent Performance & Recent Tickets */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-6">
              <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
                Agent Performance Breakdown
              </h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-800">
                      <th className="pb-2 font-semibold">Agent</th>
                      <th className="pb-2 font-semibold">Handled</th>
                      <th className="pb-2 font-semibold">Avg Conf.</th>
                      <th className="pb-2 font-semibold">Latency</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {data.agent_performance.map((row) => (
                      <tr key={row.agent_type}>
                        <td className="py-2.5 font-semibold text-slate-800 dark:text-slate-200">
                          {row.agent}
                        </td>
                        <td className="py-2.5">{row.handled}</td>
                        <td className="py-2.5 text-emerald-600 dark:text-emerald-400">
                          {row.avg_confidence}%
                        </td>
                        <td className="py-2.5 font-mono text-slate-500">
                          {row.avg_latency_ms}ms
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-6">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
                  Recent Support Tickets
                </h2>
                <Link href="/tickets" className="text-xs font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
                  Manage All &rarr;
                </Link>
              </div>
              <div className="mt-4 space-y-2.5">
                {data.recent_tickets.map((t) => (
                  <div
                    key={t.ticket_id}
                    className="flex items-center justify-between gap-3 rounded-xl border border-slate-200/80 p-3 text-xs dark:border-slate-800"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="shrink-0 whitespace-nowrap font-mono font-bold text-indigo-600 dark:text-indigo-400">
                          {t.ticket_id}
                        </span>
                        <span className="truncate font-semibold text-slate-800 dark:text-slate-200">
                          {t.subject}
                        </span>
                      </div>
                      <p className="mt-0.5 truncate text-[11px] text-slate-500">
                        {t.customer_name} &bull; {t.assigned_queue}
                      </p>
                    </div>
                    <span className="shrink-0 rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                      {t.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </AppShell>
  );
}

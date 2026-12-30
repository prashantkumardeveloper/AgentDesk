"use client";

import React, { useEffect, useState } from "react";
import { Activity, CheckCircle2, Cpu, Loader2, RefreshCw, Wrench } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ProtectedGate } from "@/components/ProtectedGate";
import { AGENT_COLORS } from "@/config/site";
import { apiClient } from "@/lib/api";
import type { AgentActivityStep, AgentInfoResponse } from "@/types/api";

export default function AgentsDashboardPage() {
  return (
    <ProtectedGate requireAdmin>
      <AgentsDashboardInner />
    </ProtectedGate>
  );
}

function AgentsDashboardInner() {
  const [agents, setAgents] = useState<AgentInfoResponse[]>([]);
  const [activity, setActivity] = useState<AgentActivityStep[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [roster, logs] = await Promise.all([
        apiClient.getAgentsStatus(),
        apiClient.getAgentsActivity(30),
      ]);
      setAgents(roster);
      setActivity(logs);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load agent telemetry");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <AppShell
      title="Agent Dashboard"
      subtitle="Live specialized agent roster, bound tools, and orchestration execution log"
      actions={
        <button
          onClick={loadData}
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

      {loading && agents.length === 0 ? (
        <div className="flex items-center justify-center py-20 text-sm text-slate-500">
          <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Loading agent roster...
        </div>
      ) : (
        <div className="space-y-6">
          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            {agents.map((ag) => {
              const style = AGENT_COLORS[ag.agent_type] || AGENT_COLORS.router;
              return (
                <div
                  key={ag.agent_type}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
                >
                  <div>
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex items-center gap-2.5">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-100 text-indigo-600 dark:bg-slate-800 dark:text-indigo-400">
                          <Cpu className="h-5 w-5" />
                        </div>
                        <div>
                          <h2 className="text-sm font-bold text-slate-900 dark:text-white">
                            {ag.name}
                          </h2>
                          <p className="text-xs text-slate-500 dark:text-slate-400">{ag.role}</p>
                        </div>
                      </div>
                      <span
                        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${style.badge}`}
                      >
                        <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
                        {ag.status}
                      </span>
                    </div>

                    <p className="mt-3 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                      {ag.description}
                    </p>

                    <div className="mt-4">
                      <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                        <Wrench className="h-3 w-3" />
                        <span>Assigned Tools</span>
                      </div>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {ag.tools.map((tool) => (
                          <span
                            key={tool}
                            className="rounded-lg bg-slate-100 px-2 py-1 font-mono text-[11px] text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                          >
                            {tool}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div className="mt-5 grid grid-cols-2 gap-3 border-t border-slate-100 pt-4 dark:border-slate-800">
                    <div>
                      <div className="text-[11px] text-slate-400">Executions</div>
                      <div className="text-base font-bold text-slate-900 dark:text-white">
                        {ag.handled_count}
                      </div>
                    </div>
                    <div>
                      <div className="text-[11px] text-slate-400">Avg Confidence</div>
                      <div className="text-base font-bold text-emerald-600 dark:text-emerald-400">
                        {ag.avg_confidence}%
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
              <Activity className="h-4 w-4 text-indigo-500" />
              Recent Multi-Agent Activity Stream
            </h2>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-800 dark:text-slate-400">
                    <th className="pb-2.5 pr-4 font-semibold">Agent</th>
                    <th className="pb-2.5 pr-4 font-semibold">Conversation</th>
                    <th className="pb-2.5 pr-4 font-semibold">Action</th>
                    <th className="pb-2.5 pr-4 font-semibold">Summary</th>
                    <th className="pb-2.5 pr-4 font-semibold">Latency</th>
                    <th className="pb-2.5 font-semibold">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {activity.map((item) => {
                    const style = AGENT_COLORS[item.agent_type] || AGENT_COLORS.router;
                    return (
                      <tr key={item.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                        <td className="py-3 pr-4">
                          <span className={`inline-flex rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${style.badge}`}>
                            {item.agent_name}
                          </span>
                        </td>
                        <td className="py-3 pr-4 font-mono text-[11px] text-slate-500">
                          {item.conversation_id}
                        </td>
                        <td className="py-3 pr-4 font-mono text-[11px] text-slate-700 dark:text-slate-300">
                          {item.action}
                        </td>
                        <td className="py-3 pr-4 text-slate-600 dark:text-slate-300">
                          {item.summary}
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-500">{item.duration_ms}ms</td>
                        <td className="py-3">
                          <span className="inline-flex items-center gap-1 text-emerald-600 dark:text-emerald-400">
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            {item.status}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}

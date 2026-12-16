"use client";

import React, { useEffect, useState } from "react";
import {
  Bot,
  Database,
  ExternalLink,
  Github,
  Mail,
  Moon,
  Phone,
  Server,
  Sun,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useTheme } from "@/components/ThemeProvider";
import { SITE_CONFIG } from "@/config/site";
import { API_BASE_URL, apiClient } from "@/lib/api";
import type { HealthResponse } from "@/types/api";

export default function SettingsAboutPage() {
  const { theme, setTheme } = useTheme();
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient
      .getHealth()
      .then(setHealth)
      .catch((err) => setError(err instanceof Error ? err.message : "Backend unreachable"));
  }, []);

  return (
    <AppShell
      title="Settings & About"
      subtitle="Runtime environment diagnostics, theme preferences, and developer information"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Runtime Health */}
        <div className="space-y-6 lg:col-span-7">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-base font-semibold text-slate-900 dark:text-white">
              <Server className="h-4 w-4 text-indigo-500" />
              Backend &amp; AI Runtime Status
            </h2>

            {error ? (
              <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
                Could not reach backend at <code className="font-mono">{API_BASE_URL}</code>: {error}
              </div>
            ) : health ? (
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                <div className="rounded-xl bg-slate-50 p-3.5 dark:bg-slate-800/70">
                  <div className="text-[11px] text-slate-400">LLM Provider Mode</div>
                  <div className="mt-1 text-sm font-bold text-slate-900 dark:text-white">
                    {health.llm_mode === "gemini" ? "Google Gemini (Live)" : "Transparent Demo Mode"}
                  </div>
                  <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                    {health.llm_model}
                  </div>
                </div>

                <div className="rounded-xl bg-slate-50 p-3.5 dark:bg-slate-800/70">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Database className="h-3 w-3" />
                    Database Layer
                  </div>
                  <div className="mt-1 text-sm font-bold text-slate-900 dark:text-white">
                    {health.db_mode === "mongodb" ? "MongoDB Connected" : "Local Demo Store"}
                  </div>
                  <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                    {health.knowledge_articles} KB articles indexed
                  </div>
                </div>
              </div>
            ) : (
              <p className="mt-4 text-xs text-slate-500">Checking backend status...</p>
            )}

            <div className="mt-4 flex flex-wrap gap-3 pt-2">
              <a
                href={`${API_BASE_URL}/docs`}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              >
                <ExternalLink className="h-3.5 w-3.5" />
                Open FastAPI Swagger Docs
              </a>
            </div>
          </div>

          {/* Appearance */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-base font-semibold text-slate-900 dark:text-white">Appearance</h2>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Choose between clean daylight and low-glare dark mode.
            </p>
            <div className="mt-4 flex gap-3">
              <button
                onClick={() => setTheme("light")}
                className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-xs font-semibold transition ${
                  theme === "light"
                    ? "border-indigo-500 bg-indigo-50 text-indigo-700"
                    : "border-slate-200 text-slate-600 dark:border-slate-700 dark:text-slate-300"
                }`}
              >
                <Sun className="h-4 w-4" /> Light Mode
              </button>
              <button
                onClick={() => setTheme("dark")}
                className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-xs font-semibold transition ${
                  theme === "dark"
                    ? "border-indigo-500 bg-indigo-950/60 text-indigo-300"
                    : "border-slate-200 text-slate-600 dark:border-slate-700 dark:text-slate-300"
                }`}
              >
                <Moon className="h-4 w-4" /> Dark Mode
              </button>
            </div>
          </div>
        </div>

        {/* About & Developer Info */}
        <div className="lg:col-span-5">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-600 text-white">
                <Bot className="h-6 w-6" />
              </div>
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white">
                  {SITE_CONFIG.name} v{SITE_CONFIG.version}
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400">{SITE_CONFIG.tagline}</p>
              </div>
            </div>

            <p className="mt-4 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
              {SITE_CONFIG.description}
            </p>

            <div className="mt-5 border-t border-slate-100 pt-5 dark:border-slate-800">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Designed &amp; Developed By
              </div>
              <div className="mt-2 text-base font-bold text-slate-900 dark:text-white">
                {SITE_CONFIG.developer.name}
              </div>
              <div className="text-xs font-medium text-indigo-600 dark:text-indigo-400">
                {SITE_CONFIG.developer.role}
              </div>
              <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">
                {SITE_CONFIG.developer.bio}
              </p>

              <div className="mt-4 space-y-2.5 text-xs">
                <a
                  href={SITE_CONFIG.developer.emailHref}
                  className="flex items-center gap-2.5 rounded-xl bg-slate-50 p-3 font-medium text-slate-700 transition hover:bg-indigo-50 hover:text-indigo-700 dark:bg-slate-800 dark:text-slate-200"
                >
                  <Mail className="h-4 w-4 text-indigo-500" />
                  <span>{SITE_CONFIG.developer.email}</span>
                </a>
                <a
                  href={SITE_CONFIG.developer.phoneHref}
                  className="flex items-center gap-2.5 rounded-xl bg-slate-50 p-3 font-medium text-slate-700 transition hover:bg-indigo-50 hover:text-indigo-700 dark:bg-slate-800 dark:text-slate-200"
                >
                  <Phone className="h-4 w-4 text-indigo-500" />
                  <span>{SITE_CONFIG.developer.phone}</span>
                </a>
                <a
                  href={SITE_CONFIG.githubUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-2.5 rounded-xl bg-slate-50 p-3 font-medium text-slate-700 transition hover:bg-indigo-50 hover:text-indigo-700 dark:bg-slate-800 dark:text-slate-200"
                >
                  <Github className="h-4 w-4 text-indigo-500" />
                  <span>{SITE_CONFIG.githubUrl}</span>
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

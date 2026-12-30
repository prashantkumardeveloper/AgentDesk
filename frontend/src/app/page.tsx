"use client";

import React from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  BarChart3,
  BookOpen,
  Bot,
  CheckCircle2,
  Cpu,
  CreditCard,
  Database,
  Github,
  Layers,
  Mail,
  MessageSquare,
  Moon,
  Phone,
  ShieldCheck,
  Sparkles,
  Sun,
  Ticket,
  UserCheck,
  Wrench,
  Zap,
} from "lucide-react";
import { SiteFooter } from "@/components/SiteFooter";
import { useAuth } from "@/components/AuthProvider";
import { useTheme } from "@/components/ThemeProvider";
import { SITE_CONFIG } from "@/config/site";

const SPECIALIZED_AGENTS = [
  {
    name: "Router Agent",
    tag: "Intent & Orchestration",
    icon: Cpu,
    color: "text-indigo-600 bg-indigo-50 dark:text-indigo-400 dark:bg-indigo-950/60",
    description:
      "Analyzes incoming queries and conversation context, scores intent confidence, detects escalation triggers, and routes to the right specialist.",
  },
  {
    name: "Billing Agent",
    tag: "Payments & Invoices",
    icon: CreditCard,
    color: "text-emerald-600 bg-emerald-50 dark:text-emerald-400 dark:bg-emerald-950/60",
    description:
      "Inspects mock customer payment records, open invoices, and subscription statuses while enforcing strict financial safety policies.",
  },
  {
    name: "Technical Support Agent",
    tag: "Diagnostics & Runbooks",
    icon: Wrench,
    color: "text-sky-600 bg-sky-50 dark:text-sky-400 dark:bg-sky-950/60",
    description:
      "Runs workspace account diagnostics, correlates HTTP 429 / 504 / SSO signals, and retrieves step-by-step technical runbooks.",
  },
  {
    name: "FAQ Agent",
    tag: "RAG Knowledge Retrieval",
    icon: BookOpen,
    color: "text-violet-600 bg-violet-50 dark:text-violet-400 dark:bg-violet-950/60",
    description:
      "Performs hybrid TF-IDF and vector cosine search across the Knowledge Base to deliver grounded answers with citations.",
  },
  {
    name: "Human Escalation System",
    tag: "Tickets & Handoff",
    icon: UserCheck,
    color: "text-amber-600 bg-amber-50 dark:text-amber-400 dark:bg-amber-950/60",
    description:
      "Detects sensitive disputes, outages, or explicit human requests, auto-generates prioritized support tickets, and preserves full context.",
  },
];

const KEY_FEATURES = [
  {
    icon: Layers,
    title: "LangGraph Multi-Agent Orchestration",
    description:
      "Typed state-graph pipeline coordinating Router, Billing, Technical, FAQ, and Escalation nodes with full execution traces.",
  },
  {
    icon: Sparkles,
    title: "Gemini Provider + Transparent Demo Mode",
    description:
      "Modular LLM abstraction supporting Google Gemini API out of the box, with deterministic Demo Mode when no API key is present.",
  },
  {
    icon: Database,
    title: "Hybrid RAG & MongoDB Architecture",
    description:
      "Combines TF-IDF + embedding cosine similarity for knowledge retrieval and async Motor/MongoDB persistence with local fallback.",
  },
  {
    icon: Ticket,
    title: "Automated Ticket Escalation",
    description:
      "Creates unique TKT-XXXX support tickets with priority, routing queue, and full conversation transcript attached.",
  },
  {
    icon: BarChart3,
    title: "Real-Time Agent Telemetry & Analytics",
    description:
      "Live Agent Activity Panel in chat plus Admin Analytics with resolution rate trends, latency, and agent usage charts.",
  },
  {
    icon: ShieldCheck,
    title: "Production-Ready Guardrails",
    description:
      "Never fabricates live refunds or payments; enforces Pydantic input validation, structured logging, and zero exposed secrets.",
  },
];

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      {/* Top SaaS Navigation */}
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/85 backdrop-blur-md dark:border-slate-800/80 dark:bg-slate-950/85">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white shadow-sm">
              <Bot className="h-5 w-5" />
            </div>
            <div>
              <span className="text-base font-bold tracking-tight text-slate-900 dark:text-white">
                {SITE_CONFIG.name}
              </span>
              <span className="ml-2 hidden rounded-full border border-indigo-200 bg-indigo-50 px-2 py-0.5 text-[10px] font-semibold text-indigo-700 dark:border-indigo-800 dark:bg-indigo-950/70 dark:text-indigo-300 sm:inline-block">
                Multi-Agent AI
              </span>
            </div>
          </Link>

          <nav className="hidden items-center gap-6 text-sm font-medium text-slate-600 dark:text-slate-300 md:flex">
            <a href="#architecture" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Architecture
            </a>
            <a href="#features" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Features
            </a>
            <Link href="/chat" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Support Chat
            </Link>
            <Link href="/analytics" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Analytics
            </Link>
            <Link href="/tickets" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Tickets
            </Link>
            <a href="#contact" className="transition hover:text-indigo-600 dark:hover:text-indigo-400">
              Contact &amp; Support
            </a>
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              onClick={toggleTheme}
              className="rounded-lg border border-slate-200 bg-white p-2 text-slate-600 shadow-sm transition hover:bg-slate-100 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
              aria-label="Toggle theme"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            {user ? (
              <Link
                href="/chat"
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                <span>Open Workspace</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  href="/login"
                  className="hidden rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 sm:inline-flex"
                >
                  Sign In
                </Link>
                <Link
                  href="/signup"
                  className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
                >
                  <span>Get Started</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-200/80 bg-gradient-to-b from-white via-slate-50 to-slate-50 py-16 dark:border-slate-800/80 dark:from-slate-900 dark:via-slate-950 dark:to-slate-950 sm:py-24">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="grid items-center gap-12 lg:grid-cols-12">
            <div className="space-y-6 lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-indigo-200 bg-indigo-50/80 px-3.5 py-1 text-xs font-semibold text-indigo-700 dark:border-indigo-800/80 dark:bg-indigo-950/60 dark:text-indigo-300">
                <Zap className="h-3.5 w-3.5" />
                <span>Intelligent Multi-Agent Customer Support Orchestration</span>
              </div>

              <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-5xl lg:text-6xl">
                Route, resolve, and escalate support with{" "}
                <span className="bg-gradient-to-r from-indigo-600 to-violet-600 bg-clip-text text-transparent dark:from-indigo-400 dark:to-violet-400">
                  specialized AI agents.
                </span>
              </h1>

              <p className="max-w-2xl text-base leading-relaxed text-slate-600 dark:text-slate-300 sm:text-lg">
                {SITE_CONFIG.description} Built with Next.js, FastAPI, LangGraph, Google Gemini API
                abstraction, RAG knowledge retrieval, and MongoDB persistence.
              </p>

              <div className="flex flex-wrap items-center gap-3.5 pt-2">
                <Link
                  href="/chat"
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-md shadow-indigo-500/20 transition hover:bg-indigo-700"
                >
                  <MessageSquare className="h-4 w-4" />
                  <span>Open Support Chat</span>
                </Link>
                <Link
                  href="/analytics"
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-800 shadow-sm transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
                >
                  <BarChart3 className="h-4 w-4" />
                  <span>Admin Analytics</span>
                </Link>
                <Link
                  href="/agents"
                  className="inline-flex items-center gap-2 rounded-xl border border-transparent px-4 py-3 text-sm font-semibold text-indigo-600 transition hover:bg-indigo-50 dark:text-indigo-400 dark:hover:bg-indigo-950/40"
                >
                  <Cpu className="h-4 w-4" />
                  <span>Explore Agents</span>
                </Link>
              </div>
            </div>

            {/* Live Routing Preview Card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xl shadow-slate-200/60 dark:border-slate-800 dark:bg-slate-900 dark:shadow-none">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3.5 dark:border-slate-800">
                  <div className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
                    <span className="text-xs font-semibold text-slate-700 dark:text-slate-200">
                      Live Multi-Agent Pipeline
                    </span>
                  </div>
                  <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-[11px] text-slate-600 dark:bg-slate-800 dark:text-slate-400">
                    LangGraph StateGraph
                  </span>
                </div>

                <div className="mt-4 space-y-3">
                  <div className="rounded-xl bg-slate-100 p-3 text-xs text-slate-700 dark:bg-slate-800/80 dark:text-slate-200">
                    <span className="font-semibold text-slate-900 dark:text-white">Customer:</span>{" "}
                    &ldquo;Why did my Pro Plan renewal fail and can I see my unpaid invoice?&rdquo;
                  </div>

                  <div className="flex items-center gap-2.5 rounded-xl border border-indigo-200 bg-indigo-50/60 p-3 text-xs dark:border-indigo-900/60 dark:bg-indigo-950/40">
                    <Cpu className="h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400" />
                    <div className="min-w-0 flex-1">
                      <div className="font-semibold text-indigo-900 dark:text-indigo-200">
                        Router Agent &rarr; Billing Agent (0.94 confidence)
                      </div>
                      <div className="text-[11px] text-indigo-700 dark:text-indigo-300">
                        Intent: billing_and_payments &bull; Tools: check_payment_status, get_invoices
                      </div>
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-200 bg-emerald-50/60 p-3 text-xs dark:border-emerald-900/60 dark:bg-emerald-950/30">
                    <div className="flex items-center gap-1.5 font-semibold text-emerald-800 dark:text-emerald-300">
                      <CheckCircle2 className="h-4 w-4" />
                      <span>Billing Agent Response</span>
                    </div>
                    <p className="mt-1 text-slate-700 dark:text-slate-300">
                      Mock payment <code className="font-mono">PAY-9001</code> ($99.00) failed due to gateway timeout; open invoice{" "}
                      <code className="font-mono">INV-2026-1201</code> is within its 7-day grace period.
                    </p>
                  </div>

                  <div className="flex items-center justify-between rounded-xl border border-amber-200 bg-amber-50/70 px-3 py-2 text-[11px] font-medium text-amber-800 dark:border-amber-900/60 dark:bg-amber-950/30 dark:text-amber-300">
                    <span className="inline-flex items-center gap-1.5">
                      <AlertTriangle className="h-3.5 w-3.5" />
                      Auto-Escalation ready if refund or human review needed
                    </span>
                    <Link href="/chat" className="font-semibold underline">
                      Try it &rarr;
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Multi-Agent Architecture Section */}
      <section id="architecture" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-3xl">
            Multi-Agent Architecture
          </h2>
          <p className="mt-3 text-sm text-slate-600 dark:text-slate-400 sm:text-base">
            Every query enters the Router Agent, which delegates to domain specialists equipped with
            dedicated tools and escalates seamlessly to Human Support when required.
          </p>
        </div>

        {/* Visual Flow Diagram */}
        <div className="mt-10 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex flex-col items-center justify-between gap-4 md:flex-row">
            <div className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-center dark:border-slate-700 dark:bg-slate-800">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Input</div>
              <div className="mt-0.5 text-sm font-bold">Customer Query</div>
            </div>
            <ArrowRight className="h-5 w-5 rotate-90 text-slate-400 md:rotate-0" />
            <div className="rounded-xl border-2 border-indigo-500 bg-indigo-50 px-5 py-3 text-center dark:bg-indigo-950/60">
              <div className="text-xs font-semibold uppercase tracking-wider text-indigo-600 dark:text-indigo-400">
                Central Orchestrator
              </div>
              <div className="mt-0.5 text-sm font-bold text-indigo-950 dark:text-white">Router Agent</div>
            </div>
            <ArrowRight className="h-5 w-5 rotate-90 text-slate-400 md:rotate-0" />
            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3">
              <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-3.5 py-2.5 text-center dark:border-emerald-800 dark:bg-emerald-950/40">
                <div className="text-xs font-bold text-emerald-800 dark:text-emerald-300">Billing Agent</div>
                <div className="text-[11px] text-emerald-700 dark:text-emerald-400">Payments &amp; Invoices</div>
              </div>
              <div className="rounded-xl border border-sky-200 bg-sky-50 px-3.5 py-2.5 text-center dark:border-sky-800 dark:bg-sky-950/40">
                <div className="text-xs font-bold text-sky-800 dark:text-sky-300">Technical Agent</div>
                <div className="text-[11px] text-sky-700 dark:text-sky-400">Diagnostics &amp; KB</div>
              </div>
              <div className="rounded-xl border border-violet-200 bg-violet-50 px-3.5 py-2.5 text-center dark:border-violet-800 dark:bg-violet-950/40">
                <div className="text-xs font-bold text-violet-800 dark:text-violet-300">FAQ Agent</div>
                <div className="text-[11px] text-violet-700 dark:text-violet-400">RAG Vector Search</div>
              </div>
            </div>
            <ArrowRight className="h-5 w-5 rotate-90 text-slate-400 md:rotate-0" />
            <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-center dark:border-amber-800 dark:bg-amber-950/40">
              <div className="text-xs font-semibold uppercase tracking-wider text-amber-700 dark:text-amber-400">
                Fallback / Sensitive
              </div>
              <div className="mt-0.5 text-sm font-bold text-amber-900 dark:text-amber-200">
                Human Escalation
              </div>
            </div>
          </div>
        </div>

        {/* 5 Agent Cards */}
        <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
          {SPECIALIZED_AGENTS.map((agent) => {
            const Icon = agent.icon;
            return (
              <div
                key={agent.name}
                className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
              >
                <div>
                  <div className={`inline-flex h-10 w-10 items-center justify-center rounded-xl ${agent.color}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="mt-4 text-sm font-bold text-slate-900 dark:text-white">{agent.name}</h3>
                  <p className="mt-0.5 text-[11px] font-medium text-indigo-600 dark:text-indigo-400">
                    {agent.tag}
                  </p>
                  <p className="mt-2.5 text-xs leading-relaxed text-slate-600 dark:text-slate-400">
                    {agent.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Key Features & Benefits */}
      <section
        id="features"
        className="border-y border-slate-200/80 bg-white py-16 dark:border-slate-800/80 dark:bg-slate-900/40"
      >
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-3xl">
              Built for Real Support Workflows
            </h2>
            <p className="mt-3 text-sm text-slate-600 dark:text-slate-400 sm:text-base">
              Full-stack workspace combining conversational AI, observability, ticket management, and analytics.
            </p>
          </div>

          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {KEY_FEATURES.map((feat) => {
              const Icon = feat.icon;
              return (
                <div
                  key={feat.title}
                  className="rounded-2xl border border-slate-200 bg-slate-50/70 p-6 dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600/10 text-indigo-600 dark:bg-indigo-500/20 dark:text-indigo-400">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="mt-4 text-base font-semibold text-slate-900 dark:text-white">
                    {feat.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-400">
                    {feat.description}
                  </p>
                </div>
              );
            })}
          </div>

          <div className="mt-10 flex flex-wrap justify-center gap-3">
            <Link
              href="/chat"
              className="rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-slate-800 dark:bg-white dark:text-slate-900 dark:hover:bg-slate-200"
            >
              Customer Chat
            </Link>
            <Link
              href="/agents"
              className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            >
              Agent Dashboard
            </Link>
            <Link
              href="/tickets"
              className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            >
              Support Tickets
            </Link>
            <Link
              href="/knowledge-base"
              className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            >
              Knowledge Base
            </Link>
          </div>
        </div>
      </section>

      {/* About the Developer & Contact & Support Section */}
      <section id="contact" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="grid gap-8 lg:grid-cols-12">
          <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-7">
            <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
              About the Developer
            </span>
            <h2 className="mt-4 text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              {SITE_CONFIG.developer.name}
            </h2>
            <p className="mt-1 text-sm font-medium text-indigo-600 dark:text-indigo-400">
              {SITE_CONFIG.developer.role}
            </p>
            <p className="mt-4 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
              {SITE_CONFIG.developer.bio}
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <a
                href={SITE_CONFIG.githubUrl}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-800 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100 dark:hover:bg-slate-700"
              >
                <Github className="h-4 w-4" />
                <span>View GitHub Repository</span>
              </a>
              <Link
                href="/settings"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700"
              >
                <span>System Status &amp; Settings</span>
              </Link>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-gradient-to-br from-indigo-600 to-violet-700 p-8 text-white shadow-md dark:border-indigo-800 lg:col-span-5">
            <h3 className="text-xl font-bold">Contact &amp; Support</h3>
            <p className="mt-2 text-sm text-indigo-100">
              Have questions about {SITE_CONFIG.name}, multi-agent orchestration, or collaboration opportunities? Reach out directly.
            </p>

            <div className="mt-6 space-y-4">
              <div className="rounded-xl bg-white/10 p-4 backdrop-blur-sm">
                <div className="text-xs font-medium uppercase tracking-wider text-indigo-200">Developer</div>
                <div className="mt-1 text-base font-semibold">{SITE_CONFIG.developer.name}</div>
              </div>

              <a
                href={SITE_CONFIG.developer.emailHref}
                className="flex items-center gap-3 rounded-xl bg-white/10 p-4 transition hover:bg-white/20"
              >
                <Mail className="h-5 w-5 shrink-0 text-indigo-200" />
                <div className="min-w-0">
                  <div className="text-xs font-medium text-indigo-200">Email Address</div>
                  <div className="truncate text-sm font-semibold">{SITE_CONFIG.developer.email}</div>
                </div>
              </a>

              <a
                href={SITE_CONFIG.developer.phoneHref}
                className="flex items-center gap-3 rounded-xl bg-white/10 p-4 transition hover:bg-white/20"
              >
                <Phone className="h-5 w-5 shrink-0 text-indigo-200" />
                <div>
                  <div className="text-xs font-medium text-indigo-200">Mobile</div>
                  <div className="text-sm font-semibold">{SITE_CONFIG.developer.phone}</div>
                </div>
              </a>
            </div>
          </div>
        </div>
      </section>

      <SiteFooter />
    </div>
  );
}

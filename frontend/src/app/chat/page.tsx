"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  BookOpen,
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Cpu,
  Loader2,
  Plus,
  Send,
  Sparkles,
  Ticket,
  Trash2,
  User,
  Wrench,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { FormattedText } from "@/components/FormattedText";
import { ProtectedGate } from "@/components/ProtectedGate";
import { AGENT_COLORS } from "@/config/site";
import { apiClient } from "@/lib/api";
import type {
  AgentActivityStep,
  AgentInfoResponse,
  ConversationModel,
  CustomerModel,
  MessageModel,
  SupportTicketModel,
} from "@/types/api";

const QUICK_PROMPTS = [
  {
    label: "Failed Payment & Invoice",
    customerId: "CUST-101",
    text: "Why did my Pro Plan renewal fail and what is my unpaid invoice?",
  },
  {
    label: "Duplicate Charge Refund",
    customerId: "CUST-103",
    text: "I was charged twice! Please issue a refund for my duplicate charge.",
  },
  {
    label: "HTTP 429 API Error",
    customerId: "CUST-102",
    text: "Our ingestion pipeline is hitting HTTP 429 rate limit errors.",
  },
  {
    label: "Pricing & Plans FAQ",
    customerId: "CUST-103",
    text: "What are your pricing plans and how much does Pro cost?",
  },
  {
    label: "Escalate to Human",
    customerId: "CUST-104",
    text: "Please let me speak to a human agent about a webhook outage!",
  },
];

export default function ChatPage() {
  return (
    <AppShell
      title="Customer Support Chat"
      subtitle="Multi-agent AI chat with live routing, tool execution, and human escalation"
    >
      <ProtectedGate>
        <ChatWorkspace />
      </ProtectedGate>
    </AppShell>
  );
}

function ChatWorkspace() {
  const { user } = useAuth();
  const [customers, setCustomers] = useState<CustomerModel[]>([]);
  const [selectedCustomerId, setSelectedCustomerId] = useState<string>(
    user?.customer_id || "CUST-101"
  );
  const [conversations, setConversations] = useState<ConversationModel[]>([]);
  const [activeConv, setActiveConv] = useState<ConversationModel | null>(null);
  const [messages, setMessages] = useState<MessageModel[]>([]);
  const [activityTrace, setActivityTrace] = useState<AgentActivityStep[]>([]);
  const [agentRoster, setAgentRoster] = useState<AgentInfoResponse[]>([]);
  const [activeTicket, setActiveTicket] = useState<SupportTicketModel | null>(null);

  const [input, setInput] = useState("");
  const [loadingInit, setLoadingInit] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [expandedTools, setExpandedTools] = useState<Record<string, boolean>>({});
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const loadConversationDetail = useCallback(async (convId: string) => {
    try {
      const detail = await apiClient.getConversationDetail(convId);
      setActiveConv(detail.conversation);
      setSelectedCustomerId(detail.conversation.customer_id);
      setMessages(detail.messages);
      setActivityTrace(detail.activity_trace);
      if (detail.conversation.ticket_id) {
        const tickets = await apiClient.getTickets();
        const found = tickets.find((t) => t.ticket_id === detail.conversation.ticket_id) || null;
        setActiveTicket(found);
      } else {
        setActiveTicket(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load conversation");
    }
  }, []);

  const loadInitialData = useCallback(async () => {
    setLoadingInit(true);
    setError(null);
    try {
      const [custList, convList, agents] = await Promise.all([
        apiClient.getCustomers(),
        apiClient.getConversations(),
        apiClient.getAgentsStatus(),
      ]);
      setCustomers(custList);
      setConversations(convList);
      setAgentRoster(agents);
      if (convList.length > 0) {
        await loadConversationDetail(convList[0].id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to connect to AgentDesk backend");
    } finally {
      setLoadingInit(false);
    }
  }, [loadConversationDetail]);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const handleNewConversation = () => {
    setActiveConv(null);
    setMessages([]);
    setActivityTrace([]);
    setActiveTicket(null);
    setError(null);
  };

  const handleDeleteConversation = async (convId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await apiClient.deleteConversation(convId);
      const remaining = conversations.filter((c) => c.id !== convId);
      setConversations(remaining);
      if (activeConv?.id === convId) {
        if (remaining.length > 0) {
          await loadConversationDetail(remaining[0].id);
        } else {
          handleNewConversation();
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete conversation");
    }
  };

  const submitMessage = async (textToSend: string, overrideCustomerId?: string) => {
    const trimmed = textToSend.trim();
    if (!trimmed || sending) return;

    const custId =
      user?.role === "admin"
        ? overrideCustomerId || selectedCustomerId
        : user?.customer_id || selectedCustomerId;
    if (overrideCustomerId && user?.role === "admin") {
      setSelectedCustomerId(overrideCustomerId);
    }

    setError(null);
    setSending(true);
    setInput("");

    // Optimistic user bubble
    const tempUserMsg: MessageModel = {
      id: `temp-${Date.now()}`,
      conversation_id: activeConv?.id || "pending",
      role: "user",
      content: trimmed,
      tool_calls: [],
      sources: [],
      escalation_triggered: false,
      llm_mode: "pending",
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const res = await apiClient.sendChat({
        message: trimmed,
        conversation_id: activeConv?.id,
        customer_id: custId,
      });

      setActiveConv(res.conversation);
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUserMsg.id),
        res.user_message,
        res.assistant_message,
      ]);
      setActivityTrace((prev) => [...prev, ...res.activity_trace]);
      if (res.ticket) {
        setActiveTicket(res.ticket);
      }

      const [updatedConvs, updatedRoster] = await Promise.all([
        apiClient.getConversations(),
        apiClient.getAgentsStatus(),
      ]);
      setConversations(updatedConvs);
      setAgentRoster(updatedRoster);
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMsg.id));
      setInput(trimmed);
      setError(err instanceof Error ? err.message : "Failed to send message");
    } finally {
      setSending(false);
    }
  };

  const activeCustomer = customers.find((c) => c.customer_id === selectedCustomerId);
  const latestTraceAgentTypes = new Set(activityTrace.slice(-3).map((s) => s.agent_type));

  return (
    <>
      <div className="mb-4 flex justify-end">
        <button
          onClick={handleNewConversation}
          className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          <Plus className="h-4 w-4" />
          <span>New Conversation</span>
        </button>
      </div>
      {error && (
        <div className="mb-4 flex items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-200">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-semibold underline">
            Dismiss
          </button>
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-12">
        {/* Left: Customer Persona + Conversation History */}
        <section className="flex min-w-0 flex-col gap-4 lg:col-span-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              {user?.role === "admin" ? "Customer Persona" : "Your Account"}
            </label>
            {user?.role === "admin" ? (
              <select
                value={selectedCustomerId}
                disabled={Boolean(activeConv)}
                onChange={(e) => setSelectedCustomerId(e.target.value)}
                className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
              >
                {customers.map((c) => (
                  <option key={c.customer_id} value={c.customer_id}>
                    {c.name} ({c.plan})
                  </option>
                ))}
              </select>
            ) : (
              <div className="mt-2 text-xs font-semibold text-slate-800 dark:text-slate-100">
                {user?.name} ({user?.email})
              </div>
            )}
            {activeCustomer && (
              <div className="mt-3 space-y-1 rounded-xl bg-slate-50 p-2.5 text-[11px] text-slate-600 dark:bg-slate-800/70 dark:text-slate-300">
                <div className="flex justify-between">
                  <span className="text-slate-400">ID:</span>
                  <span className="font-mono font-semibold">{activeCustomer.customer_id}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Status:</span>
                  <span className="font-semibold">{activeCustomer.subscription_status}</span>
                </div>
                {activeCustomer.recent_error && (
                  <div className="mt-1 truncate text-amber-600 dark:text-amber-400" title={activeCustomer.recent_error}>
                    Signal: {activeCustomer.recent_error}
                  </div>
                )}
              </div>
            )}
          </div>

          <div className="flex-1 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                Conversations ({conversations.length})
              </h2>
            </div>

            <div className="mt-3 max-h-[420px] space-y-2 overflow-y-auto pr-1">
              {loadingInit ? (
                <div className="flex items-center justify-center py-8 text-xs text-slate-400">
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Loading...
                </div>
              ) : conversations.length === 0 ? (
                <p className="py-6 text-center text-xs text-slate-400">
                  No conversations yet. Start a new chat!
                </p>
              ) : (
                conversations.map((conv) => {
                  const isSelected = activeConv?.id === conv.id;
                  return (
                    <div
                      key={conv.id}
                      onClick={() => loadConversationDetail(conv.id)}
                      className={`group cursor-pointer rounded-xl border p-3 transition ${
                        isSelected
                          ? "border-indigo-500 bg-indigo-50/70 dark:border-indigo-500/70 dark:bg-indigo-950/40"
                          : "border-slate-200/80 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <p className="line-clamp-1 text-xs font-semibold text-slate-900 dark:text-slate-100">
                          {conv.title}
                        </p>
                        <button
                          onClick={(e) => handleDeleteConversation(conv.id, e)}
                          className="opacity-0 transition group-hover:opacity-100 text-slate-400 hover:text-rose-500"
                          aria-label="Delete conversation"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <div className="mt-1.5 flex items-center justify-between text-[11px]">
                        <span className="truncate text-slate-500 dark:text-slate-400">
                          {conv.customer_name}
                        </span>
                        <span
                          className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                            conv.escalated
                              ? "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
                              : "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
                          }`}
                        >
                          {conv.escalated ? "escalated" : conv.status}
                        </span>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </section>

        {/* Center: Chat Stream */}
        <section className="flex h-[680px] min-w-0 flex-col rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-6">
          {/* Chat Header */}
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 px-5 py-3.5 dark:border-slate-800">
            <div>
              <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
                {activeConv ? activeConv.title : "New Support Session"}
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {activeConv
                  ? `${activeConv.customer_name} (${activeConv.customer_id})`
                  : `Acting as ${activeCustomer?.name || selectedCustomerId}`}
              </p>
            </div>
            {activeConv?.escalated && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800 dark:border-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                <AlertTriangle className="h-3.5 w-3.5" />
                Escalated {activeConv.ticket_id ? `• ${activeConv.ticket_id}` : ""}
              </span>
            )}
          </div>

          {/* Escalation Banner */}
          {(activeConv?.escalated || activeTicket) && (
            <div className="mx-4 mt-3 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-300 bg-amber-50/90 px-4 py-2.5 text-xs text-amber-900 dark:border-amber-800 dark:bg-amber-950/50 dark:text-amber-200">
              <div className="flex items-center gap-2">
                <Ticket className="h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" />
                <span>
                  <strong>Human Escalation Active:</strong> Ticket{" "}
                  <span className="font-mono font-bold">
                    {activeTicket?.ticket_id || activeConv?.ticket_id}
                  </span>{" "}
                  assigned to <strong>{activeTicket?.assigned_queue || "Tier-2 Support"}</strong>.
                </span>
              </div>
              <Link href="/tickets" className="font-semibold underline">
                View Ticket &rarr;
              </Link>
            </div>
          )}

          {/* Messages */}
          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {messages.length === 0 && !sending && (
              <div className="flex h-full flex-col items-center justify-center text-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                  <Bot className="h-6 w-6" />
                </div>
                <h3 className="mt-4 text-base font-semibold text-slate-900 dark:text-white">
                  Ask AgentDesk Anything
                </h3>
                <p className="mt-1 max-w-md text-xs text-slate-500 dark:text-slate-400">
                  Your query will be analyzed by the Router Agent and delegated to Billing, Technical Support, FAQ, or Human Escalation.
                </p>
                <div className="mt-5 flex max-w-lg flex-wrap justify-center gap-2">
                  {QUICK_PROMPTS.map((qp) => (
                    <button
                      key={qp.label}
                      onClick={() => submitMessage(qp.text, qp.customerId)}
                      className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:border-indigo-300 hover:bg-indigo-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:border-indigo-700"
                    >
                      {qp.label}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((msg) => {
              const isUser = msg.role === "user";
              const agentStyle =
                AGENT_COLORS[msg.agent_type || "router"] || AGENT_COLORS.router;
              const toolsOpen = Boolean(expandedTools[msg.id]);

              return (
                <div
                  key={msg.id}
                  className={`flex gap-3 animate-fade-in ${isUser ? "justify-end" : "justify-start"}`}
                >
                  {!isUser && (
                    <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white">
                      <Bot className="h-4 w-4" />
                    </div>
                  )}

                  <div
                    className={`max-w-[85%] space-y-2 rounded-2xl px-4 py-3 text-sm ${
                      isUser
                        ? "bg-indigo-600 text-white"
                        : "border border-slate-200 bg-slate-50 text-slate-800 dark:border-slate-800 dark:bg-slate-800/80 dark:text-slate-100"
                    }`}
                  >
                    {!isUser && (
                      <div className="flex flex-wrap items-center gap-2">
                        <span
                          className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${agentStyle.badge}`}
                        >
                          <span className={`h-1.5 w-1.5 rounded-full ${agentStyle.dot}`} />
                          {msg.agent_name || agentStyle.label}
                        </span>
                        {typeof msg.confidence === "number" && (
                          <span className="text-[11px] text-slate-500 dark:text-slate-400">
                            {Math.round(msg.confidence * 100)}% conf
                          </span>
                        )}
                        <span className="rounded-md bg-slate-200/70 px-1.5 py-0.5 text-[10px] font-mono text-slate-600 dark:bg-slate-700 dark:text-slate-300">
                          {msg.llm_mode === "gemini" ? "Gemini" : "Demo Mode"}
                        </span>
                      </div>
                    )}

                    {isUser ? (
                      <div className="whitespace-pre-wrap leading-relaxed">{msg.content}</div>
                    ) : (
                      <FormattedText text={msg.content} />
                    )}

                    {!isUser && (msg.tool_calls.length > 0 || msg.sources.length > 0) && (
                      <div className="border-t border-slate-200/80 pt-2 dark:border-slate-700/80">
                        <button
                          onClick={() =>
                            setExpandedTools((prev) => ({ ...prev, [msg.id]: !toolsOpen }))
                          }
                          className="inline-flex items-center gap-1.5 text-[11px] font-medium text-indigo-600 hover:underline dark:text-indigo-400"
                        >
                          <Wrench className="h-3 w-3" />
                          <span>
                            {msg.tool_calls.length} tool call(s) &bull; {msg.sources.length} KB source(s)
                          </span>
                          {toolsOpen ? (
                            <ChevronUp className="h-3 w-3" />
                          ) : (
                            <ChevronDown className="h-3 w-3" />
                          )}
                        </button>

                        {toolsOpen && (
                          <div className="mt-2 space-y-1.5 text-[11px]">
                            {msg.tool_calls.map((tc, i) => (
                              <div
                                key={`${tc.tool_name}-${i}`}
                                className="rounded-lg bg-white p-2 font-mono text-slate-600 dark:bg-slate-900 dark:text-slate-300"
                              >
                                <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                                  {tc.tool_name}
                                </span>{" "}
                                &mdash; {tc.result_summary} ({tc.duration_ms}ms)
                              </div>
                            ))}
                            {msg.sources.map((src) => (
                              <div
                                key={src.article_id}
                                className="flex items-center gap-1.5 rounded-lg bg-violet-50 p-2 text-violet-800 dark:bg-violet-950/40 dark:text-violet-300"
                              >
                                <BookOpen className="h-3 w-3 shrink-0" />
                                <span>
                                  {src.article_id}: {src.title} (score {src.score})
                                </span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {isUser && (
                    <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-slate-200 text-slate-700 dark:bg-slate-700 dark:text-slate-200">
                      <User className="h-4 w-4" />
                    </div>
                  )}
                </div>
              );
            })}

            {sending && (
              <div className="flex items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
                <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-indigo-600 text-white">
                  <Loader2 className="h-4 w-4 animate-spin" />
                </div>
                <div className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-2.5 dark:border-slate-800 dark:bg-slate-800/70">
                  Router Agent is classifying intent and orchestrating specialized tools...
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              submitMessage(input);
            }}
            className="border-t border-slate-200 p-4 dark:border-slate-800"
          >
            <div className="flex items-center gap-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Describe your billing, technical, or product question..."
                disabled={sending}
                className="flex-1 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:bg-white disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100 dark:focus:bg-slate-900"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:opacity-50"
              >
                {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                <span>Send</span>
              </button>
            </div>
            {messages.length > 0 && (
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                {QUICK_PROMPTS.slice(0, 4).map((qp) => (
                  <button
                    key={qp.label}
                    type="button"
                    onClick={() => submitMessage(qp.text)}
                    disabled={sending}
                    className="rounded-lg bg-slate-100 px-2.5 py-1 text-[11px] font-medium text-slate-600 transition hover:bg-indigo-50 hover:text-indigo-700 dark:bg-slate-800 dark:text-slate-300"
                  >
                    <Sparkles className="mr-1 inline h-3 w-3" />
                    {qp.label}
                  </button>
                ))}
              </div>
            )}
          </form>
        </section>

        {/* Right: Live Agent Activity Panel */}
        <aside className="flex min-w-0 flex-col gap-4 lg:col-span-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                <Cpu className="h-4 w-4 text-indigo-500" />
                Agent Activity Panel
              </h2>
              <span className="text-[11px] font-medium text-emerald-600 dark:text-emerald-400">
                5 Online
              </span>
            </div>

            <div className="mt-3 space-y-2">
              {agentRoster.map((ag) => {
                const isUsedInConv = latestTraceAgentTypes.has(ag.agent_type);
                const style = AGENT_COLORS[ag.agent_type] || AGENT_COLORS.router;
                return (
                  <div
                    key={ag.agent_type}
                    className={`rounded-xl border p-2.5 transition ${
                      sending && ag.agent_type === "router"
                        ? "border-indigo-500 bg-indigo-50/70 dark:bg-indigo-950/40"
                        : isUsedInConv
                        ? `${style.border} bg-slate-50 dark:bg-slate-800/70`
                        : "border-slate-200/70 dark:border-slate-800"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-slate-900 dark:text-white">
                        {ag.name}
                      </span>
                      <span className="inline-flex items-center gap-1 text-[10px] font-semibold">
                        <span
                          className={`h-1.5 w-1.5 rounded-full ${
                            sending && ag.agent_type === "router"
                              ? "bg-indigo-500 animate-ping"
                              : isUsedInConv
                              ? style.dot
                              : "bg-slate-300 dark:bg-slate-600"
                          }`}
                        />
                        {sending && ag.agent_type === "router"
                          ? "routing"
                          : isUsedInConv
                          ? ag.status
                          : "ready"}
                      </span>
                    </div>
                    <p className="mt-0.5 text-[11px] text-slate-500 dark:text-slate-400">
                      {ag.role}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="flex-1 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              <Activity className="h-4 w-4 text-indigo-500" />
              Execution Trace ({activityTrace.length})
            </h2>

            <div className="mt-3 max-h-[340px] space-y-2.5 overflow-y-auto pr-1">
              {activityTrace.length === 0 ? (
                <p className="py-6 text-center text-xs text-slate-400">
                  Send a message to inspect live multi-agent handoffs and tool calls.
                </p>
              ) : (
                activityTrace.map((step) => {
                  const style = AGENT_COLORS[step.agent_type] || AGENT_COLORS.router;
                  return (
                    <div
                      key={step.id}
                      className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-2.5 text-xs dark:border-slate-800 dark:bg-slate-800/50"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className={`rounded-md border px-2 py-0.5 text-[10px] font-semibold ${style.badge}`}>
                          {step.agent_name}
                        </span>
                        <span className="font-mono text-[10px] text-slate-400">
                          {step.duration_ms}ms
                        </span>
                      </div>
                      <p className="mt-1.5 text-[11px] leading-snug text-slate-700 dark:text-slate-300">
                        {step.summary}
                      </p>
                      <div className="mt-1 flex items-center gap-1 text-[10px] text-emerald-600 dark:text-emerald-400">
                        <CheckCircle2 className="h-3 w-3" />
                        <span>{step.action}</span>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </aside>
      </div>
    </>
  );
}

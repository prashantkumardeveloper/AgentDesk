"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  CheckCircle2,
  Clock,
  Loader2,
  MessageSquare,
  Plus,
  RefreshCw,
  Ticket,
  X,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { FormattedText } from "@/components/FormattedText";
import { ProtectedGate } from "@/components/ProtectedGate";
import { apiClient } from "@/lib/api";
import type {
  CustomerModel,
  SupportTicketModel,
  TicketPriority,
  TicketStatus,
} from "@/types/api";

const PRIORITY_BADGE: Record<TicketPriority, string> = {
  urgent: "bg-rose-100 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800",
  high: "bg-amber-100 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800",
  medium: "bg-sky-100 text-sky-800 border-sky-200 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-800",
  low: "bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700",
};

const STATUS_BADGE: Record<TicketStatus, string> = {
  open: "bg-indigo-100 text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300",
  in_progress: "bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300",
  resolved: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300",
  closed: "bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-400",
};

export default function SupportTicketsPage() {
  return (
    <AppShell
      title="Support Tickets"
      subtitle="Escalated customer conversations, SLA priorities, and conversation context"
    >
      <ProtectedGate>
        <SupportTicketsInner />
      </ProtectedGate>
    </AppShell>
  );
}

function SupportTicketsInner() {
  const { user } = useAuth();
  const [tickets, setTickets] = useState<SupportTicketModel[]>([]);
  const [customers, setCustomers] = useState<CustomerModel[]>([]);
  const [selected, setSelected] = useState<SupportTicketModel | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [priorityFilter, setPriorityFilter] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notesDraft, setNotesDraft] = useState("");

  // New Ticket Modal
  const [modalOpen, setModalOpen] = useState(false);
  const [newCustomerId, setNewCustomerId] = useState("CUST-101");
  const [newSubject, setNewSubject] = useState("");
  const [newSummary, setNewSummary] = useState("");
  const [newPriority, setNewPriority] = useState<TicketPriority>("medium");

  const loadTickets = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [list, custs] = await Promise.all([
        apiClient.getTickets(statusFilter || undefined, priorityFilter || undefined),
        apiClient.getCustomers(),
      ]);
      setTickets(list);
      setCustomers(custs);
      if (list.length > 0) {
        setSelected((prev) => {
          const match = prev ? list.find((t) => t.ticket_id === prev.ticket_id) : null;
          const next = match || list[0];
          setNotesDraft(next.resolution_notes || "");
          return next;
        });
      } else {
        setSelected(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tickets");
    } finally {
      setLoading(false);
    }
  }, [statusFilter, priorityFilter]);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  const handleSelectTicket = (ticket: SupportTicketModel) => {
    setSelected(ticket);
    setNotesDraft(ticket.resolution_notes || "");
  };

  const handleUpdateStatus = async (status: TicketStatus) => {
    if (!selected) return;
    setSaving(true);
    try {
      const updated = await apiClient.updateTicket(selected.ticket_id, {
        status,
        resolution_notes: notesDraft || undefined,
      });
      setSelected(updated);
      setTickets((prev) =>
        prev.map((t) => (t.ticket_id === updated.ticket_id ? updated : t))
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update ticket");
    } finally {
      setSaving(false);
    }
  };

  const handleCreateTicket = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSubject.trim() || !newSummary.trim()) return;
    setSaving(true);
    try {
      const created = await apiClient.createTicket({
        customer_id: newCustomerId,
        subject: newSubject.trim(),
        summary: newSummary.trim(),
        priority: newPriority,
      });
      setModalOpen(false);
      setNewSubject("");
      setNewSummary("");
      await loadTickets();
      handleSelectTicket(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create ticket");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <div className="mb-4 flex items-center justify-end gap-2">
        <button
          onClick={loadTickets}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 shadow-sm hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>Refresh</span>
        </button>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700"
        >
          <Plus className="h-4 w-4" />
          <span>New Ticket</span>
        </button>
      </div>
      {error && (
        <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-200">
          {error}
        </div>
      )}

      {/* Filters */}
      <div className="mb-5 flex flex-wrap items-center gap-3">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200"
        >
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>

        <select
          value={priorityFilter}
          onChange={(e) => setPriorityFilter(e.target.value)}
          className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200"
        >
          <option value="">All Priorities</option>
          <option value="urgent">Urgent</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Ticket List */}
        <div className="space-y-3 lg:col-span-5">
          {loading && tickets.length === 0 ? (
            <div className="flex items-center justify-center rounded-2xl border border-slate-200 bg-white py-16 text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
              <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Loading tickets...
            </div>
          ) : tickets.length === 0 ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900">
              No tickets match the selected filters.
            </div>
          ) : (
            tickets.map((ticket) => {
              const active = selected?.ticket_id === ticket.ticket_id;
              return (
                <button
                  key={ticket.ticket_id}
                  onClick={() => handleSelectTicket(ticket)}
                  className={`w-full rounded-2xl border p-4 text-left transition ${
                    active
                      ? "border-indigo-500 bg-indigo-50/50 shadow-sm dark:border-indigo-500 dark:bg-indigo-950/30"
                      : "border-slate-200 bg-white hover:border-slate-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">
                      {ticket.ticket_id}
                    </span>
                    <div className="flex items-center gap-1.5">
                      <span
                        className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase ${
                          PRIORITY_BADGE[ticket.priority]
                        }`}
                      >
                        {ticket.priority}
                      </span>
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase ${
                          STATUS_BADGE[ticket.status]
                        }`}
                      >
                        {ticket.status.replace("_", " ")}
                      </span>
                    </div>
                  </div>
                  <h3 className="mt-2 line-clamp-1 text-sm font-semibold text-slate-900 dark:text-white">
                    {ticket.subject}
                  </h3>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-500 dark:text-slate-400">
                    {ticket.summary}
                  </p>
                  <div className="mt-3 flex items-center justify-between text-[11px] text-slate-400">
                    <span>{ticket.customer_name}</span>
                    <span>{ticket.assigned_queue}</span>
                  </div>
                </button>
              );
            })
          )}
        </div>

        {/* Ticket Detail & Conversation Context */}
        <div className="lg:col-span-7">
          {selected ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4 dark:border-slate-800">
                <div>
                  <div className="flex items-center gap-2">
                    <Ticket className="h-4 w-4 text-indigo-500" />
                    <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">
                      {selected.ticket_id}
                    </span>
                    <span className="text-xs text-slate-400">&bull;</span>
                    <span className="text-xs text-slate-500">{selected.assigned_queue}</span>
                  </div>
                  <h2 className="mt-1.5 text-lg font-bold text-slate-900 dark:text-white">
                    {selected.subject}
                  </h2>
                  <p className="mt-1 text-xs text-slate-500">
                    Customer: <strong>{selected.customer_name}</strong> ({selected.customer_email}) &bull;{" "}
                    Conv: <span className="font-mono">{selected.conversation_id}</span>
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <span
                    className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${
                      PRIORITY_BADGE[selected.priority]
                    }`}
                  >
                    {selected.priority}
                  </span>
                  <span
                    className={`rounded-full px-3 py-1 text-xs font-semibold uppercase ${
                      STATUS_BADGE[selected.status]
                    }`}
                  >
                    {selected.status.replace("_", " ")}
                  </span>
                </div>
              </div>

              <div className="mt-5 space-y-5">
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Escalation Reason
                  </h3>
                  <p className="mt-1.5 rounded-xl bg-amber-50/80 p-3 text-xs text-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
                    {selected.escalation_reason}
                  </p>
                </div>

                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Summary
                  </h3>
                  <div className="mt-1.5 text-sm text-slate-700 dark:text-slate-300">
                    <FormattedText text={selected.summary} />
                  </div>
                </div>

                <div>
                  <h3 className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
                    <MessageSquare className="h-3.5 w-3.5" />
                    Conversation Context ({selected.context_messages.length})
                  </h3>
                  <div className="mt-2 max-h-52 space-y-2 overflow-y-auto rounded-xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950/60">
                    {selected.context_messages.length === 0 ? (
                      <p className="text-xs text-slate-400">No prior transcript attached.</p>
                    ) : (
                      selected.context_messages.map((m, idx) => (
                        <div key={idx} className="text-xs">
                          <span className="font-semibold uppercase text-indigo-600 dark:text-indigo-400">
                            {m.role}:{" "}
                          </span>
                          <span className="text-slate-700 dark:text-slate-300">{m.content}</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {user?.role === "admin" && (
                  <div className="border-t border-slate-100 pt-4 dark:border-slate-800">
                    <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Resolution Notes
                    </label>
                    <textarea
                      rows={2}
                      value={notesDraft}
                      onChange={(e) => setNotesDraft(e.target.value)}
                      placeholder="Add investigation or resolution notes..."
                      className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-800 outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
                    />
                    <div className="mt-3 flex flex-wrap gap-2">
                      <button
                        disabled={saving}
                        onClick={() => handleUpdateStatus("in_progress")}
                        className="inline-flex items-center gap-1.5 rounded-xl border border-amber-300 bg-amber-50 px-3 py-2 text-xs font-semibold text-amber-800 transition hover:bg-amber-100 disabled:opacity-50 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-300"
                      >
                        <Clock className="h-3.5 w-3.5" />
                        Mark In Progress
                      </button>
                      <button
                        disabled={saving}
                        onClick={() => handleUpdateStatus("resolved")}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-50"
                      >
                        <CheckCircle2 className="h-3.5 w-3.5" />
                        Mark Resolved
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center text-sm text-slate-400 dark:border-slate-800 dark:bg-slate-900">
              Select a support ticket to inspect details and conversation context.
            </div>
          )}
        </div>
      </div>

      {/* Create Ticket Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Create Support Ticket
              </h3>
              <button
                onClick={() => setModalOpen(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleCreateTicket} className="mt-4 space-y-4">
              <div>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Customer
                </label>
                <select
                  value={newCustomerId}
                  onChange={(e) => setNewCustomerId(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
                >
                  {customers.map((c) => (
                    <option key={c.customer_id} value={c.customer_id}>
                      {c.name} ({c.customer_id})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Priority
                </label>
                <select
                  value={newPriority}
                  onChange={(e) => setNewPriority(e.target.value as TicketPriority)}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Subject
                </label>
                <input
                  required
                  value={newSubject}
                  onChange={(e) => setNewSubject(e.target.value)}
                  placeholder="Brief issue summary"
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Description
                </label>
                <textarea
                  required
                  rows={3}
                  value={newSummary}
                  onChange={(e) => setNewSummary(e.target.value)}
                  placeholder="Detailed description and steps to reproduce..."
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 dark:border-slate-700 dark:text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  {saving ? "Creating..." : "Create Ticket"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}

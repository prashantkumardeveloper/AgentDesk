import type {
  AgentActivityStep,
  AgentInfoResponse,
  AnalyticsResponse,
  AuthResponse,
  ChatResponse,
  ConversationModel,
  CustomerModel,
  HealthResponse,
  KBSearchResult,
  KnowledgeArticle,
  MessageModel,
  SupportTicketModel,
  TicketPriority,
  TicketStatus,
  UserPublic,
  UserRole,
} from "@/types/api";

const configuredApiUrl = process.env.NEXT_PUBLIC_API_URL;
export const API_BASE_URL =
  configuredApiUrl !== undefined
    ? configuredApiUrl.replace(/\/$/, "")
    : typeof window !== "undefined" &&
        window.location.hostname !== "localhost" &&
        window.location.hostname !== "127.0.0.1"
      ? ""
      : "http://localhost:8000";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  const response = await fetch(url, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const errBody = await response.json();
      if (typeof errBody?.detail === "string") {
        detail = errBody.detail;
      }
    } catch {
      // Ignore JSON parse error
    }
    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}

export const apiClient = {
  getHealth: () => apiFetch<HealthResponse>("/api/health"),
  getCustomers: () => apiFetch<CustomerModel[]>("/api/customers"),
  getConversations: () => apiFetch<ConversationModel[]>("/api/conversations"),
  createConversation: (customerId: string, title?: string) =>
    apiFetch<ConversationModel>("/api/conversations", {
      method: "POST",
      body: JSON.stringify({ customer_id: customerId, title }),
    }),
  getConversationDetail: (conversationId: string) =>
    apiFetch<{
      conversation: ConversationModel;
      messages: MessageModel[];
      activity_trace: AgentActivityStep[];
    }>(`/api/conversations/${conversationId}`),
  deleteConversation: (conversationId: string) =>
    apiFetch<{ deleted: boolean }>(`/api/conversations/${conversationId}`, {
      method: "DELETE",
    }),
  sendChat: (payload: {
    message: string;
    conversation_id?: string;
    customer_id: string;
  }) =>
    apiFetch<ChatResponse>("/api/chat", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getTickets: (statusFilter?: string, priority?: string) => {
    const params = new URLSearchParams();
    if (statusFilter) params.set("status_filter", statusFilter);
    if (priority) params.set("priority", priority);
    const qs = params.toString();
    return apiFetch<SupportTicketModel[]>(`/api/tickets${qs ? `?${qs}` : ""}`);
  },
  createTicket: (payload: {
    customer_id: string;
    subject: string;
    summary: string;
    priority: TicketPriority;
    escalation_reason?: string;
  }) =>
    apiFetch<SupportTicketModel>("/api/tickets", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateTicket: (
    ticketId: string,
    payload: { status?: TicketStatus; priority?: TicketPriority; resolution_notes?: string }
  ) =>
    apiFetch<SupportTicketModel>(`/api/tickets/${ticketId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  getAgentsStatus: () => apiFetch<AgentInfoResponse[]>("/api/agents/status"),
  getAgentsActivity: (limit = 50) =>
    apiFetch<AgentActivityStep[]>(`/api/agents/activity?limit=${limit}`),
  getAnalytics: () => apiFetch<AnalyticsResponse>("/api/analytics"),
  getKnowledgeBase: (category?: string) =>
    apiFetch<KnowledgeArticle[]>(
      `/api/knowledge-base${category ? `?category=${encodeURIComponent(category)}` : ""}`
    ),
  searchKnowledgeBase: (query: string, category?: string, topK = 6) =>
    apiFetch<KBSearchResult[]>("/api/knowledge-base/search", {
      method: "POST",
      body: JSON.stringify({ query, category: category || null, top_k: topK }),
    }),
  createKnowledgeArticle: (payload: {
    title: string;
    category: "faq" | "technical" | "billing" | "security";
    content: string;
    tags: string[];
  }) =>
    apiFetch<KnowledgeArticle>("/api/knowledge-base", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // --- Auth & Admin Users ---
  register: (payload: {
    name: string;
    email: string;
    password: string;
    confirm_password: string;
  }) =>
    apiFetch<AuthResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  login: (payload: { email: string; password: string; remember_me?: boolean }) =>
    apiFetch<AuthResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  logout: () =>
    apiFetch<{ logged_out: boolean }>("/api/auth/logout", {
      method: "POST",
    }),
  me: () => apiFetch<UserPublic>("/api/auth/me"),
  forgotPassword: (email: string) =>
    apiFetch<{ accepted: boolean; message: string; reset_token_preview?: string }>(
      "/api/auth/forgot-password",
      {
        method: "POST",
        body: JSON.stringify({ email }),
      }
    ),
  resetPassword: (payload: {
    token: string;
    new_password: string;
    confirm_password: string;
  }) =>
    apiFetch<{ reset: boolean; message: string }>("/api/auth/reset-password", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  verifyEmail: (token: string) =>
    apiFetch<{ verified: boolean; message: string }>("/api/auth/verify-email", {
      method: "POST",
      body: JSON.stringify({ token }),
    }),
  googleOAuthStatus: () => apiFetch<{ configured: boolean }>("/api/auth/google"),
  listAdminUsers: () => apiFetch<UserPublic[]>("/api/admin/users"),
  updateUserRole: (userId: string, role: UserRole) =>
    apiFetch<UserPublic>(`/api/admin/users/${userId}/role`, {
      method: "PATCH",
      body: JSON.stringify({ role }),
    }),
};

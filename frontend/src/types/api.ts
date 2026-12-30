export type AgentType = "router" | "billing" | "technical" | "faq" | "escalation";
export type AgentStatusValue = "idle" | "active" | "completed" | "escalated" | "error";
export type TicketPriority = "low" | "medium" | "high" | "urgent";
export type TicketStatus = "open" | "in_progress" | "resolved" | "closed";
export type UserRole = "customer" | "admin";

export interface UserPublic {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  customer_id: string;
  email_verified: boolean;
  created_at: string;
}

export interface AuthResponse {
  user: UserPublic;
  message: string;
  verification_token_preview?: string | null;
}

export interface ToolCallRecord {
  tool_name: string;
  arguments: Record<string, unknown>;
  result_summary: string;
  data?: Record<string, unknown> | null;
  success: boolean;
  duration_ms: number;
}

export interface AgentActivityStep {
  id: string;
  conversation_id: string;
  agent_type: AgentType;
  agent_name: string;
  status: AgentStatusValue;
  action: string;
  summary: string;
  confidence?: number | null;
  duration_ms: number;
  tool_calls: ToolCallRecord[];
  timestamp: string;
}

export interface KnowledgeSourceRef {
  article_id: string;
  title: string;
  category: string;
  score: number;
}

export interface MessageModel {
  id: string;
  conversation_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  agent_type?: AgentType | null;
  agent_name?: string | null;
  intent?: string | null;
  confidence?: number | null;
  tool_calls: ToolCallRecord[];
  sources: KnowledgeSourceRef[];
  escalation_triggered: boolean;
  ticket_id?: string | null;
  llm_mode: string;
  created_at: string;
}

export interface ConversationModel {
  id: string;
  title: string;
  customer_id: string;
  customer_name: string;
  customer_email: string;
  status: string;
  active_agent: AgentType;
  escalated: boolean;
  ticket_id?: string | null;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface SupportTicketModel {
  ticket_id: string;
  conversation_id: string;
  customer_id: string;
  customer_name: string;
  customer_email: string;
  subject: string;
  summary: string;
  priority: TicketPriority;
  status: TicketStatus;
  assigned_queue: string;
  escalation_reason: string;
  context_messages: Array<{ role: string; content: string }>;
  resolution_notes?: string | null;
  created_at: string;
  updated_at: string;
}

export interface CustomerModel {
  customer_id: string;
  name: string;
  email: string;
  company: string;
  plan: string;
  subscription_status: string;
  billing_cycle: string;
  mrr: number;
  next_billing_date: string;
  account_health: string;
  recent_error?: string | null;
}

export interface KnowledgeArticle {
  id: string;
  title: string;
  category: "faq" | "technical" | "billing" | "security";
  content: string;
  tags: string[];
  updated_at: string;
}

export interface KBSearchResult {
  article: KnowledgeArticle;
  score: number;
  matched_terms: string[];
}

export interface RoutingDecision {
  target_agent: AgentType;
  intent: string;
  confidence: number;
  reasoning: string;
  requires_escalation: boolean;
  escalation_priority: TicketPriority;
  escalation_reason?: string | null;
}

export interface ChatResponse {
  conversation: ConversationModel;
  user_message: MessageModel;
  assistant_message: MessageModel;
  routing: RoutingDecision;
  activity_trace: AgentActivityStep[];
  ticket?: SupportTicketModel | null;
  llm_mode: string;
  db_mode: string;
}

export interface AgentInfoResponse {
  agent_type: AgentType;
  name: string;
  role: string;
  status: AgentStatusValue;
  description: string;
  tools: string[];
  handled_count: number;
  avg_confidence: number;
  last_active?: string | null;
}

export interface HealthResponse {
  status: string;
  project: string;
  version: string;
  llm_mode: string;
  llm_model: string;
  db_mode: string;
  agents_online: number;
  knowledge_articles: number;
}

export interface AnalyticsResponse {
  summary: {
    total_conversations: number;
    resolved_queries: number;
    escalated_queries: number;
    escalated_conversations: number;
    resolution_rate: number;
    open_tickets: number;
    total_tickets: number;
  };
  agent_usage: Array<{ agent: string; agent_type: string; queries: number }>;
  agent_performance: Array<{
    agent: string;
    agent_type: string;
    handled: number;
    avg_confidence: number;
    avg_latency_ms: number;
    success_rate: number;
  }>;
  resolution_trend: Array<{
    day: string;
    resolved: number;
    escalated: number;
    rate: number;
  }>;
  ticket_priorities: Array<{ priority: string; count: number }>;
  ticket_statuses: Array<{ status: string; count: number }>;
  recent_tickets: SupportTicketModel[];
  note: string;
}

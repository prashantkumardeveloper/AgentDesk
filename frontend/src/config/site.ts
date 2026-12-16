export interface DeveloperContactConfig {
  name: string;
  role: string;
  email: string;
  phone: string;
  phoneHref: string;
  emailHref: string;
  bio: string;
}

export interface SiteConfig {
  name: string;
  tagline: string;
  description: string;
  version: string;
  githubUrl: string;
  docsPath: string;
  developer: DeveloperContactConfig;
  footerTagline: string;
  copyrightYear: number;
}

export const SITE_CONFIG: SiteConfig = {
  name: "AgentDesk",
  tagline: "Multi-Agent AI Customer Support Platform",
  description:
    "An intelligent customer support platform powered by a central Router Agent, specialized Billing, Technical, and FAQ agents, RAG retrieval, and automated Human Escalation.",
  version: "1.0.0",
  githubUrl: "https://github.com/prashantkumardeveloper/AgentDesk",
  docsPath: "/docs",
  developer: {
    name: "Prashant Kumar",
    role: "Full-Stack & AI Systems Engineer",
    email: "developer.prashant.kumar@gmail.com",
    phone: "+91 8102985206",
    emailHref: "mailto:developer.prashant.kumar@gmail.com",
    phoneHref: "tel:+918102985206",
    bio: "Software engineer focused on production-grade multi-agent AI architectures, retrieval-augmented generation, and clean full-stack SaaS experiences.",
  },
  footerTagline: "Building intelligent AI-powered solutions.",
  copyrightYear: 2026,
};

export const AGENT_COLORS: Record<
  string,
  { label: string; badge: string; dot: string; border: string }
> = {
  router: {
    label: "Router Agent",
    badge:
      "bg-indigo-50 text-indigo-700 border-indigo-200 dark:bg-indigo-950/60 dark:text-indigo-300 dark:border-indigo-800",
    dot: "bg-indigo-500",
    border: "border-indigo-500/30",
  },
  billing: {
    label: "Billing Agent",
    badge:
      "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
    dot: "bg-emerald-500",
    border: "border-emerald-500/30",
  },
  technical: {
    label: "Technical Support Agent",
    badge:
      "bg-sky-50 text-sky-700 border-sky-200 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-800",
    dot: "bg-sky-500",
    border: "border-sky-500/30",
  },
  faq: {
    label: "FAQ Agent",
    badge:
      "bg-violet-50 text-violet-700 border-violet-200 dark:bg-violet-950/60 dark:text-violet-300 dark:border-violet-800",
    dot: "bg-violet-500",
    border: "border-violet-500/30",
  },
  escalation: {
    label: "Human Escalation",
    badge:
      "bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800",
    dot: "bg-amber-500",
    border: "border-amber-500/30",
  },
};

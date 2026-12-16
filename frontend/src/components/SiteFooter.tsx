import Link from "next/link";
import { Bot, Github, Mail, Phone } from "lucide-react";
import { SITE_CONFIG } from "@/config/site";

export function SiteFooter() {
  return (
    <footer className="border-t border-slate-200 bg-white/80 dark:border-slate-800 dark:bg-slate-950/80">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="flex flex-col justify-between gap-8 md:flex-row md:items-center">
          <div className="space-y-2">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white shadow-sm">
                <Bot className="h-4 w-4" />
              </div>
              <span className="text-base font-semibold tracking-tight text-slate-900 dark:text-white">
                {SITE_CONFIG.name}
              </span>
            </div>
            <p className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Designed &amp; Developed by {SITE_CONFIG.developer.name}
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {SITE_CONFIG.footerTagline}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-5 text-sm text-slate-600 dark:text-slate-400">
            <a
              href={SITE_CONFIG.developer.emailHref}
              className="inline-flex items-center gap-1.5 transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
            >
              <Mail className="h-4 w-4" />
              <span>{SITE_CONFIG.developer.email}</span>
            </a>
            <a
              href={SITE_CONFIG.developer.phoneHref}
              className="inline-flex items-center gap-1.5 transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
            >
              <Phone className="h-4 w-4" />
              <span>{SITE_CONFIG.developer.phone}</span>
            </a>
            <a
              href={SITE_CONFIG.githubUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
            >
              <Github className="h-4 w-4" />
              <span>GitHub</span>
            </a>
            <Link
              href="/settings"
              className="transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
            >
              About
            </Link>
          </div>
        </div>

        <div className="mt-8 flex flex-col items-start justify-between gap-2 border-t border-slate-200/80 pt-6 text-xs text-slate-500 dark:border-slate-800/80 dark:text-slate-500 sm:flex-row sm:items-center">
          <p>
            &copy; {SITE_CONFIG.copyrightYear} {SITE_CONFIG.name} &bull; {SITE_CONFIG.developer.name}. All rights reserved.
          </p>
          <p>Multi-Agent AI Customer Support Platform (v{SITE_CONFIG.version})</p>
        </div>
      </div>
    </footer>
  );
}

import React from 'react';
import fs from 'fs';
import path from 'path';
import Link from 'next/link';
import {
  Sparkles,
  CheckCircle2,
  ShieldAlert,
  Clock,
  ExternalLink,
  Terminal,
  Trophy,
} from 'lucide-react';
import Round2ProblemsClient, {
  type Round2ProblemItem,
} from '@/components/round2-problems-client';

export const dynamic = 'force-static';

function getCodeVitaInfo() {
  const infoPath = path.join(process.cwd(), 'content', 'codevita-info.json');
  return JSON.parse(fs.readFileSync(infoPath, 'utf8'));
}

function getRound2Problems(): Round2ProblemItem[] {
  const problemsDir = path.join(process.cwd(), 'content', 'problems');
  const dirs = fs.readdirSync(problemsDir).sort();
  const list: Round2ProblemItem[] = [];

  for (const dirName of dirs) {
    const pJsonPath = path.join(problemsDir, dirName, 'problem.json');
    if (!fs.existsSync(pJsonPath)) continue;
    const data = JSON.parse(fs.readFileSync(pJsonPath, 'utf8'));
    const topics: string[] = Array.isArray(data.topics) ? data.topics : [];
    if (!topics.includes('CodeVita Round 2')) continue;

    const seasonTag =
      topics.find((t) => t.startsWith('CodeVita Season ')) || 'CodeVita Round 2';
    const seasonLabel = seasonTag
      .replace('CodeVita ', '')
      .replace(' Round 2', ' • R2');
    const numericId = parseInt(String(data.id || '').replace(/\D/g, ''), 10) || 0;

    list.push({
      number: numericId,
      slug: data.slug,
      title: data.title,
      difficulty: data.difficulty,
      seasonTag,
      seasonLabel,
      topics,
      timeLimitMs: data.timeLimitMs || 1000,
    });
  }

  return list.sort((a, b) => a.number - b.number);
}

export default function Round2Page() {
  const info = getCodeVitaInfo();
  const round2Problems = getRound2Problems();
  const round2 = info.round2Updates || {};
  const whatsNew: Array<{ title: string; detail: string }> = round2.whatsNew || [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-10 w-full">
      {/* Header & Direct Action Banner */}
      <div className="p-6 sm:p-8 rounded-2xl bg-gradient-to-r from-indigo-950/60 via-slate-900 to-slate-900 border border-indigo-700/40 space-y-5 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-indigo-300 text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5" />
            <span>{info.season} • {info.activeRound}</span>
          </div>
          <span className="text-xs text-slate-400">
            Official portal check: <strong className="text-slate-200">{info.lastVerified}</strong>
          </span>
        </div>

        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-2">
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-white">
              CodeVita Round 2 Questions
            </h1>
            <p className="text-xs sm:text-sm text-slate-300 max-w-3xl leading-relaxed">
              Dedicated direct arena for all{' '}
              <strong className="text-indigo-300">{round2Problems.length} verified TCS CodeVita Round 2 Qualifier problems</strong>{' '}
              from Seasons 11, 12, and 13 — separated cleanly from the 232-problem Round 1 &amp; MockVita practice bank.
            </p>
          </div>

          <div className="flex flex-wrap gap-2.5 shrink-0">
            <Link
              href="/contest"
              className="flex items-center space-x-2 px-4 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition shadow-md shadow-indigo-600/20"
            >
              <Trophy className="w-4 h-4" />
              <span>Take R2 Mock Contest</span>
            </Link>
            <Link
              href="/problems?round=ROUND_1"
              className="flex items-center space-x-2 px-4 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-xs font-semibold transition"
            >
              <Terminal className="w-4 h-4 text-emerald-400" />
              <span>Switch to Round 1 (232)</span>
            </Link>
            <a
              href={info.portalUrl}
              target="_blank"
              rel="noreferrer"
              className="flex items-center space-x-1.5 px-3.5 py-2.5 rounded-lg bg-slate-950 hover:bg-slate-900 border border-slate-800 text-slate-300 text-xs font-semibold transition"
            >
              <span>Official Portal</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          </div>
        </div>

        <div className="p-3.5 rounded-xl bg-amber-950/30 border border-amber-700/40 flex items-start space-x-3">
          <ShieldAlert className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
          <p className="text-xs text-amber-100/90 leading-relaxed">
            <strong className="text-amber-300">Season 14 Note:</strong> {round2.season14Status}{' '}
            Only problems verified to have appeared in official TCS CodeVita Round 2 rounds are listed here.
          </p>
        </div>
      </div>

      {/* Direct Clickable Round 2 Problems */}
      <Round2ProblemsClient problems={round2Problems} />

      {/* What's New in CodeVita Round 2 */}
      <section className="space-y-4 pt-2 border-t border-slate-800/80">
        <div className="flex items-center space-x-2">
          <Clock className="w-5 h-5 text-indigo-400" />
          <h2 className="text-xl font-bold text-white">
            What&apos;s New in CodeVita Round 2 (Season 14 Official Rules)
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {whatsNew.map((item) => (
            <div
              key={item.title}
              className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-2 hover:border-indigo-500/40 transition"
            >
              <div className="flex items-center space-x-2 text-indigo-300 font-semibold text-sm">
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                <span>{item.title}</span>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">{item.detail}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

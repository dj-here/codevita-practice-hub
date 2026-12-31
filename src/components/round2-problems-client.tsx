'use client';

import React, { useState, useEffect, useMemo } from 'react';
import Link from 'next/link';
import { Search, Clock, ArrowRight, CheckCircle2, Sparkles } from 'lucide-react';

export interface Round2ProblemItem {
  number: number;
  slug: string;
  title: string;
  difficulty: string;
  seasonTag: string;
  seasonLabel: string;
  topics: string[];
  timeLimitMs: number;
}

const SEASON_FILTERS = [
  { id: 'ALL', label: 'All Round 2' },
  { id: 'CodeVita Season 13 Round 2', label: 'Season 13 R2 (Nov 2025)' },
  { id: 'CodeVita Season 12 Round 2', label: 'Season 12 R2' },
  { id: 'CodeVita Season 11 Round 2', label: 'Season 11 R2 (Jan 2024)' },
];

export default function Round2ProblemsClient({
  problems,
}: {
  problems: Round2ProblemItem[];
}) {
  const [selectedSeason, setSelectedSeason] = useState('ALL');
  const [difficulty, setDifficulty] = useState('ALL');
  const [search, setSearch] = useState('');
  const [statusMap, setStatusMap] = useState<Record<string, 'SOLVED' | 'ATTEMPTED' | 'UNSOLVED'>>({});

  useEffect(() => {
    let active = true;
    async function loadUserStatuses() {
      try {
        const res = await fetch('/api/problems?round=ROUND_2&limit=50');
        if (!res.ok) return;
        const data = await res.json();
        if (!active || !Array.isArray(data.problems)) return;
        const nextMap: Record<string, 'SOLVED' | 'ATTEMPTED' | 'UNSOLVED'> = {};
        for (const item of data.problems) {
          if (item.slug && item.userStatus) {
            nextMap[item.slug] = item.userStatus;
          }
        }
        setStatusMap(nextMap);
      } catch {
        // Optional user status enrichment; ignore when offline or logged out.
      }
    }
    loadUserStatuses();
    return () => {
      active = false;
    };
  }, []);

  const seasonCounts = useMemo(() => {
    const counts: Record<string, number> = { ALL: problems.length };
    for (const p of problems) {
      counts[p.seasonTag] = (counts[p.seasonTag] || 0) + 1;
    }
    return counts;
  }, [problems]);

  const filteredProblems = useMemo(() => {
    const q = search.trim().toLowerCase();
    return problems.filter((p) => {
      if (selectedSeason !== 'ALL' && p.seasonTag !== selectedSeason) return false;
      if (difficulty !== 'ALL' && p.difficulty !== difficulty) return false;
      if (q) {
        const matchesText =
          p.title.toLowerCase().includes(q) ||
          p.slug.toLowerCase().includes(q) ||
          p.topics.some((t) => t.toLowerCase().includes(q));
        if (!matchesText) return false;
      }
      return true;
    });
  }, [problems, selectedSeason, difficulty, search]);

  return (
    <section className="space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-5 h-5 text-indigo-400" />
          <h2 className="text-xl font-bold text-white">
            Direct Round 2 Questions ({filteredProblems.length})
          </h2>
        </div>

        {/* Season Filter Pills */}
        <div className="flex flex-wrap gap-2">
          {SEASON_FILTERS.map((sf) => (
            <button
              key={sf.id}
              type="button"
              onClick={() => setSelectedSeason(sf.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
                selectedSeason === sf.id
                  ? 'bg-indigo-600 text-white border-indigo-500 shadow-sm shadow-indigo-500/30'
                  : 'bg-slate-900 text-slate-300 border-slate-800 hover:bg-slate-800'
              }`}
            >
              {sf.label} ({seasonCounts[sf.id] || 0})
            </button>
          ))}
        </div>
      </div>

      {/* Search & Difficulty Filter Bar */}
      <div className="grid grid-cols-1 sm:grid-cols-12 gap-3 bg-slate-900/60 p-4 rounded-xl border border-slate-800">
        <div className="sm:col-span-8 relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
            <Search className="w-4 h-4" />
          </div>
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search verified Round 2 questions by title or topic (e.g., Ascii Homes, Chess Key)..."
            className="w-full pl-9 pr-3 py-2 bg-slate-950 border border-slate-800 rounded-lg text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
        </div>

        <div className="sm:col-span-4">
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
            className="w-full py-2 px-3 bg-slate-950 border border-slate-800 rounded-lg text-xs text-slate-200 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          >
            <option value="ALL">All Difficulties (Medium &amp; Hard)</option>
            <option value="MEDIUM">Medium</option>
            <option value="HARD">Hard</option>
          </select>
        </div>
      </div>

      {/* Direct Clickable Round 2 Question List */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        {filteredProblems.length === 0 ? (
          <div className="p-10 text-center space-y-2">
            <p className="text-sm font-medium text-slate-300">
              No Round 2 problems match the current filter.
            </p>
            <button
              type="button"
              onClick={() => {
                setSelectedSeason('ALL');
                setDifficulty('ALL');
                setSearch('');
              }}
              className="text-xs text-indigo-400 hover:text-indigo-300 font-semibold"
            >
              Reset Round 2 Filters
            </button>
          </div>
        ) : (
          <div className="divide-y divide-slate-800/80">
            {filteredProblems.map((p) => {
              const userStatus = statusMap[p.slug];
              const diffColors =
                p.difficulty === 'HARD'
                  ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                  : 'bg-amber-500/10 text-amber-400 border-amber-500/20';

              const algoTopics = p.topics.filter(
                (t) => t !== 'CodeVita Round 2' && !t.includes('Round 2')
              );

              return (
                <div
                  key={p.slug}
                  className="p-4 sm:p-5 hover:bg-slate-800/40 transition flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                >
                  <div className="space-y-1.5 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-mono text-slate-500">#{p.number}</span>
                      <Link
                        href={`/problems/${p.slug}`}
                        className="text-sm sm:text-base font-semibold text-white hover:text-indigo-300 transition"
                      >
                        {p.title}
                      </Link>
                      {userStatus === 'SOLVED' && (
                        <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded-full bg-emerald-950/80 text-emerald-400 border border-emerald-700/40 text-[10px] font-bold">
                          <CheckCircle2 className="w-3 h-3" />
                          <span>SOLVED</span>
                        </span>
                      )}
                      {userStatus === 'ATTEMPTED' && (
                        <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-amber-950/80 text-amber-400 border border-amber-700/40 text-[10px] font-bold">
                          ATTEMPTED
                        </span>
                      )}
                    </div>

                    <div className="flex flex-wrap items-center gap-1.5">
                      <span
                        className={`text-[10px] font-semibold px-2 py-0.5 rounded border ${diffColors}`}
                      >
                        {p.difficulty}
                      </span>
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded border bg-indigo-500/10 text-indigo-300 border-indigo-500/30">
                        {p.seasonLabel}
                      </span>
                      {algoTopics.map((t) => (
                        <span
                          key={t}
                          className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700/60"
                        >
                          {t}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="flex items-center space-x-4 shrink-0">
                    <div className="flex items-center space-x-1 text-xs text-slate-400">
                      <Clock className="w-3.5 h-3.5 text-slate-500" />
                      <span>{p.timeLimitMs} ms</span>
                    </div>
                    <Link
                      href={`/problems/${p.slug}`}
                      className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition shadow-sm shadow-indigo-500/20"
                    >
                      <span>Solve</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}

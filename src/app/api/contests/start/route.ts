import { NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';
import { getServerSession } from 'next-auth';
import { authOptions } from '@/lib/auth';
import { z } from 'zod';

export const dynamic = 'force-dynamic';

const startContestSchema = z.object({
  presetType: z.enum([
    'STANDARD_90',
    'STANDARD_180',
    'SEASON_14_MOCKVITA_1',
    'SEASON_14_MOCKVITA_2',
    'SEASON_13_ROUND_2_A',
    'SEASON_13_ROUND_2_B',
    'SEASON_12_ROUND_2',
    'ROUND_2_QUALIFIER',
    'CUSTOM',
  ]),
  durationMinutes: z.number().int().min(15).max(300).optional(),
  problemCount: z.number().int().min(1).max(10).optional(),
  roundPool: z.enum(['ALL', 'ROUND_1', 'ROUND_2']).optional(),
  difficultyMix: z
    .object({
      EASY: z.number().int().min(0).default(1),
      MEDIUM: z.number().int().min(0).default(1),
      HARD: z.number().int().min(0).default(1),
    })
    .optional(),
});

function shuffleArray<T>(array: T[]): T[] {
  const arr = [...array];
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

export async function POST(req: Request) {
  try {
    const session = await getServerSession(authOptions);
    if (!session?.user?.id) {
      return NextResponse.json({ error: 'Authentication required' }, { status: 401 });
    }
    const userId = session.user.id;

    const body = await req.json().catch(() => ({}));
    const parseResult = startContestSchema.safeParse(body);
    if (!parseResult.success) {
      return NextResponse.json(
        { error: 'Invalid contest parameters', details: parseResult.error.format() },
        { status: 400 }
      );
    }

    const { presetType } = parseResult.data;

    let durationMinutes = 90;
    let contestTitle = 'MockVita Sprint Contest';
    let difficultyMix = { EASY: 1, MEDIUM: 1, HARD: 1 };
    let poolFilter: any = {
      problemTags: { none: { tag: { name: 'CodeVita Round 2' } } },
    };

    if (presetType === 'STANDARD_90') {
      durationMinutes = 90;
      contestTitle = 'MockVita 90-Min Sprint (Round 1)';
      difficultyMix = { EASY: 1, MEDIUM: 1, HARD: 1 };
    } else if (presetType === 'STANDARD_180') {
      durationMinutes = 180;
      contestTitle = 'TCS CodeVita Round 1 Pre-Qualifier Simulation';
      difficultyMix = { EASY: 2, MEDIUM: 3, HARD: 1 };
    } else if (presetType === 'SEASON_14_MOCKVITA_1') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Season 14 MockVita 1';
    } else if (presetType === 'SEASON_14_MOCKVITA_2') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Season 14 MockVita 2';
    } else if (presetType === 'SEASON_13_ROUND_2_A') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Season 13 Round 2 (Set A)';
    } else if (presetType === 'SEASON_13_ROUND_2_B') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Season 13 Round 2 (Set B)';
    } else if (presetType === 'SEASON_12_ROUND_2') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Season 12 Round 2';
    } else if (presetType === 'ROUND_2_QUALIFIER') {
      durationMinutes = 180;
      contestTitle = 'CodeVita Round 2 Qualifier Simulation';
      difficultyMix = { EASY: 0, MEDIUM: 3, HARD: 3 };
      poolFilter = {
        problemTags: { some: { tag: { name: 'CodeVita Round 2' } } },
      };
    } else if (presetType === 'CUSTOM') {
      durationMinutes = parseResult.data.durationMinutes || 90;
      difficultyMix = parseResult.data.difficultyMix || { EASY: 1, MEDIUM: 1, HARD: 1 };
      const rp = parseResult.data.roundPool || 'ALL';
      if (rp === 'ROUND_2') {
        poolFilter = { problemTags: { some: { tag: { name: 'CodeVita Round 2' } } } };
        contestTitle = `Custom Round 2 Contest (${durationMinutes}m)`;
      } else if (rp === 'ROUND_1') {
        poolFilter = { problemTags: { none: { tag: { name: 'CodeVita Round 2' } } } };
        contestTitle = `Custom Round 1 Contest (${durationMinutes}m)`;
      } else {
        poolFilter = {};
        contestTitle = `Custom Mock Contest (${durationMinutes}m)`;
      }
    }

    let selectedProblemIds: string[] = [];

    const FIXED_PRESET_SLUGS: Record<string, string[]> = {
      SEASON_14_MOCKVITA_1: [
        'cv227-tom-and-jerry',
        'cv228-grid-value',
        'cv229-create-target-array',
        'cv230-towers',
        'cv231-surajkund-mela-rides',
        'cv232-lucky-group',
      ],
      SEASON_14_MOCKVITA_2: [
        'cv221-cable-wrap',
        'cv222-ladder-problem',
        'cv223-uno-game',
        'cv224-zoobin',
        'cv225-path-finder',
        'cv226-solve-the-expression',
      ],
      SEASON_13_ROUND_2_A: [
        'cv233-ascii-homes',
        'cv234-isha-and-nisha',
        'cv235-2d-jenga',
        'cv236-wall-shooter',
        'cv237-rubiverse',
        'cv238-interstellar',
      ],
      SEASON_13_ROUND_2_B: [
        'cv239-fun-with-clock',
        'cv240-folded-area',
        'cv241-cubemid',
        'cv242-bubble-shooter',
        'cv243-minimum-holes',
      ],
      SEASON_12_ROUND_2: [
        'cv244-cargo-shipping',
        'cv245-agilans-project',
        'cv246-bands-3',
        'cv247-maximum-strength',
        'cv248-min-office-hours',
        'cv249-chess-key',
      ],
    };

    if (FIXED_PRESET_SLUGS[presetType]) {
      const fixedSlugs = FIXED_PRESET_SLUGS[presetType];
      const fixedProblems = await prisma.problem.findMany({
        where: { slug: { in: fixedSlugs } },
        select: { id: true, slug: true },
      });
      const slugMap = new Map(fixedProblems.map((p) => [p.slug, p.id]));
      selectedProblemIds = fixedSlugs
        .map((slug) => slugMap.get(slug))
        .filter((id): id is string => Boolean(id));
    } else {
      // 1. Fetch user's already solved problem IDs to exclude them if possible
      const solvedRecords = await prisma.userProgress.findMany({
        where: { userId, solved: true },
        select: { problemId: true },
      });
      const solvedIds = new Set(solvedRecords.map((r) => r.problemId));

      // 2. Select problems for each difficulty tier
      for (const [diff, count] of Object.entries(difficultyMix)) {
        if (count <= 0) continue;

        // First query: published problems in this difficulty NOT solved by user
        const candidateProblems = await prisma.problem.findMany({
          where: {
            difficulty: diff,
            isPublished: true,
            ...poolFilter,
            id: { notIn: Array.from(solvedIds).concat(selectedProblemIds) },
          },
          select: { id: true },
        });

        let chosen = shuffleArray(candidateProblems).slice(0, count);

        // If not enough unsolved problems, fill remainder from general published pool of this difficulty
        if (chosen.length < count) {
          const remainingNeeded = count - chosen.length;
          const fallbackCandidates = await prisma.problem.findMany({
            where: {
              difficulty: diff,
              isPublished: true,
              ...poolFilter,
              id: { notIn: selectedProblemIds.concat(chosen.map((c) => c.id)) },
            },
            select: { id: true },
          });
          const fallbackChosen = shuffleArray(fallbackCandidates).slice(0, remainingNeeded);
          chosen = chosen.concat(fallbackChosen);
        }

        chosen.forEach((p) => selectedProblemIds.push(p.id));
      }
    }

    if (selectedProblemIds.length === 0) {
      return NextResponse.json(
        { error: 'Insufficient problems available to create contest' },
        { status: 500 }
      );
    }

    // 3. Create unique Contest record
    const timestamp = Date.now();
    const contestSlug = `mock-${presetType.toLowerCase()}-${timestamp}`;
    const contest = await prisma.contest.create({
      data: {
        slug: contestSlug,
        title: `${contestTitle} #${Math.floor(timestamp / 1000).toString().slice(-4)}`,
        description: `Timed algorithmic contest simulation with ${selectedProblemIds.length} challenges.`,
        durationMinutes,
        presetType,
        isPublished: true,
        contestProblems: {
          create: selectedProblemIds.map((probId, idx) => ({
            problemId: probId,
            points: 100,
            orderIndex: idx + 1,
          })),
        },
      },
      include: {
        contestProblems: {
          include: {
            problem: {
              select: {
                id: true,
                slug: true,
                title: true,
                difficulty: true,
              },
            },
          },
          orderBy: { orderIndex: 'asc' },
        },
      },
    });

    // 4. Create ContestAttempt with server-authoritative timer
    const startedAt = new Date();
    const endsAt = new Date(startedAt.getTime() + durationMinutes * 60 * 1000);

    const attempt = await prisma.contestAttempt.create({
      data: {
        contestId: contest.id,
        userId,
        startedAt,
        endsAt,
        status: 'IN_PROGRESS',
        score: 0,
      },
    });

    return NextResponse.json({
      attemptId: attempt.id,
      contestId: contest.id,
      contestTitle: contest.title,
      durationMinutes,
      startedAt: attempt.startedAt,
      endsAt: attempt.endsAt,
      problems: contest.contestProblems.map((cp) => ({
        problemId: cp.problem.id,
        slug: cp.problem.slug,
        title: cp.problem.title,
        difficulty: cp.problem.difficulty,
        points: cp.points,
        orderIndex: cp.orderIndex,
      })),
    });
  } catch (error: any) {
    console.error('Start contest error:', error);
    return NextResponse.json(
      { error: 'Failed to initiate mock contest' },
      { status: 500 }
    );
  }
}

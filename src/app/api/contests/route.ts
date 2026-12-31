import { NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';
import { getServerSession } from 'next-auth';
import { authOptions } from '@/lib/auth';

export const dynamic = 'force-dynamic';

export async function GET(req: Request) {
  try {
    const session = await getServerSession(authOptions);
    const userId = session?.user?.id;

    // Presets
    const presets = [
      {
        id: 'mockvita-sprint',
        round: 'ROUND_1',
        title: 'MockVita Sprint (Round 1)',
        description: 'Rapid 90-minute Round 1 competition with 3 algorithmic challenges (1 Easy, 1 Medium, 1 Hard). Perfect for daily contest conditioning.',
        durationMinutes: 90,
        problemCount: 3,
        presetType: 'STANDARD_90',
        difficultyDistribution: { EASY: 1, MEDIUM: 1, HARD: 1 },
      },
      {
        id: 'codevita-season-14-mockvita-1',
        round: 'ROUND_1',
        title: 'CodeVita Season 14 MockVita 1',
        description: 'Authentic 6-problem Round 1 warm-up: Tom and Jerry, Grid Value, Create Target Array, Towers, Surajkund Mela Rides, and Lucky Group with 180 min timer.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'SEASON_14_MOCKVITA_1',
        difficultyDistribution: { EASY: 0, MEDIUM: 2, HARD: 4 },
      },
      {
        id: 'codevita-season-14-mockvita-2',
        round: 'ROUND_1',
        title: 'CodeVita Season 14 MockVita 2',
        description: 'Authentic 6-problem Round 1 warm-up: Cable Wrap, Ladder Problem, Uno Game, Zoobin, Path Finder, and Solve The Expression with 180 min timer.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'SEASON_14_MOCKVITA_2',
        difficultyDistribution: { EASY: 0, MEDIUM: 3, HARD: 3 },
      },
      {
        id: 'codevita-prequalifier',
        round: 'ROUND_1',
        title: 'Round 1 Pre-Qualifier Simulation',
        description: 'Comprehensive 180-minute full simulation with 6 Round 1 problems (2 Easy, 3 Medium, 1 Hard). Replicates TCS CodeVita Round 1 under exact contest time pressure.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'STANDARD_180',
        difficultyDistribution: { EASY: 2, MEDIUM: 3, HARD: 1 },
      },
      {
        id: 'codevita-season-13-round-2-set-a',
        round: 'ROUND_2',
        title: 'CodeVita Season 13 Round 2 (Set A)',
        description: 'Verified Season 13 Qualifier simulation: Ascii Homes, Isha And Nisha, 2D Jenga, Wall Shooter, Rubiverse, and InterStellar with 180 min timer.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'SEASON_13_ROUND_2_A',
        difficultyDistribution: { EASY: 0, MEDIUM: 2, HARD: 4 },
      },
      {
        id: 'codevita-season-13-round-2-set-b',
        round: 'ROUND_2',
        title: 'CodeVita Season 13 Round 2 (Set B)',
        description: 'Verified Season 13 Qualifier simulation: Fun With Clock, Folded Area, Cubemid, Bubble Shooter, and Minimum Holes with 180 min timer.',
        durationMinutes: 180,
        problemCount: 5,
        presetType: 'SEASON_13_ROUND_2_B',
        difficultyDistribution: { EASY: 0, MEDIUM: 2, HARD: 3 },
      },
      {
        id: 'codevita-season-12-round-2',
        round: 'ROUND_2',
        title: 'CodeVita Season 12 Round 2',
        description: 'Verified Season 12 Qualifier simulation: Cargo Shipping, Agilan\'s Project, Bands 3, Maximum Strength, Min Office Hours, and Chess Key with 180 min timer.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'SEASON_12_ROUND_2',
        difficultyDistribution: { EASY: 0, MEDIUM: 4, HARD: 2 },
      },
      {
        id: 'codevita-round-2-qualifier',
        round: 'ROUND_2',
        title: 'Round 2 Qualifier Random Mix',
        description: 'Full 180-minute Qualifier simulation selecting 6 verified Round 2 challenges (3 Medium, 3 Hard) from Seasons 11, 12, and 13.',
        durationMinutes: 180,
        problemCount: 6,
        presetType: 'ROUND_2_QUALIFIER',
        difficultyDistribution: { EASY: 0, MEDIUM: 3, HARD: 3 },
      },
    ];

    // Fetch user's past attempts if authenticated
    let userAttempts: any[] = [];
    if (userId) {
      userAttempts = await prisma.contestAttempt.findMany({
        where: { userId },
        orderBy: { createdAt: 'desc' },
        take: 20,
        include: {
          contest: {
            select: {
              title: true,
              durationMinutes: true,
              presetType: true,
            },
          },
          submissions: {
            select: {
              id: true,
              problemId: true,
              verdict: true,
              createdAt: true,
            },
          },
        },
      });
    }

    const response = NextResponse.json({
      presets,
      pastAttempts: userAttempts.map((att) => ({
        id: att.id,
        contestTitle: att.contest.title,
        durationMinutes: att.contest.durationMinutes,
        presetType: att.contest.presetType,
        score: att.score,
        status: att.status,
        startedAt: att.startedAt,
        endsAt: att.endsAt,
        submittedAt: att.submittedAt,
        totalTimeSpentSec: att.totalTimeSpentSec,
        submissionCount: att.submissions.length,
      })),
    });

    if (!userId) {
      response.headers.set(
        'Cache-Control',
        'public, s-maxage=120, stale-while-revalidate=600'
      );
    }

    return response;
  } catch (error: any) {
    console.error('Contest list API error:', error);
    return NextResponse.json(
      { error: 'Failed to retrieve contest presets' },
      { status: 500 }
    );
  }
}

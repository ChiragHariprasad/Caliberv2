import { afterEach, expect, it, vi } from 'vitest';
import { loadSnapshot } from './api';
import { fallbackSnapshot } from './data';
import { applyAssessment, formatAssessment } from './snapshot';

const revision = {
  assessment_id: 'strategy-2', assessment_version: 2, supersedes_assessment_id: 'strategy-1',
  subject: { driver_number: 16 }, status: 'PROVISIONAL',
  data_coverage: { event_context: 'COMPLETE', strategy: 'PARTIAL', vehicle_response: 'MISSING' },
  supporting_finding_refs: ['finding-1'], evidence_refs: ['event-1'],
  impact: { summary: 'Revised pit window', forecast: { position_delta_range: [0, 0] as [number, number] } },
};
const before = {
  ...fallbackSnapshot,
  assessments: [{ ...fallbackSnapshot.assessments[0], id: 'strategy-1' }, fallbackSnapshot.assessments[1]],
};

afterEach(() => vi.unstubAllGlobals());

it('replaces the superseded driver revision, keeping other drivers and real coverage', () => {
  const next = applyAssessment(before, revision);
  expect(next.assessments.map(a => a.id)).toEqual(['strategy-2', 'impact-44']);
  expect(next.assessments[0]).toMatchObject({
    dataCoverage: { event_context: 'COMPLETE', strategy: 'PARTIAL', vehicle_response: 'MISSING' },
    supportingFindingRefs: ['finding-1'], evidence: ['event-1'], supersedesId: 'strategy-1',
    forecast: 'Hold track position (0 net delta)',
  });
  expect(before.assessments[0].id).toBe('strategy-1');
});

it('does not invent coverage when the backend omitted it', () => {
  expect(formatAssessment({ assessment_id: 'no-data' }).dataCoverage).toBeUndefined();
});

it('ignores legacy empty events, duplicate IDs and late superseded revisions', () => {
  const next = applyAssessment(before, revision);
  expect(applyAssessment(next, {} as typeof revision)).toBe(next);
  expect(applyAssessment(next, revision)).toBe(next);
  expect(applyAssessment(next, { assessment_id: 'strategy-1', subject: revision.subject })).toBe(next);
});

it('uses an empty backend grid as authoritative without fetching demo slices', async () => {
  const empty = { ...before, drivers: [], assessments: [], strategies: [], sectors: [], timeline: [], sessionName: 'Empty grid' };
  const request = vi.fn(async () => Response.json(empty));
  vi.stubGlobal('fetch', request);
  expect(await loadSnapshot()).toEqual({ snapshot: empty, connected: true });
  expect(request).toHaveBeenCalledTimes(1);
});

it('labels a single offline snapshot and never mixes in partial API replies', async () => {
  const request = vi.fn(async (url: string) =>
    url === '/api/session' ? Response.json({ sessionName: 'Partial session' }) : new Response(null, { status: 503 }));
  vi.stubGlobal('fetch', request);
  const { connected, snapshot } = await loadSnapshot();
  expect(connected).toBe(false);
  expect(snapshot.dataMode).toBe('DEMO');
  expect(snapshot.sessionName).toBe('Monaco Grand Prix');
  expect(request).toHaveBeenCalledTimes(1);
});

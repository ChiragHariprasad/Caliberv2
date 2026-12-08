import { expect, test } from '@playwright/test';

test('offline demo recovers to backend evidence and a complete operator decision', async ({ page }) => {
  let offline = true;
  const assessment = {
    id: 'assessment-1', version: 2, driverNumber: 16, title: 'Pit window revised',
    narrative: 'Race control reported a VSC.', impact: 'neutral', status: 'PROVISIONAL',
    forecast: 'Hold track position', alternative: '', evidence: ['event-1'], changedAt: '12:30',
    supportingFindingRefs: ['finding-1'], dataCoverage: { event_context: 'COMPLETE', strategy: 'PARTIAL' },
  };
  const snapshot = {
    mode: 'REPLAY', pipelineStatus: 'CONNECTED', circuitId: 'silverstone', sessionId: 'f1-2023-silverstone-race',
    sessionName: 'British Grand Prix', sessionType: 'Race', lap: 12, totalLaps: 52, status: 'RUNNING',
    elapsed: '00:12:00', activeEvent: 'VSC', dataRegime: 'PUBLIC', sourceLabel: 'Archive', lastUpdated: '12:30',
    drivers: [], assessments: [assessment], timeline: [], sectors: [], strategies: [],
  };
  const finding = {
    finding_id: 'finding-1', finding_type: 'RACE_CONTROL', agent_id: 'agent-01', interpretation: 'OBSERVED',
    assessment_status: 'OBSERVED', trigger_event_id: 'event-1', as_of_event_time: '2026-01-01T12:30:00Z', result: {},
  };
  const decisions = [16, 44].map(driver_number => ({
    driver_number, assessment_id: driver_number === 16 ? 'assessment-1' : 'assessment-2',
    status: 'PROPOSED_AWAITING_APPROVAL', option: 'PIT_NOW', hold_reasons: [],
  }));
  const record = 'a'.repeat(64);
  const run = {
    trace_id: 'trace-1', status: 'AWAITING_APPROVAL', proposal_source: 'LLM', decisions,
    rows: [{ driver_number: 16, tools: { get_integrity_verdict: { by_contract: { lap: { id: 'sia-1', state: 'HEALTHY' } } } } }],
    llm_calls: [{ node: 'consequence', record_key: record, accepted: true, rejection: null }],
  };
  const key = crypto.randomUUID();
  let submitted: unknown;
  await page.route(url => url.pathname.startsWith('/api/'), async route => {
    const req = route.request();
    const url = new URL(req.url());
    if (offline) return route.fulfill({ status: 503 });
    if (req.method() === 'GET') expect(req.headers()['x-pulse-api-key']).toBeUndefined();
    switch (url.pathname) {
      case '/api/snapshot': return route.fulfill({ json: snapshot });
      case '/api/findings/finding-1': return route.fulfill({ json: finding });
      case '/api/agents/v2/runs':
        expect(url.searchParams.get('assessment_id')).toBe('assessment-1');
        return route.fulfill({ json: [{ trace_id: run.trace_id }] });
      case '/api/agents/v2/runs/trace-1': return route.fulfill({ json: run });
      case '/api/agents/v2/runs/trace-1/decision':
        if (req.method() !== 'POST' || req.headers()['x-pulse-api-key'] !== key) return route.fulfill({ status: 401 });
        submitted = req.postDataJSON();
        return route.fulfill({ json: { ...run, status: 'DONE', decisions: decisions.map((d, i) => ({
          ...d, status: i === 0 ? 'OPERATOR_READY' : 'REJECTED_BY_OPERATOR',
        })) } });
      default: return route.fulfill({ status: 404 });
    }
  });
  await page.goto('/');
  await expect(page.getByText(/Backend offline.*Demo data/i)).toBeVisible();
  await expect(page.getByText('Leclerc has a narrow strategic opening')).toBeVisible();
  offline = false;
  await expect(page.getByText('Pit window revised')).toBeVisible();
  await expect(page.getByText(/Backend offline/i)).toHaveCount(0);
  await expect(page.getByText('Leclerc has a narrow strategic opening')).toHaveCount(0);
  await page.getByLabel('Control API key').fill(key);
  await page.getByRole('button', { name: /Why this/ }).click();
  const drawer = page.getByRole('dialog', { name: 'Pit window revised' });
  await expect(drawer.getByText('PARTIAL', { exact: true })).toBeVisible();
  await drawer.getByRole('button', { name: 'Why?' }).click();
  await expect(drawer.getByRole('link', { name: 'finding-1' })).toHaveAttribute('href', '/api/findings/finding-1');
  await drawer.getByText(/Trigger event.*event-1/i).click();
  await expect(drawer.getByText(/2026-01-01T12:30:00Z/)).toBeVisible();
  await expect(drawer.getByRole('link', { name: /SIA.*HEALTHY/ })).toHaveAttribute('href', '/api/integrity/verdicts/sia-1/explain');
  await expect(drawer.getByText('INFERRED-LLM', { exact: true })).toBeVisible();
  await expect(drawer.getByRole('link', { name: /call record/i })).toHaveAttribute('href', '/api/llm/records/' + record);
  await drawer.getByLabel('Approve #16').check();
  await expect(drawer.getByRole('button', { name: 'Submit decisions' })).toBeDisabled();
  await drawer.getByLabel('Reject #44').check();
  await drawer.getByLabel('Feedback').fill('Watch traffic');
  await drawer.getByRole('button', { name: 'Submit decisions' }).click();
  await expect(drawer.getByText(/OPERATOR_READY/)).toBeVisible();
  expect(submitted).toEqual({ approve: [16], reject: [44], feedback: 'Watch traffic' });
  await page.keyboard.press('Escape');
  await expect(drawer).toHaveCount(0);
});

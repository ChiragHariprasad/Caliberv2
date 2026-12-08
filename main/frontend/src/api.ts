import { fallbackSnapshot } from './data';
import type {
  AgentFinding,
  AgentTelemetry,
  CircuitGeometry,
  LineageTraceEvent,
  OfficialNotice,
  PipelineStatusData,
  PulseSnapshot,
  ReplayStatusData,
  SessionInfo,
  VerificationRun,
} from './types';

const API_ROOT = '/api';

async function fetchJson<T>(path: string, timeoutMs = 15000): Promise<T | null> {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
    const response = await fetch(`${API_ROOT}${path}`, {
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    if (!response.ok) return null;
    return (await response.json()) as T;
  } catch {
    return null;
  }
}

/**
 * Control routes require `X-PULSE-API-Key` when the backend enforces auth. The key comes from the
 * build env (VITE_PULSE_API_KEY) or, at runtime, localStorage['pulse_api_key']; never hard-coded.
 */
let sessionControlKey = '';

export function setControlKey(value: string) {
  sessionControlKey = value.trim();
}

export function controlHeaders(): Record<string, string> {
  const fromEnv = (import.meta as any).env?.VITE_PULSE_API_KEY as string | undefined;
  let fromStorage: string | null = null;
  try {
    fromStorage = globalThis.localStorage?.getItem('pulse_api_key') ?? null;
  } catch {
    fromStorage = null;
  }
  const key = sessionControlKey || fromStorage || fromEnv;
  return key ? { 'X-PULSE-API-Key': key } : {};
}

async function postJson<T>(path: string, body?: any, timeoutMs = 15000): Promise<T | null> {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
    const response = await fetch(`${API_ROOT}${path}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        ...controlHeaders(),
      },
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    if (!response.ok) return null;
    return (await response.json()) as T;
  } catch {
    return null;
  }
}

/** The backend and the built-in demo are mutually exclusive sources. An empty grid is valid. */
export async function loadSnapshot(): Promise<{ snapshot: PulseSnapshot; connected: boolean }> {
  const snapshot = await fetchJson<PulseSnapshot>('/snapshot');
  return snapshot && isSnapshot(snapshot)
    ? { connected: true, snapshot }
    : { connected: false, snapshot: demoSnapshot() };
}

function isSnapshot(snapshot: PulseSnapshot) {
  return typeof snapshot?.activeEvent === 'string' &&
    [snapshot.drivers, snapshot.timeline, snapshot.assessments, snapshot.strategies, snapshot.sectors].every(Array.isArray);
}

/** The built-in demo snapshot, used only when the backend is unreachable, and labelled DEMO. */
export function demoSnapshot(): PulseSnapshot {
  return { ...fallbackSnapshot, dataMode: 'DEMO', dataRegime: 'DEMO', pipelineStatus: 'FAILED' };
}

/**
 * Session Registry APIs
 */
export async function fetchSessions(): Promise<SessionInfo[]> {
  const res = await fetchJson<SessionInfo[]>('/sessions');
  return res ?? [];
}

export async function selectSession(sessionId: string): Promise<any> {
  return await postJson<any>('/sessions/select', { session_id: sessionId });
}

/**
 * Live F1 SignalR Timing APIs
 */
export async function fetchLiveStatus(): Promise<any | null> {
  return await fetchJson<any>('/live/status');
}

export async function fetchLiveState(): Promise<any | null> {
  return await fetchJson<any>('/live/state');
}

export async function startLiveStream(options?: {
  host?: string;
  protocol?: 'auto' | 'core' | 'legacy';
  include_telemetry?: boolean;
}): Promise<any | null> {
  return await postJson<any>('/live/start', options ?? {});
}

export async function stopLiveStream(): Promise<any | null> {
  return await postJson<any>('/live/stop');
}

/**
 * Backend Replay Controller APIs
 */
export async function fetchReplayStatus(): Promise<ReplayStatusData | null> {
  return await fetchJson<ReplayStatusData>('/replay/status');
}

export async function startReplay(speed?: number): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/start', speed ? { speed } : undefined);
}

export async function pauseReplay(): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/pause');
}

export async function resumeReplay(): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/resume');
}

export async function resetReplay(): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/reset');
}

export async function seekReplay(params: {
  targetLap?: number;
  targetIndex?: number;
  targetElapsedMs?: number;
}): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/seek', {
    target_lap: params.targetLap,
    target_index: params.targetIndex,
    target_elapsed_ms: params.targetElapsedMs,
  }, 120000);
}

export async function setReplaySpeed(speed: number): Promise<ReplayStatusData | null> {
  return await postJson<ReplayStatusData>('/replay/speed', { speed });
}

/**
 * Legacy compatibility replay controls
 */
export async function requestReplayControl(
  action: 'START' | 'PAUSE' | 'RESUME' | 'RESTART' | 'RESET' | 'SPEED',
  speed?: number,
): Promise<boolean> {
  if (action === 'START') {
    const res = await startReplay(speed);
    return Boolean(res);
  }
  if (action === 'PAUSE') {
    const res = await pauseReplay();
    return Boolean(res);
  }
  if (action === 'RESUME') {
    const res = await resumeReplay();
    return Boolean(res);
  }
  if (action === 'RESTART' || action === 'RESET') {
    const res = await resetReplay();
    return Boolean(res);
  }
  if (action === 'SPEED') {
    const res = await setReplaySpeed(speed ?? 1.0);
    return Boolean(res);
  }
  return false;
}

/**
 * Circuit Catalogue APIs
 */
export async function fetchCircuitsList(): Promise<any[]> {
  const res = await fetchJson<any[]>('/circuits');
  return res ?? [];
}

export async function fetchCircuit(circuitId: string): Promise<CircuitGeometry | null> {
  return await fetchJson<CircuitGeometry>(`/circuit/${circuitId}`);
}

/**
 * Driver Telemetry APIs
 */
export async function fetchDriverTelemetry(driverNumber: number): Promise<any | null> {
  return await fetchJson<any>(`/telemetry/${driverNumber}`);
}

/**
 * Race Control & Stewarding Notices
 */
export async function fetchRaceControlNotices(): Promise<OfficialNotice[]> {
  const res = await fetchJson<OfficialNotice[]>('/race-control');
  return res ?? [];
}

/**
 * Agent Operations & Transparency Metrics
 */
export async function fetchAgentsMetrics(): Promise<Record<string, AgentTelemetry>> {
  const res = await fetchJson<Record<string, AgentTelemetry>>('/agents/metrics');
  return res ?? {};
}

export async function fetchFindings(agentId?: string): Promise<AgentFinding[]> {
  const q = agentId ? `?agent_id=${encodeURIComponent(agentId)}` : '';
  const res = await fetchJson<AgentFinding[]>(`/findings${q}`);
  return res ?? [];
}

/**
 * Pipeline Lab Status & Lineage
 */
export async function fetchPipelineStatus(): Promise<PipelineStatusData | null> {
  return await fetchJson<PipelineStatusData>('/pipeline/status');
}

export async function fetchVerificationRuns(): Promise<VerificationRun[]> {
  const res = await fetchJson<VerificationRun[]>('/pipeline/verification-runs');
  return res ?? [];
}

export async function fetchVerificationRunDetail(runId: string): Promise<any | null> {
  return await fetchJson<any>(`/pipeline/verification-runs/${runId}`);
}

export async function fetchPipelineLineage(): Promise<LineageTraceEvent[]> {
  const res = await fetchJson<LineageTraceEvent[]>('/pipeline/lineage');
  return res ?? [];
}

export interface StreamCallbacks {
  onSnapshot?: (snapshot: PulseSnapshot) => void;
  onSessionUpdate?: (data: any) => void;
  onDriverUpdate?: (data: any) => void;
  onTelemetryUpdate?: (data: any) => void;
  onTrackUpdate?: (data: any) => void;
  onRaceControlUpdate?: (data: any) => void;
  onAgentStatusUpdate?: (data: any) => void;
  onAgentFindingUpdate?: (data: any) => void;
  onImpactAssessmentUpdate?: (data: any) => void;
  onReplayStatusUpdate?: (data: ReplayStatusData) => void;
  onLiveTimingUpdate?: (data: any) => void;
  onHeartbeat?: (data: any) => void;
  onConnectionChange?: (state: 'CONNECTED' | 'RECONNECTING' | 'DISCONNECTED') => void;
}

/**
 * Sets up Continuous Server-Sent Events (SSE) connection to /api/stream with typed domain dispatch.
 */
export function connectEventStream(
  callbacks: StreamCallbacks | ((snapshot: PulseSnapshot) => void),
  legacyRefresh?: () => void,
): () => void {
  const cbs: StreamCallbacks = typeof callbacks === 'function'
    ? {
        onSnapshot: callbacks,
        onSessionUpdate: legacyRefresh,
        onDriverUpdate: legacyRefresh,
        onTelemetryUpdate: legacyRefresh,
        onTrackUpdate: legacyRefresh,
        onRaceControlUpdate: legacyRefresh,
        onAgentStatusUpdate: legacyRefresh,
        onAgentFindingUpdate: legacyRefresh,
        onImpactAssessmentUpdate: legacyRefresh,
      }
    : callbacks;

  let eventSource: EventSource | null = null;
  let active = true;
  let lastEventId: string | null = null;

  const connect = () => {
    if (!active) return;
    try {
      const url = lastEventId
        ? `${API_ROOT}/stream?last_event_id=${encodeURIComponent(lastEventId)}`
        : `${API_ROOT}/stream`;
      eventSource = new EventSource(url);

      eventSource.onopen = () => {
        cbs.onConnectionChange?.('CONNECTED');
      };

      eventSource.addEventListener('snapshot', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const snap = JSON.parse(e.data) as PulseSnapshot;
          if (isSnapshot(snap)) cbs.onSnapshot?.(snap);
        } catch {
          // ignore parsing error
        }
      });

      eventSource.addEventListener('SESSION_STATE_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onSessionUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('DRIVER_STATE_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onDriverUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('TELEMETRY_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onTelemetryUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('TRACK_STATE_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onTrackUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('RACE_CONTROL_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onRaceControlUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('AGENT_STATUS_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onAgentStatusUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('AGENT_FINDING_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onAgentFindingUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('IMPACT_ASSESSMENT_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onImpactAssessmentUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('REPLAY_STATUS_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onReplayStatusUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('LIVE_TIMING_UPDATED', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onLiveTimingUpdate?.(parsed.data ?? parsed);
        } catch {}
      });

      eventSource.addEventListener('heartbeat', (e: MessageEvent) => {
        try {
          if (e.lastEventId) lastEventId = e.lastEventId;
          const parsed = JSON.parse(e.data);
          cbs.onHeartbeat?.(parsed.data ?? parsed);
        } catch {}
      });

      // Legacy events
      eventSource.addEventListener('event', () => cbs.onSessionUpdate?.({}));
      eventSource.addEventListener('finding', () => cbs.onAgentFindingUpdate?.({}));
      eventSource.addEventListener('assessment', () => cbs.onImpactAssessmentUpdate?.({}));

      eventSource.onerror = () => {
        if (!active) return;
        cbs.onConnectionChange?.('RECONNECTING');
        if (eventSource) {
          eventSource.close();
          eventSource = null;
        }
        setTimeout(connect, 2000);
      };
    } catch {
      cbs.onConnectionChange?.('DISCONNECTED');
    }
  };

  connect();

  return () => {
    active = false;
    if (eventSource) {
      eventSource.close();
      eventSource = null;
    }
  };
}

// Re-export CALIBRE & SIA Core v3 Integrity API client
export * from './api/integrity';


/**
 * "Why?" chain for one assessment: supporting findings (with their trigger events and any SIA
 * decision they carry) and the agents-v2 runs that cited it (with their LLM call records).
 */
export interface WhyFinding {
  id: string;
  type: string;
  agent: string;
  interpretation: string;
  status: string;
  triggerEventId: string | null;
  asOf: string | null;
  siaDecisionId: string | null;
  siaState: string | null;
}

interface RunDecision {
  driver_number: number;
  assessment_id: string | null;
  option: string;
  status: string;
  hold_reasons?: string[];
}

interface VerdictRef { id: string; state: string }

export interface WhyRun {
  traceId: string;
  status: string;
  proposalSource: string;
  decisions: RunDecision[];
  verdicts: VerdictRef[];
  llmCalls: { node: string; record_key: string | null; accepted: boolean; rejection: string | null }[];
}

interface RunRecord {
  trace_id: string;
  status: string;
  proposal_source?: string;
  decisions?: RunDecision[];
  rows?: { driver_number: number; tools?: { get_integrity_verdict?: { by_contract?: Record<string, VerdictRef> } } }[];
  llm_calls?: WhyRun['llmCalls'];
}

export async function submitDecisions(traceId: string, approve: number[], reject: number[], feedback: string) {
  return postJson<RunRecord>(`/agents/v2/runs/${encodeURIComponent(traceId)}/decision`, { approve, reject, feedback });
}

export async function fetchWhy(assessmentId: string, findingIds: string[]): Promise<{ findings: WhyFinding[]; runs: WhyRun[] }> {
  const raw = await Promise.all(findingIds.slice(0, 25).map((id) => fetchJson<any>(`/findings/${encodeURIComponent(id)}`)));
  const findings: WhyFinding[] = raw.filter(Boolean).map((f: any) => ({
    id: f.finding_id,
    type: f.finding_type,
    agent: f.agent_id,
    interpretation: f.interpretation,
    status: f.assessment_status,
    triggerEventId: f.trigger_event_id ?? null,
    asOf: f.as_of_event_time ?? null,
    siaDecisionId: f.result?.decision_instance_id ?? null,
    siaState: f.result?.integrity_state ?? null,
  }));
  const runList = (await fetchJson<{ trace_id: string }[]>(
    `/agents/v2/runs?assessment_id=${encodeURIComponent(assessmentId)}`
  )) ?? [];
  const runs: WhyRun[] = [];
  for (const r of runList.slice(0, 30)) {
    const full = await fetchJson<RunRecord>(`/agents/v2/runs/${encodeURIComponent(r.trace_id)}`);
    if (!full?.decisions) continue;
    const d = full.decisions.find(x => x.assessment_id === assessmentId);
    if (!d) continue;
    const row = full.rows?.find(x => x.driver_number === d.driver_number);
    runs.push({
      traceId: r.trace_id,
      status: full.status,
      proposalSource: full.proposal_source ?? 'UNKNOWN',
      decisions: full.decisions,
      verdicts: Object.values(row?.tools?.get_integrity_verdict?.by_contract ?? {}).filter(v => v.id),
      llmCalls: full.llm_calls ?? [],
    });
  }
  return { findings, runs };
}

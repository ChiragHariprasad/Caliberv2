// Race Analyst ("Ask PULSE") API client. The backend streams lifecycle/plan/tool events and delivers the answer only
// after validation, as the final `result` event.

const ROOT = '/api/analyst';

export type AnalysisMode = 'DETERMINISTIC' | 'LLM_VERIFIED' | 'DETERMINISTIC_FALLBACK';
export type Confidence = 'HIGH' | 'MEDIUM' | 'LOW' | 'INSUFFICIENT_EVIDENCE';

export interface ClaimValue { name: string; value: unknown; ref?: string | null }
export interface Claim {
  id: string;
  text: string;
  evidence_class: string;
  evidence_refs: string[];
  values: ClaimValue[];
  artifact_ids: string[];
  supports?: string[];
}
export interface Segment { text: string; claim_ids: string[]; evidence_classes: string[] }
export interface Clarification { reason: string; question: string; options: string[] }
export interface Answer {
  status: 'ANSWERED' | 'PARTIAL' | 'ABSTAIN';
  narrative: string;
  claims: Claim[];
  caveats: string[];
  unanswered: string[];
  clarification: Clarification | null;
  confidence_label: Confidence;
  analysis_mode: AnalysisMode;
  as_of: { lap: number | null; event_time: string | null; sequence: number; pinned: boolean };
  segments: Segment[];
  fallback_reason: string | null;
}
export interface Execution {
  execution_id: string;
  thread_id: string | null;
  status: string;
  lifecycle: string[];
  analysis_mode: AnalysisMode;
  intent: string | null;
  abstain_reason: string | null;
  validation_errors: string[];
  tool_call_count: number;
  answer: Answer | null;
  stale_claims?: Array<{ turn: string; claim: string; reason: string }>;
  followups?: Array<{ question: string; intent: string; why: string }>;
  model?: string;
  token_usage?: { input: number; output: number; requests: number };
  cost_usd?: number | string;
}
export interface ApiError { error: string; message: string; trace_id?: string }
export interface StreamEvent { seq: number; type: 'state' | 'plan' | 'tool'; data: any; t: number }

export const TERMINAL = new Set(['COMPLETED', 'ABSTAINED', 'FAILED', 'CANCELLED']);

async function call<T>(path: string, init?: RequestInit): Promise<T | ApiError> {
  try {
    const r = await fetch(`${ROOT}${path}`, {
      ...init,
      headers: { Accept: 'application/json', ...(init?.body ? { 'Content-Type': 'application/json' } : {}) },
    });
    const body = await r.json().catch(() => null);
    if (!r.ok) {
      return (body && body.error ? body : { error: `HTTP_${r.status}`, message: body?.detail ?? r.statusText }) as ApiError;
    }
    return body as T;
  } catch (e) {
    return { error: 'NETWORK', message: 'The PULSE backend is not reachable.' };
  }
}

export const isError = (x: unknown): x is ApiError => !!x && typeof x === 'object' && 'error' in (x as object);

export const analystHealth = () => call<{ status: string; engine: string; llm: { status: string } }>('/health');
export const createThread = () => call<{ thread_id: string; session_id: string; run_id: string }>('/threads', { method: 'POST' });
export const askQuestion = (threadId: string, question: string, asOfLap?: number | null, subject?: object | null) =>
  call<{ execution_id: string; status: string }>(`/threads/${threadId}/messages`, {
    method: 'POST',
    body: JSON.stringify({ question, ...(asOfLap ? { as_of_lap: asOfLap } : {}), ...(subject ? { subject } : {}) }),
  });
export const getExecution = (id: string) => call<Execution>(`/executions/${id}`);
export const cancelExecution = (id: string) => call<{ cancel_requested: boolean }>(`/executions/${id}/cancel`, { method: 'POST' });
export const getEvidence = (id: string, ref: string) =>
  call<{ tool_id: string; ref: Record<string, unknown> }>(`/executions/${id}/evidence/${encodeURIComponent(ref)}`);

/** Subscribe to an execution's live events; `onResult` receives the validated execution exactly once. */
export function streamExecution(id: string, onEvent: (e: StreamEvent) => void, onResult: (x: Execution) => void): () => void {
  const es = new EventSource(`${ROOT}/executions/${id}/events`);
  let done = false;
  const finish = (x: Execution) => {
    if (!done) {
      done = true;
      es.close();
      onResult(x);
    }
  };
  for (const kind of ['state', 'plan', 'tool'] as const) {
    es.addEventListener(kind, (m) => onEvent(JSON.parse((m as MessageEvent).data)));
  }
  es.addEventListener('result', (m) => finish(JSON.parse((m as MessageEvent).data)));
  es.onerror = async () => {
    // The stream closes after `result`; on any other drop, fall back to polling once the run is terminal.
    es.close();
    // A queued run may wait behind others: poll for up to 10 minutes, then give the turn a terminal state.
    for (let i = 0; i < 600 && !done; i++) {
      const x = await getExecution(id);
      if (!isError(x) && TERMINAL.has(x.status)) return finish(x);
      if (isError(x) && x.error === 'EXECUTION_NOT_FOUND') break;
      await new Promise((r) => setTimeout(r, i < 20 ? 150 : 1000));
    }
    // shortcut: a synthetic record with only the fields the turn view reads; replace if Execution grows required UI fields.
    if (!done) finish({ execution_id: id, status: 'FAILED', abstain_reason: 'STREAM_LOST', answer: null } as unknown as Execution);
  };
  return () => {
    done = true;
    es.close();
  };
}

/** Split a narrative into text and [[cN]] citation markers. */
export function splitMarkers(narrative: string): Array<{ text: string } | { claim: string }> {
  const out: Array<{ text: string } | { claim: string }> = [];
  const re = /\[\[(c\d{1,3})\]\]/g;
  let last = 0;
  for (let m = re.exec(narrative); m; m = re.exec(narrative)) {
    if (m.index > last) out.push({ text: narrative.slice(last, m.index) });
    out.push({ claim: m[1] });
    last = m.index + m[0].length;
  }
  if (last < narrative.length) out.push({ text: narrative.slice(last) });
  return out;
}

import React, { useEffect, useRef, useState } from 'react';
import {
  analystHealth,
  askQuestion,
  cancelExecution,
  createThread,
  getEvidence,
  isError,
  streamExecution,
  TERMINAL,
  type Claim,
  type Execution,
  type StreamEvent,
} from '../../api/analyst';
import type { ExplainRequest, SubjectRef } from './ExplainButton';

const EXAMPLES = [
  'Give me a race overview',
  'Compare Verstappen and Norris pace',
  'What happened with the safety car?',
  'Why is car 1\'s card provisional?',
  'What is the SIA verdict for Verstappen\'s lap times?',
];

interface Turn {
  id: string;
  question: string;
  subject?: SubjectRef;
  executionId?: string;
  events: StreamEvent[];
  execution?: Execution;
  error?: string;
}

interface ThreadState {
  key: string;
  threadId: string | null;
  title: string;
  stale?: string;
  turns: Turn[];
}

const MODE_LABEL: Record<string, string> = {
  DETERMINISTIC: 'Deterministic',
  LLM_VERIFIED: 'LLM · verified',
  DETERMINISTIC_FALLBACK: 'Deterministic fallback',
};

const CLASS_SHORT: Record<string, string> = {
  DIRECT_OBSERVATION: 'observed',
  DETERMINISTIC_CALCULATION: 'calculated',
  INTEGRITY_VERIFIED: 'SIA verified',
  INFERENCE: 'inference',
  HYPOTHESIS: 'hypothesis',
  UNCERTAIN: 'uncertain',
  UNAVAILABLE: 'unavailable',
};

const CAVEAT_TEXT: Record<string, string> = {
  UNCALIBRATED_INTERVAL: 'Pace interval is not calibrated',
  SIA_DECISION_NOT_FINAL: 'SIA decision is not final yet',
  LIVE_STATE_IS_CURRENT_NOT_PINNED: 'Live state shows the current lap, not the pinned lap',
  LATEST_SAMPLE_ONLY_NO_HISTORY: 'Only the latest sample is available (no history)',
};

/** Plain-language caveat; the machine code stays available as a tooltip. */
function caveatText(code: string): string {
  if (!/^[A-Z][A-Z0-9_]+(:.*)?$/.test(code)) return code;  // already a sentence
  const [head, tail] = code.split(':', 2);
  const base = CAVEAT_TEXT[head] ?? head.charAt(0) + head.slice(1).toLowerCase().replace(/_/g, ' ');
  return tail ? `${base} (${tail.replace(/_/g, ' ')})` : base;
}

/** strip_markers leaves "84.35 s ." where a marker was; tidy the space before punctuation for display. */
const tidy = (t: string) => t.replace(/\s+([.,;:!?])/g, '$1');

let turnSeq = 0;  // turn ids must be unique even within one millisecond
const newThread = (n: number): ThreadState => ({ key: `local-${Date.now()}-${n}`, threadId: null, title: 'New conversation', turns: [] });

/** One short line for screen readers instead of announcing every streamed update. */
function liveStatus(t: ThreadState): string {
  const last = t.turns[t.turns.length - 1];
  if (!last) return '';
  if (last.error) return `Question failed: ${last.error}`;
  return last.execution ? `Answer ${last.execution.status.toLowerCase()}` : 'Working on your question';
}

export const AskPulseView: React.FC<{ pending?: ExplainRequest | null; onPendingDone?: () => void }> = ({ pending, onPendingDone }) => {
  const [disabled, setDisabled] = useState<string | null | undefined>(undefined);  // undefined = still checking
  const [threads, setThreads] = useState<ThreadState[]>(() => [newThread(0)]);
  const [active, setActive] = useState(0);
  const [question, setQuestion] = useState('');
  const [drawer, setDrawer] = useState<{ executionId: string; claim: Claim } | null>(null);
  const stops = useRef<Array<() => void>>([]);
  const submitting = useRef(false);  // blocks a second submit before the first turn shows up in state
  const thread = threads[active];

  useEffect(() => {
    analystHealth().then((h) => setDisabled(isError(h) ? h.message : null));
    return () => stops.current.forEach((s) => s());
  }, []);

  const running = threads.some((t) => t.turns.some((x) => !x.execution && !x.error));  // submitting or executing
  const liveId = threads.flatMap((x) => x.turns).find((x) => x.executionId && !x.execution)?.executionId;  // nothing to cancel while submitting

  const patchThread = (key: string, f: (t: ThreadState) => ThreadState) => setThreads((ts) => ts.map((t) => (t.key === key ? f(t) : t)));
  const patchTurn = (key: string, id: string, f: (t: Turn) => Turn) =>
    patchThread(key, (t) => ({ ...t, turns: t.turns.map((x) => (x.id === id ? f(x) : x)) }));

  async function ask(q: string, subject?: SubjectRef) {
    const text = q.trim();
    if (!text || running || disabled || submitting.current) return;
    submitting.current = true;
    try {
      await submit(text, subject);
    } finally {
      submitting.current = false;
    }
  }

  async function submit(text: string, subject?: SubjectRef) {
    let th = thread;
    if (th.stale) {  // a stale thread needs a new conversation to proceed
      const fresh = newThread(threads.length);
      setThreads((ts) => [...ts, fresh]);
      setActive(threads.length);
      th = fresh;
    }
    const key = th.key;
    const id = `turn-${Date.now()}-${++turnSeq}`;
    patchThread(key, (t) => ({ ...t, title: t.turns.length ? t.title : text.slice(0, 48), turns: [...t.turns, { id, question: text, subject, events: [] }] }));
    setQuestion('');
    let tid = th.threadId;
    if (!tid) {
      const created = await createThread();
      if (isError(created)) return patchTurn(key, id, (x) => ({ ...x, error: created.message }));
      tid = created.thread_id;
      patchThread(key, (t) => ({ ...t, threadId: created.thread_id }));
    }
    const r = await askQuestion(tid, text, null, subject ?? null);
    if (isError(r)) {
      if (r.error === 'THREAD_STALE') patchThread(key, (t) => ({ ...t, stale: r.message }));
      return patchTurn(key, id, (x) => ({ ...x, error: r.message }));
    }
    patchTurn(key, id, (x) => ({ ...x, executionId: r.execution_id }));
    stops.current.push(
      streamExecution(
        r.execution_id,
        (e) => patchTurn(key, id, (x) => ({ ...x, events: [...x.events, e] })),
        (exec) => patchTurn(key, id, (x) => ({ ...x, execution: exec })),
      ),
    );
  }

  // "Explain this" from another view arrives as a pinned subject
  useEffect(() => {
    if (pending && !running && disabled === null) {
      ask(pending.question, pending.subject);
      onPendingDone?.();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pending, disabled, running]);  // an Explain that arrives mid-answer runs when the answer finishes

  if (disabled) {
    return (
      <section className="ask-pulse ask-pulse--disabled" aria-label="Ask PULSE">
        <h2>Ask PULSE</h2>
        <p className="ask-pulse__disabled" role="status">The Race Analyst is unavailable: {disabled}</p>
      </section>
    );
  }

  const stale = new Map<string, string>();
  thread.turns.forEach((t) => t.execution?.stale_claims?.forEach((s) => stale.set(`${s.turn}:${s.claim}`, s.reason)));

  return (
    <section className="ask-pulse ask-pulse--full" aria-label="Ask PULSE">
      <nav className="ask-threads" aria-label="Conversations">
        <button type="button" className="ask-threads__new" onClick={() => { setThreads((ts) => [...ts, newThread(ts.length)]); setActive(threads.length); }}>
          + New conversation
        </button>
        <ul>
          {threads.map((t, i) => (
            <li key={t.key}>
              <button type="button" className={`ask-threads__item ${i === active ? 'is-active' : ''}`} aria-current={i === active} onClick={() => setActive(i)}>
                <span>{t.title}</span>
                <small>{t.turns.length} turn{t.turns.length === 1 ? '' : 's'}{t.stale ? ' · stale' : ''}</small>
              </button>
            </li>
          ))}
        </ul>
      </nav>

      <div className="ask-pulse__main">
        {thread.stale && (
          <p className="ask-stale" role="status">
            <span className="ask-badge ask-badge--stale">STALE</span> {thread.stale} Your next question starts a new conversation.
          </p>
        )}
        <p className="sr-only" role="status">{liveStatus(thread)}</p>
        <div className="ask-pulse__thread">
          {thread.turns.length === 0 && (
            <div className="ask-pulse__empty">
              <h2>Ask PULSE about this race</h2>
              <p>Answers come only from PULSE and SIA evidence. Every factual sentence links to its source.</p>
              <div className="ask-pulse__chips">
                {EXAMPLES.map((e) => (
                  <button key={e} type="button" className="ask-pulse__chip" onClick={() => ask(e)}>{e}</button>
                ))}
              </div>
            </div>
          )}
          {thread.turns.map((t) => (
            <TurnView
              key={t.id}
              turn={t}
              stale={stale}
              onAsk={(q) => ask(q)}
              onCite={(claim) => t.executionId && setDrawer({ executionId: t.executionId, claim })}
            />
          ))}
        </div>

        <form className="ask-pulse__composer" onSubmit={(e) => { e.preventDefault(); ask(question); }}>
          <label htmlFor="ask-pulse-input" className="sr-only">Question about the race</label>
          <input
            id="ask-pulse-input"
            value={question}
            maxLength={1000}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about pace, stints, pit windows, race control or integrity…"
            autoComplete="off"
          />
          {running ? (
            <button type="button" className="ask-pulse__cancel" disabled={!liveId} onClick={() => liveId && cancelExecution(liveId)}>
              Cancel
            </button>
          ) : (
            <button type="submit" disabled={!question.trim()}>Ask</button>
          )}
        </form>
      </div>

      {drawer && <EvidencePanel executionId={drawer.executionId} claim={drawer.claim} onClose={() => setDrawer(null)} />}
    </section>
  );
};

const TurnView: React.FC<{ turn: Turn; stale: Map<string, string>; onAsk: (q: string) => void; onCite: (c: Claim) => void }> = ({
  turn, stale, onAsk, onCite,
}) => {
  const exec = turn.execution;
  const a = exec?.answer;
  const states = turn.events.filter((e) => e.type === 'state').map((e) => String(e.data));
  const plan = turn.events.find((e) => e.type === 'plan')?.data as { steps?: Array<{ step_id: string; tool_id: string; depends_on: string[] }> } | undefined;
  const tools = turn.events.filter((e) => e.type === 'tool').map((e) => e.data as { tool_id: string; ok: boolean; latency_ms?: number; error_code?: string; cached?: boolean });
  const claims = new Map((a?.claims ?? []).map((c) => [c.id, c]));
  const current = exec ? exec.status : states[states.length - 1] ?? 'RECEIVED';
  const valued = (a?.claims ?? []).filter((c) => c.values.length > 0);
  return (
    <article className="ask-turn" data-status={exec?.status ?? 'RUNNING'}>
      <p className="ask-turn__question">
        {turn.question}
        {turn.subject && <span className="ask-badge ask-badge--pin" title="Pinned subject from Explain">pinned: {turn.subject.kind.replace('_', ' ')}</span>}
      </p>

      <details className="ask-trace" open={!exec}>
        <summary>Plan and tool trace · <span className="ask-trace__state">{current}</span></summary>
        <ol className="ask-turn__steps" aria-label="Lifecycle">
          {states.map((s, i) => <li key={`s${i}`} className="ask-turn__state">{s}</li>)}
        </ol>
        {plan?.steps && (
          <ol className="ask-trace__plan" aria-label="Plan">
            {plan.steps.map((s) => (
              <li key={s.step_id}><code>{s.step_id}</code> {s.tool_id}{s.depends_on?.length ? ` ← ${s.depends_on.join(', ')}` : ''}</li>
            ))}
          </ol>
        )}
        <ul className="ask-trace__tools" aria-label="Tool calls">
          {tools.map((x, i) => (
            <li key={`t${i}`} className={`ask-turn__tool ${x.ok ? '' : 'is-failed'}`}>
              {x.tool_id}{x.cached ? ' (cached)' : ''}{x.ok ? '' : ` (failed: ${x.error_code ?? 'error'})`}
              {x.latency_ms != null && <small> {Math.round(x.latency_ms)} ms</small>}
            </li>
          ))}
        </ul>
      </details>

      {turn.error && <p className="ask-turn__error" role="alert">{turn.error}</p>}
      {exec && !a && <p className="ask-turn__error">{exec.status}: {exec.abstain_reason ?? 'no answer'}</p>}
      {exec?.stale_claims && exec.stale_claims.length > 0 && (
        <p className="ask-stale" role="note">
          <span className="ask-badge ask-badge--stale">STALE</span> {exec.stale_claims.length} claim{exec.stale_claims.length === 1 ? '' : 's'} from earlier
          answers no longer match the evidence and were not reused.
        </p>
      )}
      {a && (
        <div className="ask-turn__answer">
          <div className="ask-turn__badges">
            <span className={`ask-badge ask-badge--mode-${a.analysis_mode.toLowerCase()}`} title="Analysis mode">{MODE_LABEL[a.analysis_mode] ?? a.analysis_mode}</span>
            {a.fallback_reason && <span className="ask-badge" title="Why the deterministic engine answered">reason: {a.fallback_reason}</span>}
            <span className={`ask-badge ask-badge--conf-${a.confidence_label.toLowerCase()}`} title="Confidence (rule-based)">Confidence: {a.confidence_label.replace('_', ' ').toLowerCase()}</span>
            {a.as_of?.lap != null && <span className="ask-badge" title="Evidence cut-off">{a.as_of.pinned ? 'As of' : 'Live at'} lap {a.as_of.lap}</span>}
          </div>
          <p className="ask-turn__narrative">
            {a.segments.map((seg, i) => (
              <span key={i} className="ask-seg">
                {tidy(seg.text)}
                {seg.evidence_classes.map((c) => (
                  <span key={c} className={`ask-class ask-class--${c.toLowerCase()}`} title={c.replace(/_/g, ' ').toLowerCase()}>{CLASS_SHORT[c] ?? c}</span>
                ))}
                {seg.claim_ids.map((cid) => {
                  const staleReason = exec ? stale.get(`${exec.execution_id}:${cid}`) : undefined;
                  return (
                    <button
                      key={cid}
                      type="button"
                      className={`ask-cite ${staleReason ? 'is-stale' : ''}`}
                      aria-label={`Evidence for claim ${cid}${staleReason ? ' (stale)' : ''}`}
                      title={staleReason ? `Stale: ${staleReason}` : undefined}
                      onClick={() => { const c = claims.get(cid); if (c) onCite(c); }}
                    >{cid.slice(1)}</button>
                  );
                })}{' '}
              </span>
            ))}
          </p>
          {valued.length > 0 && (
            <table className="ask-table" aria-label="Values behind this answer">
              <thead><tr><th scope="col">Claim</th><th scope="col">Field</th><th scope="col">Value</th></tr></thead>
              <tbody>
                {valued.flatMap((c) => c.values.map((v, j) => (
                  <tr key={`${c.id}-${j}`}><td>{j === 0 ? c.id : ''}</td><td><code>{v.name}</code></td><td>{String(v.value)}</td></tr>
                )))}
              </tbody>
            </table>
          )}
          {a.unanswered.length > 0 && <ul className="ask-turn__unanswered" aria-label="Not answered">{a.unanswered.map((u) => <li key={u}>{u}</li>)}</ul>}
          {a.caveats.length > 0 && <ul className="ask-turn__caveats" aria-label="Caveats">{a.caveats.map((c) => <li key={c} title={c}>{caveatText(c)}</li>)}</ul>}
          {a.clarification && (
            <div className="ask-pulse__chips" aria-label="Clarification">
              <span>{a.clarification.question}</span>
              {a.clarification.options.map((o) => <button key={o} type="button" className="ask-pulse__chip" onClick={() => onAsk(o)}>{o}</button>)}
            </div>
          )}
        </div>
      )}
      {exec?.followups && exec.followups.length > 0 && (
        <div className="ask-pulse__chips ask-followups" aria-label="Suggested next questions">
          {exec.followups.map((f) => (
            <button key={f.question} type="button" className="ask-pulse__chip" title={f.why} onClick={() => onAsk(f.question)}>{f.question}</button>
          ))}
        </div>
      )}
      {!exec && !turn.error && <p className="ask-turn__pending">Working… {TERMINAL.has(current) ? '' : current}</p>}
    </article>
  );
};

const EvidencePanel: React.FC<{ executionId: string; claim: Claim; onClose: () => void }> = ({ executionId, claim, onClose }) => {
  const [refs, setRefs] = useState<Record<string, Record<string, unknown> | string>>({});
  const closeRef = useRef<HTMLButtonElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {  // once per opening: focus Close, Escape closes, focus returns to the citation that opened it
    const opener = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && close.current();
    window.addEventListener('keydown', onKey);
    return () => {
      window.removeEventListener('keydown', onKey);
      if (opener?.isConnected) opener.focus();
    };
  }, []);
  useEffect(() => {
    let live = true;
    claim.evidence_refs.forEach(async (r) => {
      const x = await getEvidence(executionId, r);
      if (live) setRefs((m) => ({ ...m, [r]: isError(x) ? x.message : x.ref }));
    });
    return () => { live = false; };
  }, [executionId, claim]);
  return (
    <aside className="ask-evidence" role="dialog" aria-modal="false" aria-label={`Evidence for ${claim.id}`}>
      <header>
        <h3>Evidence · {claim.id}</h3>
        <button ref={closeRef} type="button" onClick={onClose} aria-label="Close evidence">×</button>
      </header>
      <p className="ask-evidence__claim">{claim.text}</p>
      <p><span className={`ask-class ask-class--${claim.evidence_class.toLowerCase()}`}>{claim.evidence_class.replace(/_/g, ' ').toLowerCase()}</span></p>
      {claim.values.length > 0 && (
        <dl className="ask-evidence__values">
          {claim.values.map((v) => <React.Fragment key={v.name}><dt>{v.name}</dt><dd>{String(v.value)}</dd></React.Fragment>)}
        </dl>
      )}
      {claim.evidence_refs.map((r) => {
        const ref = refs[r];
        return (
          <div key={r} className="ask-evidence__ref">
            <code>{r}</code>
            {typeof ref === 'string' && <p>{ref}</p>}
            {ref && typeof ref === 'object' && (
              <>
                <dl>
                  {['kind', 'source', 'driver_number', 'lap', 'sia_status', 'recorded_at', 'content_hash'].map((k) =>
                    ref[k] != null ? <React.Fragment key={k}><dt>{k}</dt><dd>{String(ref[k])}</dd></React.Fragment> : null)}
                  {ref.provenance != null && <><dt>provenance</dt><dd>{Object.entries(ref.provenance as object).map(([k, v]) => `${k}: ${v}`).join(' · ')}</dd></>}
                </dl>
                <EvidenceLinks target={ref} onNavigate={onClose} />
              </>
            )}
          </div>
        );
      })}
    </aside>
  );
};

/** From a ref to the existing authoritative views: the SIA decision, the assessment cards, the replay audit. */
const EvidenceLinks: React.FC<{ target: Record<string, unknown>; onNavigate: () => void }> = ({ target, onNavigate }) => {
  const go = (view: string, detail: Record<string, unknown>) => {
    onNavigate();
    window.dispatchEvent(new CustomEvent('pulse:navigate', { detail: { view, ...detail } }));
  };
  return (
    <p className="ask-evidence__links">
      {target.decision_id != null && <button type="button" onClick={() => go('INTEGRITY_BOARD', { decisionId: target.decision_id })}>Open SIA decision</button>}
      {target.kind === 'assessment' && <button type="button" onClick={() => go('TRACKSIDE', {})}>Open assessment cards</button>}
      {target.kind === 'finding' && <button type="button" onClick={() => go('REPLAY_AUDIT', {})}>Open replay audit</button>}
    </p>
  );
};

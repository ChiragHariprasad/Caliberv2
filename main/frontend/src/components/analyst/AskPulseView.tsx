import React, { useEffect, useRef, useState } from 'react';
import {
  analystHealth,
  askQuestion,
  cancelExecution,
  createThread,
  getEvidence,
  isError,
  splitMarkers,
  streamExecution,
  TERMINAL,
  type Claim,
  type Execution,
  type StreamEvent,
} from '../../api/analyst';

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
  executionId?: string;
  events: StreamEvent[];
  execution?: Execution;
  error?: string;
}

const MODE_LABEL: Record<string, string> = {
  DETERMINISTIC: 'Deterministic',
  LLM_VERIFIED: 'LLM · verified',
  DETERMINISTIC_FALLBACK: 'Deterministic fallback',
};

export const AskPulseView: React.FC = () => {
  const [disabled, setDisabled] = useState<string | null>(null);
  const [threadId, setThreadId] = useState<string | null>(null);
  const [question, setQuestion] = useState('');
  const [turns, setTurns] = useState<Turn[]>([]);
  const [drawer, setDrawer] = useState<{ executionId: string; claim: Claim } | null>(null);
  const stops = useRef<Array<() => void>>([]);

  useEffect(() => {
    analystHealth().then((h) => setDisabled(isError(h) ? h.message : null));
    return () => stops.current.forEach((s) => s());
  }, []);

  const update = (id: string, patch: (t: Turn) => Turn) => setTurns((ts) => ts.map((t) => (t.id === id ? patch(t) : t)));
  const running = turns.some((t) => t.executionId && !t.execution && !t.error);

  async function ask(q: string) {
    const text = q.trim();
    if (!text || running) return;
    const id = `turn-${Date.now()}`;
    setTurns((ts) => [...ts, { id, question: text, events: [] }]);
    setQuestion('');
    let tid = threadId;
    if (!tid) {
      const t = await createThread();
      if (isError(t)) return update(id, (x) => ({ ...x, error: t.message }));
      tid = t.thread_id;
      setThreadId(tid);
    }
    const r = await askQuestion(tid, text);
    if (isError(r)) {
      if (r.error === 'THREAD_STALE') setThreadId(null);
      return update(id, (x) => ({ ...x, error: r.message }));
    }
    update(id, (x) => ({ ...x, executionId: r.execution_id }));
    stops.current.push(
      streamExecution(
        r.execution_id,
        (e) => update(id, (x) => ({ ...x, events: [...x.events, e] })),
        (exec) => update(id, (x) => ({ ...x, execution: exec })),
      ),
    );
  }

  if (disabled) {
    return (
      <section className="ask-pulse ask-pulse--disabled" aria-label="Ask PULSE">
        <h2>Ask PULSE</h2>
        <p className="ask-pulse__disabled" role="status">The Race Analyst is unavailable: {disabled}</p>
      </section>
    );
  }

  return (
    <section className="ask-pulse" aria-label="Ask PULSE">
      <div className="ask-pulse__thread" aria-live="polite">
        {turns.length === 0 && (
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
        {turns.map((t) => (
          <TurnView key={t.id} turn={t} onAsk={ask} onCite={(claim) => t.executionId && setDrawer({ executionId: t.executionId, claim })} />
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
          <button type="button" className="ask-pulse__cancel" onClick={() => {
            const live = turns.find((t) => t.executionId && !t.execution);
            if (live?.executionId) cancelExecution(live.executionId);
          }}>Cancel</button>
        ) : (
          <button type="submit" disabled={!question.trim()}>Ask</button>
        )}
      </form>

      {drawer && <EvidencePanel executionId={drawer.executionId} claim={drawer.claim} onClose={() => setDrawer(null)} />}
    </section>
  );
};

const TurnView: React.FC<{ turn: Turn; onAsk: (q: string) => void; onCite: (c: Claim) => void }> = ({ turn, onAsk, onCite }) => {
  const exec = turn.execution;
  const a = exec?.answer;
  const states = turn.events.filter((e) => e.type === 'state').map((e) => String(e.data));
  const tools = turn.events.filter((e) => e.type === 'tool').map((e) => e.data as { tool_id: string; ok: boolean; latency_ms?: number });
  const claims = new Map((a?.claims ?? []).map((c) => [c.id, c]));
  return (
    <article className="ask-turn" data-status={exec?.status ?? 'RUNNING'}>
      <p className="ask-turn__question">{turn.question}</p>
      <ol className="ask-turn__steps" aria-label="Execution steps">
        {states.map((s, i) => <li key={`s${i}`} className="ask-turn__state">{s}</li>)}
        {tools.map((x, i) => (
          <li key={`t${i}`} className={`ask-turn__tool ${x.ok ? '' : 'is-failed'}`}>{x.tool_id}{x.ok ? '' : ' (failed)'}</li>
        ))}
      </ol>
      {turn.error && <p className="ask-turn__error" role="alert">{turn.error}</p>}
      {exec && !a && <p className="ask-turn__error">{exec.status}: {exec.abstain_reason ?? 'no answer'}</p>}
      {a && (
        <div className="ask-turn__answer">
          <div className="ask-turn__badges">
            <span className={`ask-badge ask-badge--mode-${a.analysis_mode.toLowerCase()}`} title="Analysis mode">{MODE_LABEL[a.analysis_mode] ?? a.analysis_mode}</span>
            <span className={`ask-badge ask-badge--conf-${a.confidence_label.toLowerCase()}`} title="Confidence (rule-based)">Confidence: {a.confidence_label.replace('_', ' ').toLowerCase()}</span>
            {a.as_of?.lap != null && <span className="ask-badge" title="Evidence cut-off">{a.as_of.pinned ? 'As of' : 'Live at'} lap {a.as_of.lap}</span>}
          </div>
          <p className="ask-turn__narrative">
            {splitMarkers(a.narrative).map((p, i) =>
              'text' in p ? <React.Fragment key={i}>{p.text}</React.Fragment> : (
                <button
                  key={i}
                  type="button"
                  className="ask-cite"
                  aria-label={`Evidence for claim ${p.claim}`}
                  onClick={() => { const c = claims.get(p.claim); if (c) onCite(c); }}
                >{p.claim.slice(1)}</button>
              ),
            )}
          </p>
          {a.unanswered.length > 0 && <ul className="ask-turn__unanswered">{a.unanswered.map((u) => <li key={u}>{u}</li>)}</ul>}
          {a.caveats.length > 0 && <ul className="ask-turn__caveats" aria-label="Caveats">{a.caveats.map((c) => <li key={c}>{c}</li>)}</ul>}
          {a.clarification && (
            <div className="ask-pulse__chips" aria-label="Clarification">
              <span>{a.clarification.question}</span>
              {a.clarification.options.map((o) => <button key={o} type="button" className="ask-pulse__chip" onClick={() => onAsk(o)}>{o}</button>)}
            </div>
          )}
        </div>
      )}
      {!exec && !turn.error && <p className="ask-turn__pending">Working… {TERMINAL.has(states[states.length - 1] ?? '') ? '' : states[states.length - 1] ?? ''}</p>}
    </article>
  );
};

const EvidencePanel: React.FC<{ executionId: string; claim: Claim; onClose: () => void }> = ({ executionId, claim, onClose }) => {
  const [refs, setRefs] = useState<Record<string, Record<string, unknown> | string>>({});
  useEffect(() => {
    let live = true;
    claim.evidence_refs.forEach(async (r) => {
      const x = await getEvidence(executionId, r);
      if (live) setRefs((m) => ({ ...m, [r]: isError(x) ? x.message : x.ref }));
    });
    return () => { live = false; };
  }, [executionId, claim]);
  return (
    <aside className="ask-evidence" role="dialog" aria-label={`Evidence for ${claim.id}`}>
      <header>
        <h3>Evidence · {claim.id}</h3>
        <button type="button" onClick={onClose} aria-label="Close evidence">×</button>
      </header>
      <p className="ask-evidence__claim">{claim.text}</p>
      <p><span className="ask-badge">{claim.evidence_class.replace(/_/g, ' ').toLowerCase()}</span></p>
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
              <dl>
                {['kind', 'source', 'driver_number', 'lap', 'sia_status', 'recorded_at', 'content_hash'].map((k) =>
                  ref[k] != null ? <React.Fragment key={k}><dt>{k}</dt><dd>{String(ref[k])}</dd></React.Fragment> : null)}
                {ref.provenance != null && <><dt>provenance</dt><dd>{Object.entries(ref.provenance as object).map(([k, v]) => `${k}: ${v}`).join(' · ')}</dd></>}
              </dl>
            )}
          </div>
        );
      })}
    </aside>
  );
};

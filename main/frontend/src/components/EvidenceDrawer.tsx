import { useEffect, useState } from 'react';
import { fetchWhy, type WhyFinding, type WhyRun } from '../api';
import type { Assessment, Driver } from '../types';
import { CloseIcon } from './icons';

interface EvidenceDrawerProps {
  assessment: Assessment | null;
  driver?: Driver;
  onClose: () => void;
}

/** OBSERVED / DERIVED / SIMULATED / INFERRED / PREDICTED, plus INFERRED-LLM for agent-v2 output. */
export function ProvenanceBadge({ kind }: { kind: string }) {
  const k = (kind || 'UNKNOWN').toUpperCase();
  const tone =
    k === 'OBSERVED' ? 'prov-observed' : k === 'SIMULATED' ? 'prov-simulated' : k.startsWith('INFERRED') || k === 'PREDICTED' ? 'prov-inferred' : 'prov-derived';
  return (
    <span className={`provenance-badge ${tone}`} title={`Provenance: ${k}`}>
      {k}
    </span>
  );
}

const DOMAINS: [string, string][] = [
  ['event_context', 'Race control'],
  ['track_state', 'Track state'],
  ['vehicle_response', 'Vehicle response'],
  ['strategy', 'Tyre strategy'],
];

export function EvidenceDrawer({ assessment, driver, onClose }: EvidenceDrawerProps) {
  const [why, setWhy] = useState<{ findings: WhyFinding[]; runs: WhyRun[] } | null>(null);
  const [whyOpen, setWhyOpen] = useState(false);

  useEffect(() => {
    setWhy(null);
    setWhyOpen(false);
  }, [assessment?.id]);

  if (!assessment) return null;

  const team = driver?.team ?? 'Team unknown';
  const driverName = driver?.name ?? `Driver #${assessment.driverNumber}`;
  const coverage = assessment.dataCoverage;

  const openWhy = async () => {
    setWhyOpen(true);
    if (!why) setWhy(await fetchWhy(assessment.id, assessment.supportingFindingRefs ?? []));
  };

  return (
    <div className="evidence-drawer-overlay" onClick={onClose} role="dialog" aria-modal="true">
      <div className="evidence-drawer" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header">
          <div>
            <span className="drawer-eyebrow">Assessment · deterministic fusion (agent 05)</span>
            <h2 className="drawer-title">{assessment.title}</h2>
            <div className="drawer-driver-tag">
              <span>{driverName}</span>
              <span className="dot-sep">•</span>
              <span>{team}</span>
              <span className="dot-sep">•</span>
              <span className="drawer-version-tag">Revision {assessment.version ?? 'unknown'}</span>
              <span className="dot-sep">•</span>
              <span className="drawer-version-tag">{assessment.status}</span>
            </div>
          </div>
          <button type="button" className="drawer-close-btn" onClick={onClose} aria-label="Close drawer">
            <CloseIcon size={16} />
          </button>
        </div>

        <div className="drawer-body">
          <div className="drawer-section">
            <h4 className="section-title">Rationale</h4>
            <p className="section-text">{assessment.narrative}</p>
          </div>

          <div className="drawer-section drawer-forecast-box">
            <div className="forecast-item">
              <span className="item-label">Forecast</span>
              <span className="item-value">{assessment.forecast}</span>
            </div>
            {assessment.alternative && (
              <div className="forecast-item">
                <span className="item-label">Alternative</span>
                <span className="item-value alternative-text">{assessment.alternative}</span>
              </div>
            )}
          </div>

          <div className="drawer-section">
            <h4 className="section-title">Calibration</h4>
            <div className="confidence-meter-card">
              <div className="meter-left">
                <span className="meter-score">{assessment.calibrationStatus ?? 'UNKNOWN'}</span>
                <span className="meter-sub">
                  {assessment.conflicts && assessment.conflicts.length > 0
                    ? `Conflicts: ${assessment.conflicts.join(', ')}`
                    : 'No conflicts recorded'}
                </span>
              </div>
              <div className="meter-right">
                <span className="provenance-pill">Deterministic operator</span>
                <span className="provenance-sub">No LLM decides an assessment's status</span>
              </div>
            </div>
          </div>

          <div className="drawer-section">
            <h4 className="section-title">Data coverage (from the backend)</h4>
            {coverage ? (
              <div className="coverage-matrix-grid">
                {DOMAINS.map(([key, label]) => {
                  const state = coverage[key] ?? 'UNKNOWN';
                  return (
                    <div key={key} className={`coverage-cell ${state === 'COMPLETE' ? 'cell-complete' : 'cell-missing'}`}>
                      <span className="cell-name">{label}</span>
                      <span className="cell-state">{state}</span>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="section-text">Coverage not reported for this assessment.</p>
            )}
          </div>

          <div className="drawer-section">
            <h4 className="section-title">Evidence</h4>
            <ul className="evidence-list">
              {assessment.evidence.map((ref) => (
                <li key={ref} className="evidence-item">
                  <span className="evidence-hash-icon">#</span>
                  <code>{ref}</code>
                </li>
              ))}
            </ul>
          </div>

          <div className="drawer-section">
            <button type="button" className="why-button" onClick={openWhy} aria-expanded={whyOpen}>
              Why?
            </button>
            {whyOpen && (
              <div className="why-panel" data-testid="why-panel">
                {!why && <p className="section-text">Loading the evidence chain…</p>}
                {why && (
                  <ol className="why-chain">
                    <li>
                      Assessment <a href={`/api/assessments/${encodeURIComponent(assessment.id)}`} target="_blank" rel="noreferrer"><code>{assessment.id}</code></a>
                    </li>
                    {why.findings.map((f) => (
                      <li key={f.id}>
                        <ProvenanceBadge kind={f.interpretation} /> {f.type} by {f.agent} ({f.status}){' '}
                        <a href={`/api/findings/${encodeURIComponent(f.id)}`} target="_blank" rel="noreferrer"><code>{f.id}</code></a>
                        {f.triggerEventId && <> · trigger event <code>{f.triggerEventId}</code></>}
                        {f.siaDecisionId && (
                          <>
                            {' '}· SIA {f.siaState}{' '}
                            <a href={`/api/integrity/verdicts/${encodeURIComponent(f.siaDecisionId)}/explain`} target="_blank" rel="noreferrer">explain</a>
                          </>
                        )}
                      </li>
                    ))}
                    {why.runs.map((r) => (
                      <li key={r.traceId}>
                        <ProvenanceBadge kind={r.proposalSource.startsWith('LLM') ? 'INFERRED-LLM' : 'DERIVED'} /> agents run{' '}
                        <a href={`/api/agents/v2/runs/${encodeURIComponent(r.traceId)}`} target="_blank" rel="noreferrer"><code>{r.traceId}</code></a>
                        {r.decision && <> · {r.decision.option} → {r.decision.status}{r.decision.hold_reasons.length ? ` (${r.decision.hold_reasons.join(', ')})` : ''}</>}
                        <ul>
                          {r.llmCalls.filter((c) => c.record_key).map((c) => (
                            <li key={`${c.node}-${c.record_key}`}>
                              LLM {c.node}: {c.accepted ? 'accepted' : `rejected (${c.rejection})`}{' '}
                              <a href={`/api/llm/records/${c.record_key}`} target="_blank" rel="noreferrer">record</a>
                            </li>
                          ))}
                        </ul>
                      </li>
                    ))}
                    {why.findings.length === 0 && why.runs.length === 0 && <li>No supporting findings are still held by the backend.</li>}
                  </ol>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

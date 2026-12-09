import React from 'react';

/** The typed pin the backend accepts as `subject` (SubjectRef). */
export interface SubjectRef {
  kind: 'assessment' | 'integrity_cell' | 'stint' | 'lap' | 'driver' | 'finding' | 'race_control_event';
  driver?: number;
  lap?: number;
  stint?: number;
  contract_id?: string;
  decision_id?: string;
  ref_id?: string;
}

export interface ExplainRequest { subject: SubjectRef; question: string }

export const EXPLAIN_EVENT = 'ask-pulse:explain';

const CONTRACT_WORDS: Record<string, string> = { lap_time: 'lap times', sector_time: 'sector times', driver_position: 'positions', pit_speed: 'pit speed' };
const SAFE_ID = /^[A-Za-z0-9_@|.:-]{1,160}$/;

/** Subject + question for an SIA decision cell (integrity matrix, inspector, logic lab). */
export function integrityExplain(v: { decision_instance_id?: string; contract?: { id?: string }; scope?: Record<string, unknown> } | null | undefined): ExplainRequest | null {
  if (!v) return null;
  const raw = v.scope?.driver_id ?? v.scope?.driver;
  const driver = typeof raw === 'number' ? raw : typeof raw === 'string' && /^\d+$/.test(raw) ? Number(raw) : undefined;
  const contract = v.contract?.id && /^[a-z_]+$/.test(v.contract.id) ? v.contract.id : undefined;
  const what = contract ? CONTRACT_WORDS[contract] ?? contract.replace(/_/g, ' ') : 'data';
  return {
    subject: { kind: 'integrity_cell', driver, contract_id: contract, decision_id: v.decision_instance_id && SAFE_ID.test(v.decision_instance_id) ? v.decision_instance_id : undefined },
    question: driver ? `What is the SIA verdict for car ${driver}'s ${what}?` : `What is the SIA verdict for the ${what}?`,
  };
}

/** "Explain this": open Ask PULSE with a pinned subject, so the question needs no guessing. */
export function explain(req: ExplainRequest): void {
  window.dispatchEvent(new CustomEvent<ExplainRequest>(EXPLAIN_EVENT, { detail: req }));
}

export const ExplainButton: React.FC<ExplainRequest & { label?: string }> = ({ subject, question, label = 'Explain' }) => (
  <button
    type="button"
    className="ask-explain"
    aria-label={`Explain in Ask PULSE: ${question}`}
    title={question}
    onClick={(e) => { e.stopPropagation(); explain({ subject, question }); }}
  >
    {label}
  </button>
);

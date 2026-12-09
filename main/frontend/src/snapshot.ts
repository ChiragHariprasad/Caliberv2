import type { Assessment, PulseSnapshot } from './types';

/** Raw Assessment as published by the backend (pulse.contracts.Assessment, JSON). */
export interface RawAssessment {
  assessment_id: string;
  assessment_version?: number;
  subject?: { driver_number?: number | null };
  status?: string;
  impact?: {
    summary?: string;
    inferred_effects?: string[];
    alternatives?: string[];
    forecast?: { position_delta_range?: [number, number] | null };
  };
  uncertainty?: {
    calibration_status?: string;
    confidence_score?: number | null;
    confidence_basis?: string;
    evidence_coverage?: number | null;
    integrity_reasons?: string[];
    conflicts?: string[];
  };
  data_coverage?: Record<string, string>;
  supporting_finding_refs?: string[];
  evidence_refs?: string[];
  supersedes_assessment_id?: string | null;
  trigger?: { type?: string };
}

function forecastText(rng: unknown): string {
  if (!Array.isArray(rng) || rng.length < 2) return 'Awaiting gap convergence';
  const lo = Number(rng[0]);
  const hi = Number(rng[1]);
  if (lo === 0 && hi === 0) return 'Hold track position (0 net delta)';
  const s = (n: number) => `${n >= 0 ? '+' : ''}${n}`;
  return lo === hi ? `Projected net delta: ${s(lo)} pos` : `Projected net delta: ${s(lo)} to ${s(hi)} pos`;
}

/** Backend assessment -> UI assessment. Coverage and evidence come from the backend, never assumed. */
export function formatAssessment(a: RawAssessment): Assessment {
  const summary = String(a.impact?.summary || '');
  const lower = summary.toLowerCase();
  const conflicts = a.uncertainty?.conflicts ?? [];
  const rng = a.impact?.forecast?.position_delta_range;
  const lo = Array.isArray(rng) ? Number(rng[0]) : 0;
  const hi = Array.isArray(rng) ? Number(rng[1]) : 0;
  const impact: Assessment['impact'] =
    lower.includes('congestion') || lower.includes('loss') || lower.includes('risk') || lower.includes('penalt') || lo < 0 || conflicts.length > 0
      ? 'negative'
      : hi > 0 || lower.includes('gain') || lower.includes('opportunity') || lower.includes('clear')
        ? 'positive'
        : 'neutral';
  return {
    id: a.assessment_id,
    version: a.assessment_version,
    driverNumber: a.subject?.driver_number || 0,
    title: summary || 'Assessment',
    narrative: a.impact?.inferred_effects?.[0] || summary,
    driverRadio: null,
    impact,
    status: (a.status || 'PROVISIONAL') as Assessment['status'],
    confidence: a.uncertainty?.confidence_score ?? null,
    confidenceBasis: a.uncertainty?.confidence_basis,
    evidenceCoverage: a.uncertainty?.evidence_coverage ?? null,
    integrityReasons: a.uncertainty?.integrity_reasons,
    calibrationStatus: a.uncertainty?.calibration_status || 'UNCALIBRATED',
    forecast: forecastText(rng),
    alternative: a.impact?.alternatives?.[0] || '',
    evidence: a.evidence_refs || [],
    supersedesId: a.supersedes_assessment_id ?? null,
    changedAt: 'just now',
    dataCoverage: a.data_coverage,
    supportingFindingRefs: a.supporting_finding_refs ?? [],
    conflicts,
  };
}

/** Match StateStore.latest_assessments, which keeps one current assessment per driver. */
export function applyAssessment(prev: PulseSnapshot, raw: RawAssessment): PulseSnapshot {
  if (!raw?.assessment_id || !raw.subject?.driver_number || prev.dataMode === 'DEMO') return prev;
  if (prev.assessments.some(a => a.id === raw.assessment_id || a.supersedesId === raw.assessment_id)) return prev;
  const formatted = formatAssessment(raw);
  return {
    ...prev,
    assessments: [formatted, ...prev.assessments.filter(a => a.driverNumber !== formatted.driverNumber)],
    lastUpdated: 'live',
  };
}

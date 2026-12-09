import React, { useMemo, useState } from 'react';
import { ExplainButton } from '../analyst/ExplainButton';
import { startLiveStream, stopLiveStream } from '../../api';
import { FlagIcon, PlayIcon, PauseIcon, ShieldIcon, ZapIcon } from '../icons';

interface SectorCell {
  value: string;
  overallFastest: boolean;
  personalFastest: boolean;
  segments: number[];
}

interface StintBadge {
  compound: string;
  short: string;
  totalLaps?: number;
}

export interface LiveTimingRow {
  number: number;
  tla: string;
  fullName: string;
  teamName: string;
  teamColor: string;
  position: number;
  gap: string;
  interval: string;
  catching: boolean;
  lastLap: string;
  lastLapOverallFastest: boolean;
  lastLapPersonalFastest: boolean;
  bestLap: string;
  sectors: SectorCell[];
  stints: StintBadge[];
  tyre: string;
  tyreAge: number;
  pits: number;
  laps?: number;
  speeds: Record<string, string>;
  inPit: boolean;
  pitOut: boolean;
  retired: boolean;
  stopped: boolean;
}

export interface LiveTimingViewProps {
  liveState: any | null;
  onRefresh?: () => Promise<void>;
  onSelectDriver?: (driverNumber: number) => void;
  onInspectDriver?: (driverNumber: number) => void;
}

const SEG_COLORS: Record<number, string> = {
  2048: '#f5c518',
  2049: '#2ecc71',
  2051: '#b86bff',
  2064: '#4da3ff',
};

const TYRE_COLORS: Record<string, string> = {
  S: '#ff4d4d',
  M: '#f5c518',
  H: '#cfd3d8',
  I: '#2ecc71',
  W: '#4da3ff',
};

const TRACK_LABELS: Record<string, [string, string]> = {
  '1': ['All Clear', 'green'],
  '2': ['Yellow Flag', 'amber'],
  '4': ['Safety Car', 'amber'],
  '5': ['Red Flag', 'red'],
  '6': ['VSC Deployed', 'amber'],
  '7': ['VSC Ending', 'amber'],
};

function parseSeconds(val?: string): number {
  if (!val) return 1e9;
  const parts = String(val).split(':').map(Number);
  const v = parts.length > 1 ? parts[0] * 60 + parts[1] : parts[0];
  return Number.isFinite(v) ? v : 1e9;
}

export const LiveTimingView: React.FC<LiveTimingViewProps> = ({
  liveState,
  onRefresh,
  onSelectDriver,
  onInspectDriver,
}) => {
  const [busy, setBusy] = useState(false);

  const st = liveState?.status || {};
  const isRunning = Boolean(st.running);
  const rows: LiveTimingRow[] = useMemo(() => liveState?.timingRows || [], [liveState]);
  const sessionInfo = liveState?.sessionInfo || {};
  const meeting = sessionInfo?.Meeting || {};
  const sessionStatus = liveState?.sessionStatus?.Status || st.sessionStatus || 'IDLE';
  const tsObj = liveState?.trackStatus || {};
  const tsInfo = TRACK_LABELS[String(tsObj?.Status || '')] || [tsObj?.Message || '--', 'dim'];
  const lapObj = liveState?.lapCount || {};
  const wx = liveState?.weather || {};
  const rcMsgs: any[] = liveState?.raceControl || [];
  const rawStreams: Record<string, any> = liveState?.rawStreams || {};
  const bestOverall = useMemo(
    () => Math.min(...rows.map((r) => parseSeconds(r.bestLap))),
    [rows],
  );

  const handleToggleLive = async () => {
    setBusy(true);
    try {
      if (isRunning) {
        await stopLiveStream();
      } else {
        await startLiveStream({ protocol: 'auto', include_telemetry: false });
      }
      if (onRefresh) await onRefresh();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="live-timing-view-container">
      {/* Live SignalR Control & Metadata Strip */}
      <section className="panel live-control-banner">
        <div className="live-control-banner__left">
          <div className="live-title-row">
            <ZapIcon size={16} className="nav-icon" />
            <h2>
              {meeting.OfficialName || meeting.Name || 'Live F1 Public SignalR Feed'}
              {sessionInfo.Name ? ` - ${sessionInfo.Name}` : ''}
            </h2>
          </div>
          <div className="live-meta-pills">
            <span className={`live-pill live-pill--${st.status === 'STREAMING' ? 'green' : isRunning ? 'amber' : 'dim'}`}>
              SIGNALR: {st.status || 'IDLE'} {st.protocol ? `(${st.protocol})` : ''}
            </span>
            <span className="live-pill">
              SESSION: {sessionStatus}
            </span>
            <span className={`live-pill live-pill--${tsInfo[1]}`}>
              TRACK: {tsInfo[0]}
            </span>
            <span className="live-pill">
              LAP {lapObj.CurrentLap ?? st.currentLap ?? '--'}{lapObj.TotalLaps || st.totalLaps ? ` / ${lapObj.TotalLaps ?? st.totalLaps}` : ''}
            </span>
            {wx.AirTemp != null && (
              <span className="live-pill live-pill--dim">
                Air {wx.AirTemp} C | Track {wx.TrackTemp} C | Hum {wx.Humidity}% | {wx.Rainfall === '1' || wx.Rainfall === 1 ? 'RAIN' : 'Dry'}
              </span>
            )}
          </div>
        </div>

        <div className="live-control-banner__right">
          <div className="live-telemetry-counters">
            <span>Frames: <strong>{st.framesReceived ?? 0}</strong></span>
            <span>PULSE Envelopes: <strong>{st.envelopesEmitted ?? 0}</strong></span>
            <span>Age: <strong>{st.lastFrameAgeSec != null ? `${st.lastFrameAgeSec}s` : '--'}</strong></span>
          </div>
          <button
            type="button"
            className={`control-btn ${isRunning ? 'pause-btn' : 'play-btn'}`}
            disabled={busy}
            onClick={handleToggleLive}
          >
            {isRunning ? <PauseIcon size={14} /> : <PlayIcon size={14} />}
            <span>{busy ? 'Working...' : isRunning ? 'Disconnect Live Feed' : 'Connect Live F1 Feed'}</span>
          </button>
        </div>
      </section>

      {/* Main Live Timing Tower (merged from f1_ui.py) */}
      <section className="panel live-tower-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Real-Time Formula 1 Public Streams + SIA & Multi-Agent Analysis</p>
            <h3>Live Timing Tower, Mini-Sectors & Stints</h3>
          </div>
          <span className="subtle-chip">
            <ShieldIcon size={12} /> F1_LIVE_TIMING -&gt; Kafka / Flink / 6 Agents
          </span>
        </div>

        <div className="live-table-wrap">
          <table className="live-timing-table">
            <thead>
              <tr>
                <th className="num">Pos</th>
                <th>Driver</th>
                <th className="num">Gap</th>
                <th className="num">Int</th>
                <th className="num">Last</th>
                <th className="num">Best</th>
                <th className="num">S1</th>
                <th className="num">S2</th>
                <th className="num">S3</th>
                <th>Mini-Sectors</th>
                <th>Tyres</th>
                <th className="num">Pits</th>
                <th className="num">Laps</th>
                <th>Speeds</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {rows.length === 0 ? (
                <tr>
                  <td colSpan={15} className="live-empty-cell">
                    {isRunning
                      ? 'Connected to SignalR. Waiting for TimingData snapshot...'
                      : 'Live feed disconnected. Click "Connect Live F1 Feed" above or select "Live F1 Timing" in the top session selector.'}
                  </td>
                </tr>
              ) : (
                rows.map((r) => {
                  const speedText = ['I1', 'I2', 'FL', 'ST']
                    .filter((k) => r.speeds?.[k])
                    .map((k) => `${k} ${r.speeds[k]}`)
                    .join(' / ');
                  const flags = [
                    r.retired ? 'OUT' : '',
                    r.inPit ? 'PIT' : '',
                    r.pitOut ? 'PIT OUT' : '',
                    r.stopped ? 'STOP' : '',
                  ].filter(Boolean).join(' ');
                  const isOverallBest = r.bestLap && parseSeconds(r.bestLap) === bestOverall;

                  return (
                    <tr
                      key={r.number}
                      className="live-timing-row"
                      onClick={() => onSelectDriver?.(r.number)}
                      onDoubleClick={() => onInspectDriver?.(r.number)}
                      title={`${r.fullName} (${r.teamName}) - Click to focus driver, double-click for telemetry modal`}
                    >
                      <td className="num pos-col">{r.position}</td>
                      <td className="drv-col" style={{ borderLeft: `3px solid ${r.teamColor}` }}>
                        <strong>{r.tla}</strong> <span className="dim">#{r.number}</span>
                      </td>
                      <td className="num">{r.gap}</td>
                      <td className={`num ${r.catching ? 'amber' : ''}`}>{r.interval}</td>
                      <td className={`num ${r.lastLapOverallFastest ? 'purple' : r.lastLapPersonalFastest ? 'green' : ''}`}>
                        {r.lastLap || '--'}
                      </td>
                      <td className={`num ${isOverallBest ? 'purple' : ''}`}>{r.bestLap || '--'}</td>
                      {[0, 1, 2].map((idx) => {
                        const sec = r.sectors?.[idx];
                        const cls = sec?.overallFastest ? 'purple' : sec?.personalFastest ? 'green' : '';
                        return (
                          <td key={idx} className={`num ${cls}`}>
                            {sec?.value || '--'}
                          </td>
                        );
                      })}
                      <td>
                        <span className="mini-sectors-wrap">
                          {[0, 1, 2].map((idx) => (
                            <span key={idx} className="mini-sec-group">
                              {(r.sectors?.[idx]?.segments || []).map((code, sidx) => (
                                <i
                                  key={sidx}
                                  className="mini-sec-bar"
                                  style={{ background: SEG_COLORS[code] || '#2a2f36' }}
                                />
                              ))}
                            </span>
                          ))}
                        </span>
                      </td>
                      <td>
                        <span className="tyre-stints-wrap">
                          {r.stints.map((s, sidx) => (
                            <span
                              key={sidx}
                              className="tyre-tag"
                              style={{ color: TYRE_COLORS[s.short] || '#9aa4b2' }}
                              title={s.compound}
                            >
                              {s.short}
                              {sidx === r.stints.length - 1 && s.totalLaps != null ? <small>{s.totalLaps}</small> : null}
                            </span>
                          ))}
                          {r.stints.length > 0 && (
                            <ExplainButton subject={{ kind: 'stint', driver: r.number, stint: Math.min(10, r.stints.length) }}
                              question={`How are car ${r.number}'s tyres degrading?`} label="?" />
                          )}
                        </span>
                      </td>
                      <td className="num">{r.pits}</td>
                      <td className="num">{r.laps ?? '--'}</td>
                      <td className="dim speeds-col">{speedText || '--'}</td>
                      <td className={r.retired || r.stopped ? 'red' : r.inPit || r.pitOut ? 'blue' : ''}>
                        {flags}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Race Control & Raw SignalR Stream Inspector */}
      <div className="grid-two-columns">
        <section className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">FIA Live Control Stream</p>
              <h3>Race Control Messages ({rcMsgs.length})</h3>
            </div>
            <FlagIcon size={14} />
          </div>
          <div className="live-rc-list">
            {rcMsgs.length === 0 ? (
              <p className="dim">No race control messages buffered yet.</p>
            ) : (
              rcMsgs.map((msg, idx) => (
                <div key={idx} className="live-rc-item">
                  <span className="dim">
                    {msg.Utc ? String(msg.Utc).slice(11, 19) : ''}
                    {msg.Lap != null ? ` L${msg.Lap}` : ''}
                  </span>{' '}
                  <strong>[{msg.Flag || msg.Category || 'NOTICE'}]</strong> {msg.Message}
                </div>
              ))
            )}
          </div>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">SignalR Merged Protocol State</p>
              <h3>Raw Live Streams ({Object.keys(rawStreams).length})</h3>
            </div>
          </div>
          <div className="live-raw-streams">
            {Object.keys(rawStreams).length === 0 ? (
              <p className="dim">Awaiting SignalR stream snapshot...</p>
            ) : (
              Object.keys(rawStreams).sort().map((key) => (
                <details key={key} className="live-raw-details">
                  <summary>{key}</summary>
                  <pre>{JSON.stringify(rawStreams[key], null, 2)}</pre>
                </details>
              ))
            )}
          </div>
        </section>
      </div>
    </div>
  );
};

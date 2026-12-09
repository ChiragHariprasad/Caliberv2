import type { RaceEvent } from '../types';
import { ExplainButton } from './analyst/ExplainButton';

interface PulseTimelineProps {
  events: RaceEvent[];
}

export function PulseTimeline({ events }: PulseTimelineProps) {
  return (
    <section className="panel timeline-panel" aria-labelledby="timeline-title">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">The race story</p>
          <h2 id="timeline-title">What changed, in order</h2>
        </div>
        <span className="subtle-chip">Event time</span>
      </div>
      <div className="timeline-list">
        {events.map((event, idx) => (
          <article key={event.id ? `${event.id}-${idx}` : `timeline-${idx}`} className={`timeline-item timeline-item--${event.type} ${event.active ? 'timeline-item--active' : ''}`}>
            <time>{event.time}</time>
            <span className="timeline-node" aria-hidden="true" />
            <div>
              <div className="timeline-title-row"><h3>{event.title}</h3>{event.active && <span>active now</span>}
                <ExplainButton
                  subject={{ kind: 'race_control_event' }}
                  question={/safety car|vsc|virtual/i.test(`${event.title} ${event.detail}`) ? 'What happened with the safety car?' : 'Show race control flags'}
                />
              </div>
              <p>{event.detail}</p>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

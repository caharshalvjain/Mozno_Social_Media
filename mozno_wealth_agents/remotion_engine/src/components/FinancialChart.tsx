import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface ChartProps {
  type: 'line' | 'bar' | 'metric_counter';
  title: string;
  subtitle?: string;
  data: { label: string; value: number }[];
  highlightColor?: string;
}

export const FinancialChart: React.FC<ChartProps> = ({
  type,
  title,
  subtitle,
  data,
  highlightColor = '#C5A059',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entrance = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  const maxValue = Math.max(...data.map((d) => d.value), 100);
  const translateYVal = (1 - entrance) * 50;

  return (
    <div
      style={{
        transform: 'scale(' + entrance + ') translateY(' + translateYVal + 'px)',
        opacity: entrance,
        backgroundColor: 'rgba(10, 22, 40, 0.92)',
        border: '2px solid rgba(197, 160, 89, 0.45)',
        borderRadius: 24,
        padding: 32,
        width: 880,
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.75)',
        backdropFilter: 'blur(16px)',
        fontFamily: 'Inter, sans-serif',
        color: '#F5F0E8',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 20 }}>
        <div>
          <span style={{ fontSize: 16, letterSpacing: 2, color: highlightColor, textTransform: 'uppercase', fontWeight: 700 }}>
            MARKET INTELLIGENCE
          </span>
          <h2 style={{ fontSize: 32, margin: '4px 0 0 0', fontFamily: 'Playfair Display, serif', color: '#FFFFFF' }}>
            {title}
          </h2>
          {subtitle && <p style={{ fontSize: 18, color: '#A0AAB8', margin: '4px 0 0 0' }}>{subtitle}</p>}
        </div>
      </div>

      {type === 'bar' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16, marginTop: 16 }}>
          {data.map((item, idx) => {
            const barProgress = spring({
              frame: frame - idx * 6,
              fps,
              config: { damping: 15, stiffness: 100 },
            });
            const widthPct = Math.min(100, Math.max(8, (item.value / maxValue) * 100));
            const barWidth = widthPct * barProgress;

            return (
              <div key={item.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 18, marginBottom: 6 }}>
                  <span style={{ fontWeight: 600 }}>{item.label}</span>
                  <span style={{ color: highlightColor, fontWeight: 700 }}>
                    {Math.round(interpolate(barProgress, [0, 1], [0, item.value]))}%
                  </span>
                </div>
                <div style={{ width: '100%', height: 18, backgroundColor: 'rgba(255, 255, 255, 0.08)', borderRadius: 9, overflow: 'hidden' }}>
                  <div
                    style={{
                      height: '100%',
                      width: barWidth + '%',
                      background: idx === 0 ? highlightColor : 'linear-gradient(90deg, #C5A059 0%, #E6CA85 100%)',
                      borderRadius: 9,
                      boxShadow: '0 0 15px rgba(197, 160, 89, 0.4)',
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}

      {type === 'metric_counter' && (
        <div style={{ display: 'flex', justifyContent: 'space-around', alignItems: 'center', marginTop: 24 }}>
          {data.map((item, idx) => {
            const counterSpring = spring({
              frame: frame - idx * 8,
              fps,
              config: { damping: 18, stiffness: 90 },
            });
            const displayVal = (interpolate(counterSpring, [0, 1], [0, item.value])).toFixed(1);

            return (
              <div key={item.label} style={{ textAlign: 'center' }}>
                <div style={{ fontSize: 52, fontWeight: 800, color: highlightColor, fontFamily: 'Playfair Display, serif' }}>
                  {displayVal}%
                </div>
                <div style={{ fontSize: 18, color: '#CBD5E1', textTransform: 'uppercase', letterSpacing: 1 }}>
                  {item.label}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

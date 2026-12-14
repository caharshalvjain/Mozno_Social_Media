import React from 'react';
import { Composition, Sequence } from 'remotion';
import { FinancialChart } from './components/FinancialChart';
import { KineticText } from './components/KineticText';
import { SEBIFooter } from './components/SEBIFooter';

export const MoznoMainVideo: React.FC = () => {
  return (
    <div
      style={{
        width: 1080,
        height: 1920,
        backgroundColor: '#0A1628',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Background Radial Glow */}
      <div
        style={{
          position: 'absolute',
          top: '25%',
          left: '10%',
          width: 860,
          height: 860,
          background: 'radial-gradient(circle, rgba(197,160,89,0.15) 0%, rgba(10,22,40,0) 70%)',
          borderRadius: '50%',
          filter: 'blur(60px)',
          zIndex: 1,
        }}
      />

      {/* Brand Watermark / Header */}
      <div
        style={{
          position: 'absolute',
          top: 60,
          left: 60,
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          zIndex: 50,
        }}
      >
        <span
          style={{
            fontFamily: 'Playfair Display, serif',
            fontSize: 28,
            fontWeight: 700,
            color: '#C5A059',
            letterSpacing: 2,
          }}
        >
          MOZNO WEALTH
        </span>
      </div>

      {/* Scene 1: Kinetic Hook */}
      <Sequence from={0} durationInFrames={90}>
        <div style={{ position: 'absolute', top: '35%', width: '100%', textAlign: 'center', zIndex: 20 }}>
          <KineticText words={['THE', 'HIDDEN', 'TAX', 'SHOCK']} activeWordIndex={2} />
        </div>
      </Sequence>

      {/* Scene 2: Interactive Financial Chart */}
      <Sequence from={90} durationInFrames={150}>
        <div style={{ position: 'absolute', top: '30%', left: 100, zIndex: 20 }}>
          <FinancialChart
            type="bar"
            title="LTCG Tax Increase Breakdown"
            subtitle="Impact on High-Net-Worth Portfolios"
            data={[
              { label: 'New Rate (2024-25)', value: 12.5 },
              { label: 'Previous Rate', value: 10.0 },
              { label: 'Effective Net Surcharge', value: 14.8 },
            ]}
          />
        </div>
      </Sequence>

      {/* Scene 3: Metric Stat Comparison */}
      <Sequence from={240} durationInFrames={120}>
        <div style={{ position: 'absolute', top: '35%', left: 100, zIndex: 20 }}>
          <FinancialChart
            type="metric_counter"
            title="Portfolio Erosion Velocity"
            data={[
              { label: 'Short Term Impact', value: 20.0 },
              { label: 'Long Term Alpha', value: 8.5 },
            ]}
          />
        </div>
      </Sequence>

      {/* Persistent SEBI Compliant Footer */}
      <SEBIFooter />
    </div>
  );
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MoznoVideo"
      component={MoznoMainVideo}
      durationInFrames={360}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};

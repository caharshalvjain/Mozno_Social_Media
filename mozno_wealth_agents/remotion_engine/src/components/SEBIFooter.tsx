import React from 'react';

export const SEBIFooter: React.FC = () => {
  return (
    <div
      style={{
        position: 'absolute',
        bottom: 40,
        left: '5%',
        width: '90%',
        textAlign: 'center',
        backgroundColor: 'rgba(10, 22, 40, 0.75)',
        border: '1px solid rgba(197, 160, 89, 0.3)',
        borderRadius: 12,
        padding: '10px 16px',
        color: '#A0AAB8',
        fontSize: 14,
        fontFamily: 'Inter, sans-serif',
        backdropFilter: 'blur(8px)',
        zIndex: 100,
      }}
    >
      <strong>SEBI Disclaimer:</strong> Investments in securities are subject to market risks. Read all scheme-related documents carefully. Registration granted by SEBI does not guarantee performance.
    </div>
  );
};

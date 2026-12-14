import React from 'react';

export interface KineticTextProps {
  words: string[];
  activeWordIndex?: number;
  highlightColor?: string;
}

export const KineticText: React.FC<KineticTextProps> = ({
  words,
  activeWordIndex = 0,
  highlightColor = '#FFC107',
}) => {
  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        gap: 12,
        maxWidth: 900,
        margin: '0 auto',
        fontFamily: 'Inter, sans-serif',
      }}
    >
      {words.map((word, idx) => {
        const isActive = idx === activeWordIndex;
        const scale = isActive ? 1.12 : 1.0;
        const color = isActive ? highlightColor : '#FFFFFF';
        const shadow = isActive ? '0 0 20px rgba(255, 193, 7, 0.8)' : '0 4px 10px rgba(0,0,0,0.8)';

        return (
          <span
            key={'word-' + idx}
            style={{
              fontSize: 44,
              fontWeight: 800,
              textTransform: 'uppercase',
              color: color,
              textShadow: shadow,
              transform: 'scale(' + scale + ')',
              transition: 'transform 0.1s ease, color 0.1s ease',
              display: 'inline-block',
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};

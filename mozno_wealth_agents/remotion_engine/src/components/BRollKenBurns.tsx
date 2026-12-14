import React from 'react';
import { Img, interpolate, useCurrentFrame } from 'remotion';

export interface BRollProps {
  src: string;
  durationInFrames: number;
}

export const BRollKenBurns: React.FC<BRollProps> = ({ src, durationInFrames }) => {
  const frame = useCurrentFrame();

  const scale = interpolate(frame, [0, durationInFrames], [1.0, 1.15], {
    extrapolateRight: 'clamp',
  });

  const translateY = interpolate(frame, [0, durationInFrames], [0, -20], {
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        overflow: 'hidden',
        zIndex: 5,
        borderRadius: 24,
      }}
    >
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: 'scale(' + scale + ') translateY(' + translateY + 'px)',
        }}
      />
    </div>
  );
};

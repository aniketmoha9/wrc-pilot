import React from 'react';

interface DrivingStyleMetrics {
  aggressiveness: number;
  precision: number;
  consistency: number;
  adaptability: number;
  smoothness: number;
}

interface DrivingStyleRadarProps {
  metrics: DrivingStyleMetrics;
  selectedStage?: boolean;
  overall?: boolean;
}

export const DrivingStyleRadar: React.FC<DrivingStyleRadarProps> = ({
  metrics,
  selectedStage = false,
  overall = true
}) => {
  // Calculate pentagon points based on metrics
  const calculatePoint = (value: number, index: number) => {
    const angle = (Math.PI * 2 * index) / 5 - Math.PI / 2;
    const radius = value * 40; // Scale factor for the pentagon size
    return {
      x: 50 + radius * Math.cos(angle),
      y: 50 + radius * Math.sin(angle)
    };
  };

  const metricsArray = [
    metrics.aggressiveness,
    metrics.precision,
    metrics.consistency,
    metrics.adaptability,
    metrics.smoothness
  ];

  const points = metricsArray.map((value, index) => calculatePoint(value, index));
  const pathData = `M ${points.map(p => `${p.x},${p.y}`).join(' L ')} Z`;

  return (
    <svg viewBox="0 0 100 100" className="w-full h-full">
      {/* Background pentagon grid */}
      {[0.2, 0.4, 0.6, 0.8, 1].map((scale, i) => {
        const gridPoints = Array(5).fill(0).map((_, index) => calculatePoint(scale, index));
        const gridPath = `M ${gridPoints.map(p => `${p.x},${p.y}`).join(' L ')} Z`;
        return (
          <path
            key={i}
            d={gridPath}
            fill="none"
            stroke="rgba(128,128,128,0.2)"
            strokeWidth="0.5"
          />
        );
      })}

      {/* Axis lines */}
      {Array(5).fill(0).map((_, i) => {
        const point = calculatePoint(1, i);
        return (
          <line
            key={i}
            x1="50"
            y1="50"
            x2={point.x}
            y2={point.y}
            stroke="rgba(128,128,128,0.2)"
            strokeWidth="0.5"
          />
        );
      })}

      {/* Metrics pentagon */}
      <path
        d={pathData}
        fill={selectedStage ? 'rgba(255,0,0,0.2)' : 'rgba(0,0,255,0.2)'}
        stroke={selectedStage ? 'red' : 'blue'}
        strokeWidth="1"
      />

      {/* Labels */}
      <text x="50" y="10" textAnchor="middle" fontSize="4">Aggressiveness</text>
      <text x="85" y="35" textAnchor="start" fontSize="4">Precision</text>
      <text x="75" y="80" textAnchor="end" fontSize="4">Consistency</text>
      <text x="25" y="80" textAnchor="start" fontSize="4">Adaptability</text>
      <text x="15" y="35" textAnchor="end" fontSize="4">Smoothness</text>

      {/* Legend */}
      <g transform="translate(5,90)">
        {overall && (
          <>
            <circle cx="5" cy="0" r="2" fill="blue" />
            <text x="10" y="1" fontSize="3">Overall</text>
          </>
        )}
        {selectedStage && (
          <>
            <circle cx="25" cy="0" r="2" fill="red" />
            <text x="30" y="1" fontSize="3">Selected Stage</text>
          </>
        )}
      </g>
    </svg>
  );
};

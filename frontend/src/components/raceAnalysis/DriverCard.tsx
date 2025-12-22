import React from 'react';
import { Tile } from '@carbon/react';

interface DriverStats {
  totalTime?: string;
  avgSpeed?: string;
  maxSpeed?: string;
  distance?: string;
  recoveryTime?: string;
}

interface DriverInfo {
  name: string;
  nationality: string;
  birthYear: string;
  team: string;
  teamSince: string;
  imageUrl: string;
  stats?: DriverStats;
  podiums?: string[];
}

interface DrivingStyleMetrics {
  aggressiveness: number;
  precision: number;
  consistency: number;
  adaptability: number;
  smoothness: number;
}

interface DriverCardProps {
  driver: DriverInfo;
  drivingStyle?: DrivingStyleMetrics;
  insight?: string;
  onMoreInfoClick?: () => void;
}

export const DriverCard: React.FC<DriverCardProps> = ({
  driver,
  drivingStyle,
  insight,
  onMoreInfoClick
}) => {
  return (
    <Tile className="p-4 h-full">
      <div className="flex items-start gap-4">
        <div className="w-16 h-16 rounded-full overflow-hidden">
          <img 
            src={driver.imageUrl} 
            alt={driver.name} 
            className="w-full h-full object-cover"
          />
        </div>
        <div>
          <h3 className="text-xl font-bold text-blue-500">{driver.name}</h3>
          <p className="text-sm">
            {driver.nationality}, {driver.birthYear}
          </p>
          <p className="text-sm">
            {driver.team} since {driver.teamSince}
          </p>
        </div>
      </div>

      {driver.podiums && driver.podiums.length > 0 && (
        <div className="mt-4">
          <h4 className="font-semibold mb-2">Podiums</h4>
          <div className="text-sm">
            {driver.podiums.map((podium, index) => (
              <div key={index}>{podium}</div>
            ))}
          </div>
        </div>
      )}

      {driver.stats && (
        <div className="mt-4 grid grid-cols-2 gap-4">
          {driver.stats.totalTime && (
            <div>
              <div className="text-sm text-gray-600">Total time</div>
              <div className="font-mono">{driver.stats.totalTime}</div>
            </div>
          )}
          {driver.stats.avgSpeed && (
            <div>
              <div className="text-sm text-gray-600">Avg. Speed</div>
              <div className="font-mono">{driver.stats.avgSpeed}</div>
            </div>
          )}
          {driver.stats.maxSpeed && (
            <div>
              <div className="text-sm text-gray-600">Max. Speed</div>
              <div className="font-mono">{driver.stats.maxSpeed}</div>
            </div>
          )}
          {driver.stats.distance && (
            <div>
              <div className="text-sm text-gray-600">Distance</div>
              <div className="font-mono">{driver.stats.distance}</div>
            </div>
          )}
          {driver.stats.recoveryTime && (
            <div>
              <div className="text-sm text-gray-600">Recovery time</div>
              <div className="font-mono">{driver.stats.recoveryTime}</div>
            </div>
          )}
        </div>
      )}

      {drivingStyle && (
        <div className="mt-6">
          <h4 className="font-semibold mb-2">Driving Style</h4>
          <div className="relative h-48">
            {/* Placeholder for DrivingStyleRadar component */}
            <div className="absolute inset-0 flex items-center justify-center text-sm text-gray-500">
              Driving style radar chart will be rendered here
            </div>
          </div>
        </div>
      )}

      {insight && (
        <div className="mt-4 p-4 bg-blue-50 rounded-lg">
          <h4 className="font-semibold mb-2">Driver's Insight</h4>
          <p className="text-sm">{insight}</p>
        </div>
      )}

      {onMoreInfoClick && (
        <button
          onClick={onMoreInfoClick}
          className="mt-4 text-blue-600 text-sm hover:underline"
        >
          More about this driver →
        </button>
      )}
    </Tile>
  );
};

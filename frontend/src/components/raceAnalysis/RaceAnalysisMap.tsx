import React from 'react';
import { Tile } from '@carbon/react';
import { ZoomIn, ZoomOut, Maximize } from '@carbon/icons-react';

interface MapControls {
  onZoomIn?: () => void;
  onZoomOut?: () => void;
  onFullscreen?: () => void;
}

interface RaceAnalysisMapProps extends MapControls {
  mapUrl?: string;
  chartData?: {
    time: string;
    value: number;
  }[];
}

export const RaceAnalysisMap: React.FC<RaceAnalysisMapProps> = ({
  mapUrl,
  chartData,
  onZoomIn,
  onZoomOut,
  onFullscreen
}) => {
  return (
    <Tile className="p-0 h-full flex flex-col">
      <div className="relative flex-grow">
        {/* Map Container */}
        <div className="absolute inset-0">
          {mapUrl ? (
            <img 
              src={mapUrl} 
              alt="Race route map" 
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full bg-gray-100 flex items-center justify-center text-gray-500">
              Map loading...
            </div>
          )}
        </div>

        {/* Map Controls */}
        <div className="absolute right-4 top-4 flex flex-col gap-2">
          <button
            onClick={onZoomIn}
            className="p-2 bg-ui-background text-white rounded hover:bg-ui-background-hover"
            aria-label="Zoom in"
          >
            <ZoomIn size={20} />
          </button>
          <button
            onClick={onZoomOut}
            className="p-2 bg-ui-background text-white rounded hover:bg-ui-background-hover"
            aria-label="Zoom out"
          >
            <ZoomOut size={20} />
          </button>
          <button
            onClick={onFullscreen}
            className="p-2 bg-ui-background text-white rounded hover:bg-ui-background-hover"
            aria-label="Fullscreen"
          >
            <Maximize size={20} />
          </button>
        </div>
      </div>

      {/* Chart Section */}
      {chartData && (
        <div className="h-32 mt-4 px-4">
          <div className="w-full h-full bg-gray-50 rounded">
            {/* Placeholder for actual chart implementation */}
            <div className="w-full h-full flex items-center justify-center text-sm text-gray-500">
              Performance chart will be rendered here
            </div>
          </div>
        </div>
      )}
    </Tile>
  );
};

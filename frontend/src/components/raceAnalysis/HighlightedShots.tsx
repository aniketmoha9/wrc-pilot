import React from 'react';
import { Tile } from '@carbon/react';
import { PlayFilledAlt } from '@carbon/icons-react';

interface VideoShot {
  id: string;
  title: string;
  thumbnail?: string;
  duration?: string;
  type: 'Official WRC' | 'Fan';
  sponsor?: string;
}

interface HighlightedShotsProps {
  shots: VideoShot[];
  onPlayVideo?: (videoId: string) => void;
}

export const HighlightedShots: React.FC<HighlightedShotsProps> = ({
  shots,
  onPlayVideo
}) => {
  return (
    <Tile className="p-4">
      <h3 className="text-lg font-semibold mb-4">Highlighted shots</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {shots.map((shot) => (
          <div 
            key={shot.id}
            className="relative group cursor-pointer"
            onClick={() => onPlayVideo?.(shot.id)}
          >
            {shot.thumbnail ? (
              <img
                src={shot.thumbnail}
                alt={shot.title}
                className="w-full h-32 object-cover rounded"
              />
            ) : (
              <div className="w-full h-32 bg-gray-800 rounded flex items-center justify-center">
                <PlayFilledAlt size={32} className="text-white" />
              </div>
            )}
            
            {/* Play button overlay */}
            <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
              <div className="bg-black bg-opacity-50 rounded-full p-3">
                <PlayFilledAlt size={24} className="text-white" />
              </div>
            </div>

            {/* Video info */}
            <div className="mt-2">
              <div className="text-sm font-medium">{shot.title}</div>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-xs px-2 py-1 bg-gray-100 rounded">
                  {shot.type}
                </span>
                {shot.sponsor && (
                  <span className="text-xs text-gray-600">
                    Sponsored by {shot.sponsor}
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </Tile>
  );
};

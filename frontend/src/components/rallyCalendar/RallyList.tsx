import { useEffect, useRef, useState } from 'react';
import { RallyCard } from './RallyCard';
import { Rally, TabFilter } from './types';

interface RallyListProps {
  rallies: Rally[];
  activeFilter: TabFilter;
  onRallyClick?: (rally: Rally) => void;
  onRallyExpand?: (rally: Rally) => void;
  onBookTickets?: (rally: Rally) => void;
  onWatchLive?: (rally: Rally) => void;
}

export function RallyList({
  rallies,
  activeFilter,
  onRallyClick,
  onRallyExpand,
  onBookTickets,
  onWatchLive
}: RallyListProps) {
  const upcomingRallyRef = useRef<HTMLDivElement>(null);
  const [expandedRallies, setExpandedRallies] = useState<Set<string>>(new Set());

  const handleRallyExpand = (rally: Rally) => {
    setExpandedRallies(prev => {
      const newSet = new Set(prev);
      if (newSet.has(rally.id)) {
        newSet.delete(rally.id);
      } else {
        newSet.add(rally.id);
      }
      return newSet;
    });

    // Call the original expand handler if provided
    if (onRallyExpand) {
      onRallyExpand(rally);
    }
  };

  const filterRallies = (rallies: Rally[], filter: TabFilter): Rally[] => {
    if (filter === 'all') return rallies;
    return rallies.filter(rally => rally.status === filter);
  };

  const filteredRallies = filterRallies(rallies, activeFilter);

  // Auto-scroll to upcoming events when "All" tab is selected
  useEffect(() => {
    if (activeFilter === 'all' && upcomingRallyRef.current) {
      const firstUpcomingRally = rallies.find(rally => rally.status === 'upcoming');
      if (firstUpcomingRally) {
        setTimeout(() => {
          const element = upcomingRallyRef.current;
          if (element) {
            // Scroll with offset to show the badge - more offset for mobile headers
            const yOffset = -120; // Extra offset to account for headers and badge
            const y = element.getBoundingClientRect().top + window.pageYOffset + yOffset;
            window.scrollTo({ top: y, behavior: 'smooth' });
          }
        }, 300); // Small delay to ensure rendering is complete
      }
    }
  }, [activeFilter, rallies]);

  if (filteredRallies.length === 0) {
    return (
      <div className="text-center py-12 opacity-70">
        <p>No rallies found for the selected filter.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {filteredRallies.map((rally, index) => {
        // Add ref to the first upcoming rally for auto-scroll
        const isFirstUpcoming = activeFilter === 'all' && 
          rally.status === 'upcoming' && 
          index === rallies.findIndex(r => r.status === 'upcoming');
        
        return (
          <div
            key={rally.id}
            ref={isFirstUpcoming ? upcomingRallyRef : null}
          >
            {/* Show "UPCOMING NEXT!" badge for the first upcoming rally */}
            {isFirstUpcoming && (
              <div className="mb-2">
                <span className="inline-block bg-white text-blue-600 text-xs font-semibold px-3 py-1.5 rounded-md">
                  UPCOMING NEXT!
                </span>
              </div>
            )}
            <RallyCard
              rally={rally}
              onCardClick={onRallyClick}
              onExpandClick={handleRallyExpand}
              onBookTickets={onBookTickets}
              onWatchLive={onWatchLive}
              isExpanded={expandedRallies.has(rally.id)}
            />
          </div>
        );
      })}
    </div>
  );
}

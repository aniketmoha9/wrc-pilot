import { Button } from '@carbon/react';
import { ChevronDown, Calendar, Launch, PlayOutline } from '@carbon/icons-react';
import { Rally } from './types';

interface RallyCardProps {
  rally: Rally;
  onCardClick?: (rally: Rally) => void;
  onExpandClick?: (rally: Rally) => void;
  onBookTickets?: (rally: Rally) => void;
  onWatchLive?: (rally: Rally) => void;
  isExpanded?: boolean;
}

// Custom Calendar Add Icon Component
const CalendarAddIcon = () => (
  <svg width="20" height="20" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M13 10.5H11.5V9H10.5V10.5H9V11.5H10.5V13H11.5V11.5H13V10.5Z" fill="white"/>
    <path d="M11 15C8.8 15 7 13.2 7 11C7 8.8 8.8 7 11 7C13.2 7 15 8.8 15 11C15 13.2 13.2 15 11 15ZM11 8C9.35 8 8 9.35 8 11C8 12.65 9.35 14 11 14C12.65 14 14 12.65 14 11C14 9.35 12.65 8 11 8Z" fill="white"/>
    <path d="M14 3C14 2.45 13.55 2 13 2H11V1H10V2H6V1H5V2H3C2.45 2 2 2.45 2 3V13C2 13.55 2.45 14 3 14H6V13H3V3H5V4H6V3H10V4H11V3H13V6H14V3Z" fill="white"/>
  </svg>
);

export function RallyCard({ rally, onCardClick, onExpandClick, onBookTickets, onWatchLive, isExpanded }: RallyCardProps) {
  const formatDateRange = (startDate: string, endDate: string) => {
    const start = new Date(startDate);
    const end = new Date(endDate);

    const startDay = start.getDate();
    const endDay = end.getDate();
    const month = start.toLocaleDateString('en-US', { month: 'short' }).toUpperCase();
    const year = start.getFullYear();

    return `${startDay} - ${endDay} ${month} ${year}`;
  };

  const handleCardClick = () => {
    if (onCardClick) {
      onCardClick(rally);
    }
  };

  const handleExpandClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onExpandClick) {
      onExpandClick(rally);
    }
  };

  const handleBookTickets = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onBookTickets) {
      onBookTickets(rally);
    }
  };

  const handleWatchLive = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onWatchLive) {
      onWatchLive(rally);
    }
  };

  return (
    <div
      className="mb-4 bg-[#262626] rounded-sm p-4 cursor-pointer hover:bg-[#2d2d2d] transition-colors"
      onClick={handleCardClick}
    >
      <div className="space-y-4">
        <div className="flex items-start justify-between">
          <div className="flex items-start gap-3 flex-1">
            {rally.countryFlag && (
              <span className="text-2xl leading-none mt-0.5">{rally.countryFlag}</span>
            )}
            <div className="flex-1">
              <h3 className="text-base font-normal mb-2">
                {rally.name}
              </h3>
              <p className="text-sm text-gray-400">
                {formatDateRange(rally.startDate, rally.endDate)}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 ml-4">
            {rally.status === 'upcoming' && (
              <button
                className="w-10 h-10 flex items-center justify-center bg-[#6F6F6F] hover:bg-[#7F7F7F] rounded transition-colors"
                onClick={(e) => {
                  e.stopPropagation();
                  // Calendar action
                }}
              >
                <CalendarAddIcon />
              </button>
            )}
            <button
              className="p-2 hover:bg-[#393939] rounded transition-colors"
              onClick={handleExpandClick}
            >
              <ChevronDown
                size={20}
                className={`text-gray-400 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
              />
            </button>
          </div>
        </div>

        {/* Action buttons for upcoming rallies - only show when expanded */}
        {isExpanded && (
          <div className="flex flex-col gap-2 mt-4">
            {rally.status === 'upcoming' && (
              <Button
                kind="primary"
                size="md"
                onClick={handleBookTickets}
                className="w-full justify-between"
              >
                <span>Get your CER tickets</span>
                <Launch size={20} />
              </Button>
            )}
            <Button
              kind="secondary"
              size="md"
              onClick={handleWatchLive}
              className="w-full justify-between bg-[#525252] hover:bg-[#636363]"
            >
              <span>Watch live at Rally.TV</span>
              <PlayOutline size={20} />
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}

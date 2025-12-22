import { Calendar, Location } from '@carbon/icons-react';

export type ViewMode = 'calendar' | 'onsite';

interface PageHeaderProps {
  activeView: ViewMode;
  onViewChange: (view: ViewMode) => void;
}

export function PageHeader({ activeView, onViewChange }: PageHeaderProps) {
  return (
    <div className="mb-6">
      {/* Title */}
      <h1 className="text-2xl font-normal text-center mb-6">Plan your Rally</h1>
      
      {/* Toggle Buttons */}
      <div className="flex gap-0 bg-[#262626] rounded-sm overflow-hidden">
        <button
          onClick={() => onViewChange('calendar')}
          className={`flex-1 py-3 px-4 text-sm font-medium transition-colors flex items-center justify-center gap-2 ${
            activeView === 'calendar'
              ? 'bg-[#393939] text-white border-b-2 border-blue-500'
              : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Calendar size={20} />
          Calendar of events
        </button>
        <button
          onClick={() => onViewChange('onsite')}
          className={`flex-1 py-3 px-4 text-sm font-medium transition-colors flex items-center justify-center gap-2 ${
            activeView === 'onsite'
              ? 'bg-[#393939] text-white border-b-2 border-blue-500'
              : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Location size={20} />
          On-Site Rally
        </button>
      </div>
    </div>
  );
}

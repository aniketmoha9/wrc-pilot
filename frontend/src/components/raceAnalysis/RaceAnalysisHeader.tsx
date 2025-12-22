import React from 'react';
import {
  Dropdown,
  Button,
  Search,
  Tag,
} from '@carbon/react';
import { Compare } from '@carbon/icons-react';

interface RaceAnalysisHeaderProps {
  onSeasonChange?: (season: string) => void;
  onRallyChange?: (rally: string) => void;
  onStageChange?: (stage: string) => void;
  onDriverSelect?: (driverId: string) => void;
  onCompareClick?: () => void;
}

export const RaceAnalysisHeader: React.FC<RaceAnalysisHeaderProps> = ({
  onSeasonChange,
  onRallyChange,
  onStageChange,
  onDriverSelect,
  onCompareClick,
}) => {
  const seasons = [{ id: '2024', text: '2024' }];
  const rallies = [{ id: 'rallyFinland', text: 'Rally Finland' }];
  const stages = [{ id: 'SS20', text: 'SS20' }];
  const drivers = [
    { id: 'gregoire', name: 'Grégoire Munster', team: 'Ford' },
    { id: 'thierry', name: 'Thierry Neuville', team: 'Hyundai' },
  ];

  return (
    <div className="bg-ui-background-dark">
      <div className="p-4">
        <h1 className="text-2xl font-bold mb-4 text-white">Rally Analysis</h1>
        <div className="flex flex-wrap gap-4 items-center">
          <div className="w-40">
            <Dropdown
              id="season"
              titleText="Season"
              label="2024"
              items={seasons}
              onChange={(e) => onSeasonChange?.(e.selectedItem?.id || '')}
            />
          </div>
          <div className="w-48">
            <Dropdown
              id="rally"
              titleText="Rally"
              label="Rally Finland"
              items={rallies}
              onChange={(e) => onRallyChange?.(e.selectedItem?.id || '')}
            />
          </div>
          <div className="w-40">
            <Dropdown
              id="stage"
              titleText="Stage"
              label="SS20"
              items={stages}
              onChange={(e) => onStageChange?.(e.selectedItem?.id || '')}
            />
          </div>
          <div className="w-40">
            <Dropdown
              id="pre-select"
              titleText="Pre-Select"
              label="Pre-Select"
              items={[]}
            />
          </div>
        </div>

        <div className="mt-4 flex items-center gap-4">
          <div className="flex-grow">
            <Search
              size="lg"
              placeholder="Grégoire Munster - Ford"
              labelText="Drivers"
              closeButtonLabelText="Clear search input"
            />
          </div>
          <Button
            kind="primary"
            size="md"
            onClick={onCompareClick}
            renderIcon={Compare}
          >
            Compare
          </Button>
        </div>

        <div className="mt-4 flex gap-2 flex-wrap">
          {drivers.map((driver) => (
            <Tag
              key={driver.id}
              type="blue"
              size="md"
              title={`${driver.name} - ${driver.team}`}
              onClick={() => onDriverSelect?.(driver.id)}
            >
              {driver.name}
            </Tag>
          ))}
        </div>
      </div>
    </div>
  );
};

import React from 'react';
import { Tile } from '@carbon/react';
import {
  Temperature,
  Windy,
  View,
  Rain,
  Pressure
} from '@carbon/icons-react';

interface WeatherInfoProps {
  temperature?: string;
  windSpeed?: string;
  visibility?: string;
  humidity?: string;
  pressure?: string;
}

export const WeatherInfo: React.FC<WeatherInfoProps> = ({
  temperature = '23 °C',
  windSpeed = '16 km/h',
  visibility = '16 km',
  humidity = '82 %',
  pressure = '1024 hPa'
}) => {
  return (
    <Tile className="p-4">
      <h3 className="text-lg font-semibold mb-4">Weather Influence</h3>
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
        <div className="flex items-center gap-2">
          <Temperature size={20} className="text-gray-600" />
          <span>{temperature}</span>
        </div>
        <div className="flex items-center gap-2">
          <Windy size={20} className="text-gray-600" />
          <span>{windSpeed}</span>
        </div>
        <div className="flex items-center gap-2">
          <View size={20} className="text-gray-600" />
          <span>{visibility}</span>
        </div>
        <div className="flex items-center gap-2">
          <Rain size={20} className="text-gray-600" />
          <span>{humidity}</span>
        </div>
        <div className="flex items-center gap-2">
          <Pressure size={20} className="text-gray-600" />
          <span>{pressure}</span>
        </div>
      </div>
    </Tile>
  );
};

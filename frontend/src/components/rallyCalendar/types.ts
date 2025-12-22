export interface Rally {
  id: string;
  name: string;
  country: string;
  countryFlag: string;
  startDate: string;
  endDate: string;
  status: RallyStatus;
  location?: string;
}

export type RallyStatus = 'upcoming' | 'past' | 'live';

export type TabFilter = 'all' | 'upcoming' | 'past';

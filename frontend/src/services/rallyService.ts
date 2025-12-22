import type { Rally } from '../components/rallyCalendar/types';

// Dummy data - will be replaced with actual API calls
const dummyRallies: Rally[] = [
  // Past events (before October 12, 2025)
  {
    id: "past1",
    name: "WRC Rallye Monte-Carlo",
    country: "Monaco",
    countryFlag: "🇲🇨",
    startDate: "2025-01-22",
    endDate: "2025-01-26",
    status: "past",
  },
  {
    id: "past2",
    name: "WRC Rally Sweden",
    country: "Sweden",
    countryFlag: "🇸🇪",
    startDate: "2025-02-13",
    endDate: "2025-02-16",
    status: "past",
  },
  {
    id: "past3",
    name: "WRC Safari Rally Kenya",
    country: "Kenya",
    countryFlag: "🇰🇪",
    startDate: "2025-03-20",
    endDate: "2025-03-23",
    status: "past",
  },
  {
    id: "past4",
    name: "WRC Rally Islas Canarias",
    country: "Spain",
    countryFlag: "🇪🇸",
    startDate: "2025-04-24",
    endDate: "2025-04-27",
    status: "past",
  },
  {
    id: "past5",
    name: "WRC Vodafone Rally de Portugal",
    country: "Portugal",
    countryFlag: "🇵🇹",
    startDate: "2025-05-15",
    endDate: "2025-05-18",
    status: "past",
  },
  {
    id: "past6",
    name: "WRC Rally Italia Sardegna",
    country: "Italy",
    countryFlag: "🇮🇹",
    startDate: "2025-06-05",
    endDate: "2025-06-08",
    status: "past",
  },
  {
    id: "past7",
    name: "WRC EKO Acropolis Rally Greece",
    country: "Greece",
    countryFlag: "🇬🇷",
    startDate: "2025-06-26",
    endDate: "2025-06-29",
    status: "past",
  },
  {
    id: "past8",
    name: "WRC Deln Rally Estonia",
    country: "Estonia",
    countryFlag: "🇪🇪",
    startDate: "2025-07-17",
    endDate: "2025-07-20",
    status: "past",
  },
  {
    id: "past9",
    name: "WRC Secto Rally Finland",
    country: "Finland",
    countryFlag: "🇫🇮",
    startDate: "2025-08-01",
    endDate: "2025-08-03",
    status: "past",
  },
  {
    id: "past10",
    name: "WRC Jumbo Rally del Paraguay",
    country: "Paraguay",
    countryFlag: "🇵🇾",
    startDate: "2025-08-28",
    endDate: "2025-08-31",
    status: "past",
  },
  {
    id: "past11",
    name: "WRC Rally Chile Bio Bio",
    country: "Chile",
    countryFlag: "🇨🇱",
    startDate: "2025-09-11",
    endDate: "2025-09-14",
    status: "past",
  },
  // Upcoming events (after October 12, 2025)
  {
    id: "1",
    name: "WRC Central European Rally",
    country: "Czech Republic",
    countryFlag: "🇨🇿",
    startDate: "2025-10-16",
    endDate: "2025-10-19",
    status: "upcoming",
  },
  {
    id: "2",
    name: "WRC FORUM8 Rally Japan",
    country: "Japan",
    countryFlag: "🇯🇵",
    startDate: "2025-11-06",
    endDate: "2025-11-09",
    status: "upcoming",
  },
  {
    id: "3",
    name: "WRC Rally Saudi Arabia",
    country: "Saudi Arabia",
    countryFlag: "🇸🇦",
    startDate: "2025-11-26",
    endDate: "2025-11-29",
    status: "upcoming",
  },
];

export class RallyService {
  /**
   * Fetch all rallies sorted by date
   * TODO: Replace with actual API call to /api/rallies
   */
  static async getRallies(): Promise<Rally[]> {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 100));
    
    // Sort rallies by start date (past events first, then upcoming)
    const sortedRallies = [...dummyRallies].sort((a, b) => {
      const dateA = new Date(a.startDate);
      const dateB = new Date(b.startDate);
      
      // If both are past or both are upcoming, sort by date
      if (a.status === b.status) {
        return dateA.getTime() - dateB.getTime();
      }
      
      // Past events come first, then upcoming
      if (a.status === 'past' && b.status === 'upcoming') return -1;
      if (a.status === 'upcoming' && b.status === 'past') return 1;
      
      return 0;
    });
    
    return sortedRallies;
  }

  /**
   * Fetch rally by ID
   * TODO: Replace with actual API call to /api/rallies/{id}
   */
  static async getRallyById(id: string): Promise<Rally | null> {
    await new Promise(resolve => setTimeout(resolve, 100));
    return dummyRallies.find(rally => rally.id === id) || null;
  }

  /**
   * Join a live rally
   * TODO: Replace with actual API call to /api/rallies/join-live
   */
  static async joinLiveRally(): Promise<{ success: boolean; message: string }> {
    await new Promise(resolve => setTimeout(resolve, 500));
    return { success: true, message: "Successfully joined live rally!" };
  }
}

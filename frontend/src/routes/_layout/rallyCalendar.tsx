import { createFileRoute } from "@tanstack/react-router";
import { useState, useEffect } from "react";
import {
  Loading,
  Tab,
  TabList,
  TabPanel,
  TabPanels,
  Tabs,
} from "@carbon/react";
import {
  TabNavigation,
  RallyList,
  LiveRallyView,
} from "../../components/rallyCalendar";
import type {
  Rally,
  TabFilter,
  ViewMode,
} from "../../components/rallyCalendar";
import { RallyService } from "../../services/rallyService";
import { Plan, Calendar } from "@carbon/icons-react";

export const Route = createFileRoute("/_layout/rallyCalendar")({
  component: RallyCalendar,
});

function RallyCalendar() {
  const [activeView, setActiveView] = useState<ViewMode>("calendar");
  const [activeTab, setActiveTab] = useState<TabFilter>("all");
  const [rallies, setRallies] = useState<Rally[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadRallies = async () => {
      try {
        setLoading(true);
        const data = await RallyService.getRallies();
        setRallies(data);
        setError(null);
      } catch (err) {
        setError("Failed to load rallies. Please try again.");
        console.error("Error loading rallies:", err);
      } finally {
        setLoading(false);
      }
    };

    loadRallies();
  }, []);

  const handleViewChange = (view: ViewMode) => {
    setActiveView(view);
  };

  const handleRallyClick = (rally: Rally) => {
    // TODO: Navigate to rally details page or implement rally selection
    console.log("Rally clicked:", rally);
  };

  const handleRallyExpand = (rally: Rally) => {
    // TODO: Implement rally expansion/details functionality
    console.log("Rally expand clicked:", rally);
  };

  const handleGetTickets = () => {
    // TODO: Implement ticket booking functionality
    console.log("Get tickets clicked");
  };

  const handleVisitWebsite = () => {
    // TODO: Open official website
    window.open("https://www.fia.com/rally", "_blank");
  };

  const handleBookTickets = (rally: Rally) => {
    // TODO: Implement ticket booking functionality
    console.log("Book tickets for rally:", rally);
    // Open ticket booking page or modal
    window.open(`https://tickets.wrc.com/${rally.id}`, "_blank");
  };

  const handleWatchLive = (rally: Rally) => {
    // Open Rally.TV streaming service
    console.log("Watch live rally:", rally);
    window.open("https://www.rally.tv/en", "_blank");
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center p-6">
        <Loading description="Loading rallies..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center p-6">
        <div className="text-center">
          <p className="mb-4 text-red-400">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="text-blue-400 hover:text-blue-300"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <Tabs>
        <TabList
          activation="automatic"
          contained
          fullWidth
          iconSize="default"
          scrollDebounceWait={200}
        >
          <Tab renderIcon={Calendar}>Calendar of Events</Tab>
          <Tab renderIcon={Plan}>Join a Live Rally</Tab>
        </TabList>
        <TabPanels>
          <TabPanel>
            <TabNavigation activeTab={activeTab} onTabChange={setActiveTab} />
            <RallyList
              rallies={rallies}
              activeFilter={activeTab}
              onRallyClick={handleRallyClick}
              onRallyExpand={handleRallyExpand}
              onBookTickets={handleBookTickets}
              onWatchLive={handleWatchLive}
            />
          </TabPanel>
          <TabPanel>
            <LiveRallyView
              onGetTickets={handleGetTickets}
              onVisitWebsite={handleVisitWebsite}
            />
          </TabPanel>
        </TabPanels>
      </Tabs>

      {/*<PageHeader activeView={activeView} onViewChange={handleViewChange} />

      {activeView === "calendar" ? (
        <>
          <TabNavigation activeTab={activeTab} onTabChange={setActiveTab} />

          <RallyList
            rallies={rallies}
            activeFilter={activeTab}
            onRallyClick={handleRallyClick}
            onRallyExpand={handleRallyExpand}
            onBookTickets={handleBookTickets}
            onWatchLive={handleWatchLive}
          />
        </>
      ) : (
        <LiveRallyView
          onGetTickets={handleGetTickets}
          onVisitWebsite={handleVisitWebsite}
        />
      )}*/}
    </div>
  );
}

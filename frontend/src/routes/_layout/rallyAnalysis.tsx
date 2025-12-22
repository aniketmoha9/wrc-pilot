import { createFileRoute } from "@tanstack/react-router";
import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import RallySelection from "@/components/rally/rallySelection"
import DriverSelection from "@/components/rally/driverSelection"
import Analysis from "@/components/rally/analysis"

import RallyInfo from "@/components/rally/fragments/rallyInfo";
import StageInfo from "@/components/rally/fragments/stageInfo";
import DriverInfo from "@/components/rally/fragments/driverInfo";

import "./rallyAnalysis.scss";

import {
  Tabs,
  TabList,
  Tab,
  TabPanels,
  TabPanel,
  InlineLoading,
} from "@carbon/react";
import { RallyItem, StageItem, DriverItem, TelemetryService } from "@/client";
import AdvancedGraphics from "@/components/rally/advancedGraphics";

export const Route = createFileRoute("/_layout/rallyAnalysis")({
  component: DataAnalysis,
});

function DataAnalysis() {
  // State to hold the selected racer information
  const [selectedDriver, setSelectedDriver] = useState<DriverItem | null>(null);

  // State to hold the selected filters
  const [selectedFilters, setSelectedFilters] = useState<{
    rally?: RallyItem;
    stage?: StageItem;
  }>({});
  const [selectedRallyTab, setSelectedRallyTab] = useState(0);

  // Handler to update selected racer when a racer is selected in RallySelection
  const handleDriverSelection = (driver: DriverItem | null) => {
    setSelectedDriver(driver);
  };

  // Handler to update selected filters
  const handleFilterChange = (filters: {
    rally?: RallyItem;
    stage?: StageItem;
  }) => {
    setSelectedFilters(filters);
    setSelectedRallyTab(1)
  };

  // Fetch telemetry data from API when stage and driver are selected
  const { data: telemetryData, isLoading: isTelemetryLoading, error: telemetryError } = useQuery({
    queryKey: ['telemetry', selectedFilters?.stage?.id, selectedDriver?.id],
    queryFn: () => TelemetryService.getTelemetryByStageAndDriver({
      stageId: selectedFilters?.stage!.id,
      driverId: selectedDriver!.id,
      maxPoints: 5000,
    }),
    enabled: !!selectedFilters.stage?.id && !!selectedDriver?.id,
  });

  function onDismiss(idx) {
    console.log("Dismiss!", idx)
    if (idx > 0) {
      setSelectedFilters({ rally: null, stage: null });
      setSelectedRallyTab(0)
    }
  }

  function onDismissDriver(idx) {
    console.log("Dissmiss-Driver!")
    setSelectedDriver(null);
  }

  return (
    <div>
      <div className="min-w-0">
        <Tabs
          selectedIndex={selectedRallyTab}
          onChange={({ selectedIndex }) => setSelectedRallyTab(selectedIndex)}
          dismissable={!!selectedFilters?.rally || !!selectedFilters?.stage}
          onTabCloseRequest={onDismiss}
          defaultSelectedIndex={0}
        >
          <TabList
            activation="automatic"
            contained
            iconSize="default"
            scrollDebounceWait={200}
          >
            {!selectedFilters?.rally && !selectedFilters?.stage && (
              <Tab key="0">Rally</Tab>
            )}
            {selectedFilters?.rally && selectedFilters?.stage && (
              <Tab key="1">
                {selectedFilters?.rally?.name
                  ? selectedFilters?.rally?.name
                  : "Select Rally"}
              </Tab>
            )}
            {selectedFilters?.stage && selectedFilters?.rally && (
              <Tab key="2">
                {selectedFilters?.stage?.name
                  ? selectedFilters?.stage?.name
                  : "Select Stage"}
              </Tab>
            )}

          </TabList>
          <TabPanels>
            {!selectedFilters?.rally && !selectedFilters?.stage && (
              <TabPanel>
                <RallySelection onFilterChange={handleFilterChange} />
              </TabPanel>
            )}
            {selectedFilters?.rally && selectedFilters?.stage && (
              <TabPanel>
                {!selectedFilters?.rally && <h3>Please Select a Rally</h3>}
                {selectedFilters?.rally && (
                  <RallyInfo rally={selectedFilters.rally} />
                )}
              </TabPanel>
            )}
            {selectedFilters?.rally && selectedFilters?.stage && (
              <TabPanel>
                {!selectedFilters?.stage && <h3>Please Select a Stage</h3>}
                {selectedFilters?.stage && (
                  <StageInfo stage={selectedFilters.stage} />
                )}
              </TabPanel>
            )}
          </TabPanels>
        </Tabs>
      </div>
      <div className="pt-4">
        <Tabs dismissable={!!selectedDriver} onTabCloseRequest={onDismissDriver}>
          <TabList
            activation="automatic"
            contained
            iconSize="default"
            scrollDebounceWait={200}

          >
            {!selectedDriver ? (
              <Tab>Driver / Team</Tab>
            ) : (
              <Tab disabled={!selectedDriver}>
                {selectedDriver
                  ? selectedDriver.meta_data!.full_name
                  : "Selected Driver"}
              </Tab>
            )}
          </TabList>
          <TabPanels>
            {!selectedDriver ? (
              <TabPanel>
                <DriverSelection onDriverSelect={handleDriverSelection} />
              </TabPanel>
            ) : (
              <TabPanel>
                {selectedDriver && (
                  <>
                    <DriverInfo driver={selectedDriver} />
                    <Analysis driver={selectedDriver} rally={selectedFilters.rally} stage={selectedFilters.stage} />

                  </>
                )}
                {selectedDriver && selectedFilters?.stage?.id && (
                  <>
                    {isTelemetryLoading && (
                      <div className="pt-4">
                        <InlineLoading description="Loading telemetry data..." />
                      </div>
                    )}
                    {telemetryData && telemetryData.length > 0 && (
                      <AdvancedGraphics
                        telemetryData={telemetryData}
                        stage={selectedFilters.stage}
                      />
                    )}
                    {(telemetryError || telemetryData && telemetryData.length === 0 && !isTelemetryLoading) && (
                      <div className="pt-4">
                        <p>No telemetry data available for this driver and stage.</p>
                      </div>
                    )}
                  </>
                )}
              </TabPanel>
            )}
          </TabPanels>
        </Tabs>
      </div>
    </div >
  );
}

export default DataAnalysis;

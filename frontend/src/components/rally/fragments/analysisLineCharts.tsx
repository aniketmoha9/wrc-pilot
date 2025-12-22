
import "@carbon/styles/css/styles.css";
import { Tabs, TabList, Tab, TabPanels, TabPanel } from "@carbon/react";

import CarbonPlot from "@/components/rally/fragments/carbonPlot"
import { StageItem } from "@/client";
import RaceMap from "@/components/raceAnalysis/RaceMap";
import { useMemo } from "react";

type AnalyisLineChartsProps = {
    transformedData?: any;
    stage?: StageItem;
};


function AnalysisCharts({
    telemetryData,
    stage
}: AnalyisLineChartsProps) {

    // Transform API data format (array of objects) to component expected format (object of arrays)
    const transformedData = useMemo(() => {
        const byKey = telemetryData.reduce((acc, row) => {
            Object.keys(row).forEach((k) => {
                (acc[k] ??= []).push(row[k]);
            });
            return acc;
        }, {});
        return byKey;
    }, [telemetryData]);

    if (!transformedData) {
        return null;
    }

    return (
        <div className="w-full min-w-0">
            <Tabs>
                <TabList
                    activation="automatic"
                    contained
                    fullWidth
                    iconSize="default"
                    scrollDebounceWait={200}
                >
                    <Tab>Velocity</Tab>
                    <Tab>Gear</Tab>
                    <Tab>Throttle</Tab>
                    <Tab>Steering Angle</Tab>
                </TabList>
                <TabPanels>
                    <TabPanel>
                        <RaceMap stage={stage} telemetry={transformedData} sensorName={"sy_ac_s_vehicle_kph"} />
                        <CarbonPlot
                            xData={transformedData["sy_x_dist_stage_km"]}
                            yData={transformedData["sy_ac_s_vehicle_kph"]}
                            title=""
                            description="Short information about Velocity"
                            xLabel="Stage Progress [km]"
                            yLabel="Velocity [kph]"
                            chartType="line"
                        />
                    </TabPanel>

                    <TabPanel>
                        <RaceMap stage={stage} telemetry={transformedData} sensorName={"gear"} />
                        <CarbonPlot
                            xData={transformedData["sy_x_dist_stage_km"]}
                            yData={transformedData["gear"]}
                            title=""
                            description="Short information about Gear"
                            xLabel="Stage Progress [km]"
                            yLabel="Gear"
                            chartType="line"
                        />
                    </TabPanel>
                    <TabPanel>
                        <RaceMap stage={stage} telemetry={transformedData} sensorName={"throttle"} />
                        <CarbonPlot
                            xData={transformedData["sy_x_dist_stage_km"]}
                            yData={transformedData["throttle"]}
                            title=""
                            description="Short information about Throtlle"
                            xLabel="Stage Progress [km]"
                            yLabel="Throttle"
                            chartType="line"
                        />
                    </TabPanel>
                    <TabPanel>
                        <RaceMap stage={stage} telemetry={transformedData} sensorName={"x_steer_angle_deg"} />
                        <CarbonPlot
                            xData={transformedData["sy_x_dist_stage_km"]}
                            yData={transformedData["x_steer_angle_deg"]}
                            title=""
                            description="Short information about Steering"
                            xLabel="Stage Progress [km]"
                            yLabel="Steering Angle [°]"
                            chartType="line"
                        />
                    </TabPanel>
                </TabPanels>
            </Tabs>
        </div >

    );
}
export default AnalysisCharts;

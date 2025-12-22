import { useState, useEffect } from 'react';
import {
    Tile, InlineLoading
} from "@carbon/react";

import {
    Timer,
    Trophy,
    MeterAlt,
    ViewNext,
    ForecastLightning,
    ArrowsVertical,
    Play

} from '@carbon/icons-react';

import { MetricCard } from './fragments/metricCard';
import { RallyItem, StageItem, DriverItem, DriversService, DriverStageResponse, DriverRallyResponse } from '@/client';
import "@carbon/styles/css/styles.css";
import { DrivingStyleRadar } from "./fragments/drivingStyleRadar";

type AnanlysisProps = {
    driver?: DriverItem | null;
    rally?: RallyItem | null;
    stage?: StageItem | null;
};


function Analysis({
    driver,
    rally,
    stage
}: AnanlysisProps) {
    const [analysisStageData, setAnalysisStageData] = useState<DriverStageResponse | null>(null);
    const [analysisRallyData, setAnalysisRallyData] = useState<DriverRallyResponse | null>(null);
    const [analysisStageDataLoading, setAnalysisStageDataLoading] = useState<boolean>(false);
    const [analysisRallyDataLoading, setAnalysisRallyDataLoading] = useState<boolean>(false);
    useEffect(() => {
        if (!driver || !stage) return;

        let cancelled = false;
        (async () => {
            setAnalysisStageData(null)
            setAnalysisStageDataLoading(true);
            const data = await DriversService.getDriverStageAnalysis({ driverId: driver.id, stageId: stage.id });
            if (!cancelled) {
                setAnalysisStageData(data);
            }
            setAnalysisStageDataLoading(false);
        })();
        return () => { cancelled = true; };

    }, [driver, stage]);

    useEffect(() => {
        if (!driver || !rally) return;

        let cancelled = false;
        (async () => {
            setAnalysisRallyData(null)
            setAnalysisRallyDataLoading(true);
            const data = await DriversService.getDriverRallyAnalysis({ driverId: driver.id, rallyId: rally.id });
            if (!cancelled) { setAnalysisRallyData(data); console.log(data) }
            setAnalysisRallyDataLoading(false);
        })();
        return () => { cancelled = true; };

    }, [driver, rally]);

    return (
        <div className="pt-3">
            <Tile className="padding-top 3">
                {driver && (
                    <>
                        <div style={{ gridColumn: "span 16" }}>
                            <DrivingStyleRadar driver={driver} rallyAnalysis={analysisRallyData} stageAnalysis={analysisStageData} />
                        </div>
                    </>
                )
                }
                {driver && analysisRallyDataLoading && (
                    <div className="pt-4">
                        <InlineLoading description="Loading rally analysis data..." />
                    </div>
                )}
                {driver && analysisStageDataLoading && (
                    <div className="pt-4">
                        <InlineLoading description="Loading stage analysis data..." />
                    </div>
                )}
                {driver && !analysisRallyData && !analysisStageDataLoading && (<p className="pt-2">No Stage Data available.</p>)}
                {driver && analysisStageData && analysisRallyData && (
                    <>
                        <div className="pt-5 grid grid-cols-8 gap-4 w-full">
                            {/* Reihe 1: 2 Spalten = je 8/16 
                            <div className="col-span-4">
                                <MetricCard
                                    icon={Trophy}
                                    label="Results"
                                    value="2nd place"
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={Timer}
                                    label="Total time"
                                    value="05:13.2"
                                />
                            </div>
                            */}
                            {/* Reihe 2: 3 Spalten = 5 + 5 + 6 = 16 */}
                            <div className="col-span-4">
                                <MetricCard
                                    icon={MeterAlt}
                                    label="Max. Speed"
                                    value={analysisStageData?.stage_specific_driving_styles?.top_speed}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={MeterAlt}
                                    label="Av. Speed"
                                    value={analysisStageData?.stage_specific_driving_styles?.avg_speed}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={ForecastLightning}
                                    label="Max. G-Force"
                                    value={analysisStageData?.stage_specific_driving_styles?.max_g}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={ForecastLightning}
                                    label="Av. G-Force"
                                    value={analysisStageData?.stage_specific_driving_styles?.avg_g}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={ArrowsVertical}
                                    label="N° Gear Shifts"
                                    value={analysisStageData?.stage_specific_driving_styles?.num_gear_shifts}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={Timer}
                                    label="Brake Throttle"
                                    value={analysisStageData?.stage_specific_driving_styles?.time_brake_throttle + " s"}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={ViewNext}
                                    label="Brake >5 bar"
                                    value={analysisStageData?.stage_specific_driving_styles?.time_on_brake_over_5bar}
                                />
                            </div>
                            <div className="col-span-4">
                                <MetricCard
                                    icon={ViewNext}
                                    label="Brake >10 bar"
                                    value={analysisStageData?.stage_specific_driving_styles?.time_on_brake_over_10bar}
                                />
                            </div>
                        </div>
                    </>
                )}
            </Tile >
        </div >
    );
}
export default Analysis;
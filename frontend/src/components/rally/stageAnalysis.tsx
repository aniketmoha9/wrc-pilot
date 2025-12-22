import React, { useState, useEffect } from 'react';
import {
    Tile,
    Grid,
    Row,
    Column,
    Loading
} from "@carbon/react";
import { AreaChart } from '@carbon/charts-react'
import {
    Time,
    ChartLine,
    Dashboard,
    Location,
    Restart,
    UserProfile,
    Trophy,
    CarFront,
    FlagFilled,
    GroupPresentation
} from '@carbon/icons-react';
import { OpenAPI } from '../../client/core/OpenAPI';
import { MetricCard } from './fragments/metricCard';
import { StageItem, RallyItem, DriverItem, DriversService } from '@/client';
import { DrivingStyleRadar } from "./fragments/drivingStyleRadar";
import { RaceMap } from "./../raceAnalysis/RaceMap"
import "@carbon/styles/css/styles.css";


type RaceSpecifcAnalysisProps = {
    driver?: DriverItem | null;
    rally?: RallyItem | null;
    stage?: StageItem | null;
};


function StageAnalysis({
    driver,
    rally,
    stage
}: RaceSpecifcAnalysisProps) {
    const [analysisData, setAnalysisData] = useState<any>([]);
    const [metricsObj, setMetricsObj] = useState<any>({});
    const [loadingMetrics, setLoadingMetrics] = useState<boolean>(false);
    useEffect(() => {
        if (!driver || !rally || !stage) return;
        setAnalysisData(null)
        let cancelled = false;
        setLoadingMetrics(true);
        (async () => {
            const data = await DriversService.getDriverStageAnalysis({ driverId: driver.id, seasonId: "9e6bff07-c777-42ce-99e2-ddbbc62d72f8", rallyId: rally.id, stageId: stage.id }); // returns Promise<Season[]>
            if (!cancelled) {
                setLoadingMetrics(false);
                setAnalysisData(data);
            }
        })();
        return () => { cancelled = true; };

    }, [driver, rally, stage]);


    useEffect(() => {
        setMetricsObj(null)
        if (!analysisData?.results) return;
        setMetricsObj(analysisData?.results[0].stage_specific_driving.stagespecific_driving_styles_json)
    }, [analysisData]);

    return (
        <div className="pt-3">
            <Tile className="padding-top 3">
                {/* Header */}
                <div className="cds--heading-04 cds--mb-4" style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                    <span>Stage Info</span>
                </div>
                <div
                    style={{
                        display: "grid",
                        gridTemplateColumns: "repeat(16, 1fr)",
                        gap: "1rem", // Abstand, wahlweise Carbon-Tokens über Inline-Styling
                    }}
                >
                    {/* Reihe 1: 2 Spalten = je 8/16 */}
                    <div style={{ gridColumn: "span 16" }}>
                        <MetricCard
                            icon={Location}
                            title={stage?.meta_data.name}
                            current={stage?.meta_data.description}
                        />
                    </div>
                    <div style={{ gridColumn: "span 8" }}>
                        <MetricCard
                            icon={Location}
                            title="Total Distance"
                            current={stage?.meta_data.distance}
                        />
                    </div>
                    <div style={{ gridColumn: "span 8" }}>
                        <MetricCard
                            icon={Location}
                            title="Date"
                            current={stage?.meta_data.date}
                        />
                    </div>

                    {/* Reihe 2: 3 Spalten = 5 + 5 + 6 = 16 */}
                    <div style={{ gridColumn: "span 5" }}>
                        <MetricCard
                            icon={Location}
                            title="Road Type"
                            current={rally?.meta_data.road_type}
                        />
                    </div>
                    <div style={{ gridColumn: "span 5" }}>
                        <MetricCard
                            icon={Location}
                            title="Surface Type"
                            current={rally?.meta_data.surface_type}
                        />
                    </div>
                    <div style={{ gridColumn: "span 6" }}>
                        <MetricCard
                            icon={Location}
                            title="Tire Selection"
                            current={rally?.meta_data.tire_selection}
                        />
                    </div>
                    <div style={{ gridColumn: "span 16" }}>
                        <RaceMap stage={stage}></RaceMap>
                    </div>
                </div>


                {/* Performance Metrics Grid */}
                {loadingMetrics && (
                    <div>
                        <div className="cds--heading-04" style={{ marginBottom: "16px", color: "#f4f4f4" }}>
                            Performance Metrics
                        </div>
                        <Loading description="Active loading indicator" withOverlay={false} />
                    </div>
                )}
                {metricsObj && driver && !loadingMetrics && (
                    <div>
                        <div
                            style={{
                                display: "grid",
                                gridTemplateColumns: "repeat(16, 1fr)",
                                gap: "1rem", // Abstand, wahlweise Carbon-Tokens über Inline-Styling
                            }}
                        >

                            <div style={{ gridColumn: "span 16" }}>
                                <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", paddingTop: "15px" }}>
                                    {driver?.image_url ? (
                                        <img
                                            src={driver.image_url}
                                            alt={`${driver.meta_data?.full_name} avatar`}
                                            width={80}
                                            height={80}
                                            style={{ borderRadius: "999px", objectFit: "cover", border: "1px solid var(--cds-border-subtle-01)" }}
                                        />
                                    ) : (
                                        <div style={{
                                            width: 80,
                                            height: 80,
                                            borderRadius: "999px",
                                            background: "#404040",
                                            display: "flex",
                                            alignItems: "center",
                                            justifyContent: "center",
                                            border: "1px solid var(--cds-border-subtle-01)"
                                        }}>
                                            <UserProfile size={32} />
                                        </div>
                                    )}
                                    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                                        <div className="cds--productive-heading-03">{driver?.meta_data?.full_name}</div>
                                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                                            <FlagFilled size={20} />
                                            <span className="cds--label-01">{driver?.meta_data?.birthpalce || "Unknown"}</span>
                                        </div>
                                        <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
                                            <GroupPresentation size={32} />
                                            <div className="cds--heading-03">{driver?.meta_data?.teamName || "Unknown Team"}</div>
                                            {driver?.meta_data?.teamSinceYear && <Tag type="cool-gray">since {driver.meta_data.teamSinceYear}</Tag>}
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div style={{ gridColumn: "span 16" }}>
                                <DrivingStyleRadar driver={driver} stage={stage}></DrivingStyleRadar>
                            </div>
                            <div style={{ gridColumn: "span 16" }}>
                                <div className="cds--heading-04" style={{ marginBottom: "16px", color: "#f4f4f4" }}>
                                    Diver specific Performance Metrics
                                </div>
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Top Speed"
                                    current={metricsObj.top_speed + " km/h"}
                                />
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Avg. Speed"
                                    current={metricsObj.avg_speed + " km/h"}
                                />
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Max G-Force"
                                    current={metricsObj.max_g + " G"}
                                />
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Avg. G-Force"
                                    current={metricsObj.avg_g + " G"}
                                />
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Number of Gear Shifts"
                                    current={metricsObj.num_gear_shifts}
                                />
                            </div>
                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Time Brake Throttle"
                                    current={metricsObj.avg_g + " G"}
                                />
                            </div>

                            <div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Time On Break [>10 bar]"
                                    current={metricsObj.time_on_break_over_10bar + " s"}
                                />
                            </div><div style={{ gridColumn: "span 8" }}>
                                <MetricCard
                                    icon={Location}
                                    title="Time On Break [>40 bar]"
                                    current={metricsObj.time_on_break_over_40bar + " s"}
                                />
                            </div>
                        </div>
                    </div>
                )}
            </Tile >
        </div >
    );
}
export default StageAnalysis;

import React, { useState, useEffect } from "react";
import { RadarChart } from "@carbon/charts-react";
import "@carbon/charts/styles.css";

import {
    CarFront,
} from "@carbon/icons-react";
import { DriverItem, DriverRallyResponse, DriverStageResponse } from "@/client";

export type DrvingStyleRadarProps = {
    driver: DriverItem;
    rallyAnalysis?: DriverRallyResponse | null;
    stageAnalysis?: DriverStageResponse | null;
};


function calcRadarHeight(): string {
    if (window.innerWidth > 1000) {
        return "750px"
    } else if (window.innerWidth > 500) {
        return "400px"
    }

    return "250px"
}

const clamp01 = (v: number) => Math.max(0, Math.min(100, v));
/**
 * Carbon-first Metric Card (no comparison, no chart)
 * - Uses Carbon's Theme + Layer tokens
 * - Uses Tile for the container
 * - Typography via Carbon type classes
 */
export const DrivingStyleRadar: React.FC<DrvingStyleRadarProps> = ({
    driver: DriverItem,
    rallyAnalysis: DriverRallyResponse,
    stageAnalysis: DriverStageResponse,
}) => {
    const driver = DriverItem;
    const rallyAnalysis = DriverRallyResponse;
    const stageAnalysis = DriverStageResponse;

    const [radarData, setRadarData] = useState<Any>([]);
    const [calculatedHeight, setCalculatedHeight] = useState<string>("250px");

    const toRadarData = (dims: any, group: string) => {
        return Object.entries(dims).map(([k, v]) => ({
            group,
            key: k,
            value: clamp01(v),
        }));
    };

    useEffect(() => {
        if (!driver) return;

        const driverStyle = { Aggressiveness: 0.5, Consistency: 0.48, Proactivness: 0.75, Adaptability: 0.66, Precision: 0.88 }
        const drivingStyles = [...toRadarData(driverStyle, "Overall")]

        if (stageAnalysis?.stage_specific_driving_styles) {
            const stageDrivingStyle = {
                Aggressiveness: stageAnalysis.stage_specific_driving_styles.aggressiveness,
                Consistency: stageAnalysis.stage_specific_driving_styles.consistency,
                Proactivness: stageAnalysis.stage_specific_driving_styles.proactiveness,
                Adaptability: stageAnalysis.stage_specific_driving_styles.adaptability,
                Precision: stageAnalysis.stage_specific_driving_styles.precision
            }
            drivingStyles.push(...toRadarData(stageDrivingStyle, "Selected Stage"))
        }
        if (rallyAnalysis?.driver_id) {

            const info = JSON.parse(rallyAnalysis.rally_specific_driving_styles.mean)
            const rallyDrivingStyle = {
                Aggressiveness: info?.aggressiveness,
                Consistency: info?.consistency,
                Proactivness: info?.proactiveness,
                Adaptability: info?.adaptability,
                Precision: info?.precision
            }
            drivingStyles.push(...toRadarData(rallyDrivingStyle, "Selected Rally"))
        }
        setRadarData(drivingStyles)
        setCalculatedHeight(calcRadarHeight());

    }, [driver, stageAnalysis, rallyAnalysis]);


    const radarOptions = () => ({
        legend: {
            enabled: true,
            position: "bottom",
        },
        radar: {
            axes: { angle: "key", value: "value" },
            alignment: "center",
        },
        data: { groups: ["Overall"] },
        color: {
        },
        theme: "g100", // dark theme variant
        height: calculatedHeight,
        toolbar: { enabled: false },
        axes: {
            angle: { visible: true },
            value: {
                mapsTo: "value",
                scaleType: "linear",
                domain: [0, 100],
            },
        },
    });
    return (
        <>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 16, marginBottom: 8 }}>
                <CarFront size={32} />
                <h4 className="font-semibold text-sm mb-1">Driving style</h4>
            </div>

            {radarData.length > 0 && (
                <div className="neon-chart">
                    <RadarChart data={radarData} options={radarOptions()} />
                </div>
            )}
        </>
    );
};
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
    Calendar,
    Location,
    Restart,
    UserProfile,
    Trophy,
    CarFront,
    FlagFilled,
    GroupPresentation,
    RoadWeather,
    PanHorizontal,
    WatsonHealth3DCurveAutoColon,
    UserAdmin,
    UserFollow,
    AiLabel,
    RainHeavy,
    Play,
    Sun

} from '@carbon/icons-react';
import { MetricCard } from './metricCard';
import { RallyInsight } from './rallyInsight';
import { StageItem } from '@/client';
import "@carbon/styles/css/styles.css";
import RaceMap from "@/components/raceAnalysis/RaceMap"


type StageInfoProps = {
    stage?: StageItem | null;
};


function StageInfo({
    stage
}: StageInfoProps) {

    return (
        <div className="pt-3">
            <div className="flex items-center gap-2 text-2xl text-white">
                <WatsonHealth3DCurveAutoColon className="w-[1em] h-[1em]" aria-hidden />
                <span className="leading-none">{stage?.meta_data.name}</span>
            </div>
            <div className="pt-5 grid grid-cols-8 gap-4 w-full">
                <div className="col-span-4">
                    <MetricCard
                        icon={Calendar}
                        label="Stage dates"
                        value={stage?.meta_data.date}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={RoadWeather}
                        label="Surface"
                        value={stage?.meta_data.surface_type}
                    />
                </div>

                <div className="col-span-4">
                    <MetricCard
                        icon={PanHorizontal}
                        label="Total route"
                        value={stage?.meta_data.distance}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Sun}
                        label="Stage Conditions"
                        value="Clear"
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Trophy}
                        label="Stage Winner"
                        value={stage?.meta_data.winner_driver}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Trophy}
                        label="Team"
                        value={stage?.meta_data.winner_team}
                    />
                </div>

                {stage?.meta_data.winner_time && (
                    <div className="col-span-4">
                        <MetricCard
                            icon={Trophy}
                            label="Winner Time"
                            value={stage?.meta_data.winner_time}
                        />
                    </div>
                )}

                {stage?.meta_data.num_finishing && (
                    <div className="col-span-4">
                        <MetricCard
                            icon={UserAdmin}
                            label="N° finishing"
                            value={stage?.meta_data.num_finishing}
                        />
                    </div>
                )}

            </div>
            <RallyInsight title={""} text={stage?.meta_data.description} />
            <div className="pt-5 flex items-center gap-2 text-2xl text-blue-400">
                {/* Icon skaliert mit der Schriftgröße dank 1em */}

                <span className="leading-none">Watch it in Rally.TV</span>
                <Play className="w-[1em] h-[1em]" aria-hidden />
            </div>

            <RaceMap stage={stage} telemetry={null} className="pt-5"></RaceMap>
        </div >
    );
}
export default StageInfo;

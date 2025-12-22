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
    CarFront,
    FlagFilled,
    GroupPresentation,
    RoadWeather,
    PanHorizontal,
    WatsonHealth3DCurveAutoColon,
    UserAdmin,
    UserFollow,
    AiLabel,
    Play

} from '@carbon/icons-react';
import { DriverItem } from '@/client';
import { RallyInsight } from './rallyInsight';

type DriverInfoProps = {
    driver?: DriverItem | null;
};


function DriverInfo({
    driver
}: DriverInfoProps) {
    return (
        <div className="pt-3">
            {/* Header */}
            <div className="pt-5 flex items-center gap-2 text-xl text-white">
                {/* Icon skaliert mit der Schriftgröße dank 1em */}
                <Calendar className="w-[1em] h-[1em]" aria-hidden />
                <span className="leading-none">Driver's Information</span>
            </div>
            <div className="pt-4 grid grid-cols-8 gap-4 w-full">
                <div className="col-span-4 ">
                    {driver?.image_url ? (
                        <img
                            src={driver.image_url}
                            alt={`${driver.meta_data?.full_name} avatar`}
                            width={160}
                            height={160}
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
                </div>
                <div className="col-span-4 ">
                    <p className="text-xl text-white"> {driver?.meta_data?.full_name}</p>
                    <div className="pt-5 flex items-center gap-2 text-lg text-white">
                        {/* Icon skaliert mit der Schriftgröße dank 1em */}
                        <FlagFilled className="w-[1em] h-[1em]" aria-hidden />
                        {/* Typo birthlace */}
                        <span className="leading-none">{driver?.meta_data?.nationality || "Unknown"}, {driver?.meta_data?.birthyear || "Unknown"}</span>
                    </div>
                    <div className="pt-5 flex items-center gap-2 text-lg text-white">
                        {/* Icon skaliert mit der Schriftgröße dank 1em */}
                        <GroupPresentation className="w-[1em] h-[1em]" aria-hidden />
                        <span className="leading-none"><div className="cds--heading-03">{driver?.meta_data?.teamName || "M-Sport Ford"}</div>
                            {driver?.meta_data?.teamSinceYear && <Tag type="cool-gray">since {driver.meta_data.teamSinceYear}</Tag>}</span>
                    </div>
                </div>
            </div>
            <RallyInsight title={""} text={driver.meta_data.about_text} />
        </div >
    );
}
export default DriverInfo;


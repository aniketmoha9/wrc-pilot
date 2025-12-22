import React, { useState, useEffect } from "react";
import "./styles/racerSelection.scss";
import {
    Tile,
    Grid,
    Row,
    Column,
    Tag,
    Loading,
} from "@carbon/react";
import {
    UserProfile,
    Trophy,
    CarFront,
    FlagFilled,
    GroupPresentation,
} from "@carbon/icons-react";


import { useQuery } from "@tanstack/react-query";
import { DriverItem } from "../../client";
import { DrivingStyleRadar } from "./fragments/drivingStyleRadar";

// ---- Types ----
type RacerDetailsProps = {
    driver: DriverItem | null;
};

function RacerDetails({ driver: DriverItem }: RacerDetailsProps) {
    const driver = DriverItem;

    return (
        <Tile>
            {/* Header */}
            <div className="cds--heading-04 cds--mb-4" style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                <UserProfile size={24} />
                <span>Driver's Information</span>
            </div>

            {/* Top Row */}
            <Column sm={4} md={4} lg={4}>
                <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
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
            </Column>
            <div style={{ height: 16 }} />

            {/* Podiums */}
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                <Trophy size={24} />
                <span className="cds--heading-04">Podiums</span>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                WRC-Stage Wins
                <Tag type="blue"> {driver?.meta_data?.wrc_stage_wins || "N/A"}</Tag>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                Best Overall WRC Event Result
                <Tag type="blue"> {driver?.meta_data?.best_overall_wrc_event_result || "N/A"}</Tag>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                Best Overall WRC Season Result
                <Tag type="blue"> {driver?.meta_data?.best_overall_wrc_seson_result || "N/A"}</Tag>
            </div>

            {/* Driving style + Radar */}
            {
                <DrivingStyleRadar driver={driver}></DrivingStyleRadar>
            }
        </Tile >
    );
}

export default RacerDetails;


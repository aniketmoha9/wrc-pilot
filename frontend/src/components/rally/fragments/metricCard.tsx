import React from "react";
import { Theme, Tile, Layer } from "@carbon/react";

export type MetricCardProps = {
    icon: React.ElementType;
    label: string;
    value: string;
};

export const MetricCard: React.FC<MetricCardProps> = ({
    icon: Icon,
    label,
    value,
}) => {
    return (
        <div className="">
            <p className="text-sm sm:text-base md:text-lg lg:text-xl font-semibold text-gray-400">{label}</p>
            <div className="flex items-center gap-2 text-white pt-5">
                <Icon className="w-[1em] h-[1em]" aria-hidden />
                <p className="text-sm sm:text-base md:text-lg lg:text-xl font-semibold text-gray-100">{value}</p>
            </div>
        </div>

    );
};
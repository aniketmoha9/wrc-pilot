import AnalysisLineCharts from "@/components/rally/fragments/analysisLineCharts"
import { useState, useMemo } from "react";

import {
    Accordion,
    AccordionItem
} from "@carbon/react";
import { StageItem, TelemetryDataPoint } from "@/client";
import "./styles/advancedGraphics.scss"

type AdvancedGraphics = {
    telemetryData?: TelemetryDataPoint[];
    stage?: StageItem;
};


function AdvancedGraphics({
    telemetryData,
    stage
}: AdvancedGraphics) {

    const [open, setOpen] = useState(false);

    return (
        <Accordion align="start" className="pt-5" size="lg">
            <AccordionItem
                title="Advanced Graphics"
                open={open} // für uncontrolled: weglassen oder einmalig `open` setzen
                onHeadingClick={({ isOpen }) => setOpen(isOpen)}
            >
                <AnalysisLineCharts telemetryData={telemetryData} stage={stage} />
            </AccordionItem>
        </Accordion>

    );
}
export default AdvancedGraphics;

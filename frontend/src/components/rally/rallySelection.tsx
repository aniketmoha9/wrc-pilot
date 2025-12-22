import { useMemo, useState, useEffect } from "react";
import { Dropdown, DropdownSkeleton, Button } from "@carbon/react";
import { UserAvatar, Checkmark } from "@carbon/icons-react";
import { DriversService, SeasonsService, StagesService, RalliesService, SeasonListResponse, RallyListResponse, StageListResponse, SeasonItem, RallyItem, StageItem, DriverListResponse, DriverItem } from "@/client";

type RallySelectionProps = {
    onRacerSelect?: (driver: DriverItem | null) => void;
    onFilterChange?: (filters: { rally?: RallyItem; stage?: StageItem; }) => void;
};

function RallySelection({ onRacerSelect, onFilterChange }: RallySelectionProps) {
    const [selections, setSelections] = useState<{
        season?: SeasonListResponse;
        rally?: RallyListResponse;
        stage?: StageListResponse;
    }>({});

    const [seasons, setSeasons] = useState<SeasonListResponse>([]);
    const [seasonSelection, setSeasonSelection] = useState<SeasonItem | null>(null);
    const [seasonsLoading, setSeasonsLoading] = useState<boolean>(false);

    const [rallies, setRallies] = useState<RallyListResponse[]>([]);
    const [rallySelection, setRallySelection] = useState<RallyItem | null>(null);
    const [ralliesLoading, setRalliesLoading] = useState<boolean>(false);

    const [stages, setStages] = useState<StageListResponse>([]);
    const [stageSelection, setStageSelection] = useState<StageItem | null>(null);
    const [stagesLoading, setStagesLoading] = useState<boolean>(false);

    useEffect(() => {
        let cancelled = false;
        setSeasonsLoading(true);
        (async () => {
            const data = await SeasonsService.getSeasons(); // returns Promise<Season[]>
            if (!cancelled) setSeasons(data);
            setSeasonsLoading(false);
        })();
        return () => { cancelled = true; };
    }, []);

    useEffect(() => {
        if (!seasonSelection) return;
        let cancelled = false;
        setRalliesLoading(true);
        (async () => {
            const data = await RalliesService.getRalliesBySeason({ seasonId: seasonSelection.id });
            if (!cancelled) {
                setRallies(data);
                setRallySelection(null);
                setStageSelection(null);
            }
            setRalliesLoading(false);
        })();
        return () => { cancelled = true; };
    }, [seasonSelection]);

    function getStageName(stage: StageItem) {
        // ToDO: This is a work around to notice the user that for these stages telemetry data is available!
        if (stage.name == "SS08" || stage.name == "SS11") {
            return stage.name + " Telemetry available"
        }
        return stage.name;
    }

    useEffect(() => {
        if (!rallySelection) return;
        let cancelled = false;
        setStagesLoading(true);
        (async () => {
            const data = await StagesService.getStagesByRally({ rallyId: rallySelection.id });
            if (!cancelled) {
                setStages(data); setStageSelection(null);
            }
            setStagesLoading(false);
        })();
        return () => { cancelled = true; };
    }, [rallySelection]);

    function onSelectionClick() {
        onFilterChange({ rally: rallySelection, stage: stageSelection })
    }

    return (
        <section className="max-w-none w-full pt-8">
            <form className="grid grid-cols-8 gap-4 w-full">
                <div key="season" className="selection-item sel-season col-span-3 ">
                    {seasonsLoading && (<DropdownSkeleton />)}
                    {!seasonsLoading && (
                        <Dropdown
                            id="season"
                            titleText="Season"
                            label={`Select season`}
                            items={seasons.seasons ? seasons.seasons : []}
                            selectedText={(selections as any)["season"] || "Choose an option"}
                            itemToString={(item) => (item ? String(item.year) : "")}
                            onChange={({ selectedItem }) => { setSeasonSelection(selectedItem) }}
                            size="sm"
                            disabled={!seasons?.seasons}
                        />
                    )}
                </div>
                <div key="rally" className="selection-item sel-rally col-span-5">
                    {(seasonsLoading || ralliesLoading) && (<DropdownSkeleton />)}
                    {!(seasonsLoading || ralliesLoading) && (
                        <Dropdown
                            id="rally"
                            titleText="Rally"
                            label={`Select rally`}
                            items={rallies.rallies ? rallies.rallies : []}
                            itemToString={(item) => (item ? String(item.name) : "")}
                            selectedText={(selections as any)["rally"] || "Choose an option"}
                            onChange={({ selectedItem }) => setRallySelection(selectedItem)}
                            size="sm"
                            disabled={!rallies?.rallies}
                        />
                    )}
                </div>
                <div key="stage" className="selection-item sel-stage col-span-5">
                    {(seasonsLoading || stagesLoading) && (<DropdownSkeleton />)}
                    {!(seasonsLoading || stagesLoading) && (
                        <Dropdown
                            id="stage"
                            titleText="Stages"
                            label={`Select stage`}
                            items={
                                stages.stages ? stages.stages : []
                            }
                            itemToString={(item) => (item ? getStageName(item) : "")}
                            selectedText={(selections as any)["stages"] || "Choose an option"}
                            onChange={({ selectedItem }) => setStageSelection(selectedItem)}
                            size="sm"
                            disabled={!stages?.stages}
                        />
                    )}
                </div>
                <div className="col-span-3 flex justify-end pt-6">
                    <Button size="sm" className="gap-2 h-4 w-full bg-[#6F6F6F]" color="#6F6F6F" onClick={onSelectionClick} disabled={!stageSelection}>
                        Select
                        <Checkmark size={20} className="shrink-0 text-white h-4 w-4 " aria-hidden="true" />
                    </Button>
                </div>
            </form>
        </section>
    );
}

export default RallySelection;
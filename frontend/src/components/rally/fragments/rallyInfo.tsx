import {
    Calendar,
    Trophy,
    RoadWeather,
    PanHorizontal,
    WatsonHealth3DCurveAutoColon,
    UserAdmin,
    AiLabel,
    Play

} from '@carbon/icons-react';
import { MetricCard } from './metricCard';
import { RallyInsight } from './rallyInsight';
import { RallyItem } from '@/client';

type RallyInfoProps = {
    rally?: RallyItem | null;
};


function RallyInfo({
    rally
}: RallyInfoProps) {

    return (
        <div className="pt-3">
            {/* Header */}

            <div className="flex items-center gap-2 text-2xl text-white">
                <WatsonHealth3DCurveAutoColon className="w-[1em] h-[1em]" aria-hidden />
                <span className="leading-none">Rally Analysis</span>
            </div>
            <div className="pt-5 grid grid-cols-8 gap-4 w-full">
                <div className="col-span-4">
                    <MetricCard
                        icon={Calendar}
                        label="Rally dates"
                        value={rally?.meta_data.date}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={RoadWeather}
                        label="Surface"
                        value={rally?.meta_data.surface_type}
                    />
                </div>

                <div className="col-span-4">
                    <MetricCard
                        icon={PanHorizontal}
                        label="Total route"
                        value={rally?.meta_data.total_distance_stages + " km"}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Trophy}
                        label="Winner Time"
                        value={rally?.meta_data.winner_time}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Trophy}
                        label="Rally Winner"
                        value={rally?.meta_data.winner_driver}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={Trophy}
                        label="Rally Team"
                        value={rally?.meta_data.winner_team}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={UserAdmin}
                        label="N° finishing"
                        value={rally?.meta_data.num_finishers}
                    />
                </div>
                <div className="col-span-4">
                    <MetricCard
                        icon={UserAdmin}
                        label="N° retirement/ DNF"
                        value={rally?.meta_data.num_retirements}
                    />
                </div>
            </div>

            <RallyInsight title={""} text={rally?.genai_summary} />
            <div className="pt-5 flex items-center gap-2 text-2xl text-blue-400">
                {/* Icon skaliert mit der Schriftgröße dank 1em */}

                <span className="leading-none">Watch it in Rally.TV</span>
                <Play className="w-[1em] h-[1em]" aria-hidden />
            </div>
        </div >
    );
}
export default RallyInfo;
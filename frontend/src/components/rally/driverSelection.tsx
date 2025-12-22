import { useMemo, useState, useEffect } from "react";
import { DropdownSkeleton, Search, Tooltip, FormLabel } from "@carbon/react";
import { UserAvatar } from "@carbon/icons-react";
import { DriversService, DriverListResponse, DriverItem } from "../../client";
import "./styles/driverSelection.scss";


type DriverSelectionProps = {
    onDriverSelect?: (driver: DriverItem | null) => void;
};

function DriverSelection({ onDriverSelect }: DriverSelectionProps) {

    const [query, setQuery] = useState("");

    const [drivers, setDrivers] = useState<DriverListResponse>([]);
    const [driverSelection, setDriverSelection] = useState<DriverItem | null>(null);
    const [driversLoading, setDriversLoading] = useState<boolean>(false);

    useEffect(() => {
        let cancelled = false;
        setDriversLoading(true);
        (async () => {
            const data = await DriversService.getDrivers(); // returns Promise<Season[]>
            if (!cancelled) setDrivers(data);
            setDriversLoading(false);
        })();
        return () => { cancelled = true; };
    }, []);

    const fetchedDrivers = useMemo(() => {
        if (!drivers) return null
        return drivers.drivers;
    }, [drivers?.drivers]);


    const filteredDrivers = useMemo(() => {
        const q = query.trim().toLowerCase();

        if (!q) return fetchedDrivers;

        return drivers.drivers.filter((r) => {
            if (!r?.meta_data?.full_name) return false;
            return r.meta_data.full_name.toLowerCase().includes(q)
        }
        );
    }, [query, fetchedDrivers]);

    function togglePerson(id: string) {
        setDriverSelection((prev) => {
            const next = new Set(prev);
            if (next.has(id)) {
                next.delete(id);
                // Notify parent that racer was deselected
                onDriverSelect?.(null);
            } else {
                // Clear any previous selections and select only this one
                next.clear();
                next.add(id);

                // Find the racer data and notify parent
                const foundDriver = fetchedDrivers?.find(r => r.id === id);
                if (foundDriver) {
                    // Transform the racer data to match the expected format using real API data
                    onDriverSelect?.(foundDriver);
                }
            }
            return next;
        });
    }

    return (
        <div class="grid grid-cols-8 gap-4 w-full">
            <div className="search-col col-span-8">
                <Search
                    id="search"
                    labelText="Search"
                    placeholder="Search drivers..."
                    size="sm"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    disabled={!drivers?.drivers}
                />
            </div>
            <div className="col-span-8">
                <label className="cds--label">Driver / Team</label>
                <div className="flex gap-2 tiny-scrollbar pb-1">
                    {driversLoading && (<DropdownSkeleton />)}
                    {!driversLoading && drivers?.drivers && filteredDrivers?.map((p) => (
                        <>
                            {/* Workaround to filter unwanted drivers! */}
                            {p.image_url && p?.meta_data?.about_text && (
                                <div className="inline-flex flex-col items-center leading-none">
                                    <button
                                        type="button"
                                        aria-pressed={driverSelection && driverSelection.has(p.id)}
                                        onClick={() => togglePerson(p.id)}
                                        className={`avatar ${driverSelection && driverSelection.has(p.id) ? "is-selected" : ""}`}
                                        style={
                                            p.image_url
                                                ? { backgroundImage: `url(${p.image_url})`, backgroundSize: "cover", backgroundPosition: "center" }
                                                : {}
                                        }
                                    >
                                        {!p.image_url && <UserAvatar size={20} aria-label={p?.meta_data?.full_name} />}
                                    </button>
                                    <span className="mt-0.2 text-xs text-gray-400">{p?.meta_data?.full_name}</span>
                                </div>
                            )
                            }
                        </>
                    ))}
                </div>
            </div>
        </div>
    );
}

export default DriverSelection;
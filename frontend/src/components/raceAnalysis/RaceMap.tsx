import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Tile } from '@carbon/react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { ZoomIn, ZoomOut, Maximize, Location } from '@carbon/icons-react';

import { StageItem } from '@/client';

function useWhenElementShown(elRef: React.RefObject<HTMLElement>, onShown: () => void) {
  useEffect(() => {
    const el = elRef.current;
    if (!el) return;

    const isShown = () => !!(el.offsetParent || el.getClientRects().length);
    let wasShown = isShown();

    const raf2 = (cb: () => void) => requestAnimationFrame(() => requestAnimationFrame(cb));

    // ResizeObserver — reacts to size changes
    const ro = new ResizeObserver(() => {
      const now = isShown();
      if (!wasShown && now) raf2(onShown);
      wasShown = now;
    });
    ro.observe(el);

    const io = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) raf2(onShown);
    }, { root: null, threshold: 0 });
    io.observe(el);

    const mo = new MutationObserver(() => {
      const now = isShown();
      if (!wasShown && now) raf2(onShown);
      wasShown = now;
    });
    mo.observe(el, { attributes: true, attributeFilter: ['class', 'style', 'hidden', 'aria-hidden'] });

    if (wasShown) raf2(onShown);

    return () => {
      ro.disconnect();
      io.disconnect();
      mo.disconnect();
    };
  }, [elRef, onShown]);
}

// Data types
interface TrackPoint { x: number; y: number; } // x=lon, y=lat


// Helper: convert API track_data to TrackPoint[]
const convertTrackDataToPoints = (trackData: any): TrackPoint[] => {
  const points: TrackPoint[] = [];
  try {
    if (trackData?.x && trackData?.y && typeof trackData.x === 'object' && typeof trackData.y === 'object') {
      const xIndices = Object.keys(trackData.x);
      const yIndices = Object.keys(trackData.y);
      const common = xIndices.filter((i) => yIndices.includes(i));
      for (const i of common) {
        const lat = parseFloat(trackData.y[i]);
        const lon = parseFloat(trackData.x[i]);
        if (Number.isFinite(lat) && Number.isFinite(lon) && lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180) {
          points.push({ x: lon, y: lat }); // store lon/lat
        }
      }
    } else if (Array.isArray(trackData)) {
      for (const p of trackData) {
        const x = parseFloat(p?.x ?? p?.longitude ?? p?.lng ?? 'NaN');
        const y = parseFloat(p?.y ?? p?.latitude ?? p?.lat ?? 'NaN');
        if (Number.isFinite(x) && Number.isFinite(y) && x >= -180 && x <= 180 && y >= -90 && y <= 90) {
          points.push({ x, y });
        }
      }
    }
  } catch (e) {
    // noop; return what we have
  }
  return points;
};

// Fix Leaflet default marker URLs
// @ts-expect-error leaflet private
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

interface RaceMapProps {
  stage: StageItem;
  className?: string;
  height?: string | number;
  /** Telemetry values aligned by index to the track. */
  telemetry?: any;
  sensorName?: string;
}

export const RaceMap: React.FC<RaceMapProps> = ({
  stage,
  className = '',
  height = '400px',
  telemetry,
  sensorName
}) => {
  const mapRef = useRef<HTMLDivElement>(null);
  const leafletMapRef = useRef<L.Map | null>(null);
  const trackLayerRef = useRef<L.Polyline | null>(null);
  const markersRef = useRef<L.LayerGroup | null>(null);
  const heatLayerRef = useRef<L.LayerGroup | null>(null as any);

  const [stageData, setStageData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showHeat, setShowHeat] = useState(false);

  // Initialize map
  useEffect(() => {
    if (!mapRef.current || leafletMapRef.current) return;

    const map = L.map(mapRef.current, {
      center: [60.1699, 24.9384],
      zoom: 10,
      zoomControl: false,
    });

    L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { attribution: '© OpenStreetMap contributors' }
    ).addTo(map);

    markersRef.current = L.layerGroup().addTo(map);

    leafletMapRef.current = map;

    return () => {
      if (leafletMapRef.current) {
        leafletMapRef.current.remove();
        leafletMapRef.current = null;
      }
    };
  }, []);

  // Prepare stage data
  useEffect(() => {
    if (!stage) {
      setStageData(null);
      return;
    }
    const trackPoints = convertTrackDataToPoints(stage.track_data);
    setStageData({ ...stage, track_points: trackPoints });
  }, [stage]);

  const triggerUpdate = () => {
    const map = leafletMapRef.current;
    const bounds = trackLayerRef.current?.getBounds();
    if (!map || !bounds) return;
    map.invalidateSize();
    map.fitBounds(bounds, { padding: [20, 20] });
    map.setView(map.getCenter(), map.getZoom(), { animate: false });
    setShowHeat(true);
  };

  // Render track + markers
  useEffect(() => {
    const map = leafletMapRef.current;
    const pts: TrackPoint[] | undefined = stageData?.track_points;
    if (!map || !pts?.length) return;

    // Clear existing track and markers
    if (trackLayerRef.current) map.removeLayer(trackLayerRef.current);
    markersRef.current?.clearLayers();

    // LatLng array — NOTE: Leaflet expects [lat, lng]
    const latLngs: L.LatLngExpression[] = pts.map((p) => [p.y, p.x]);

    // Polyline (track)
    const trackLine = L.polyline(latLngs, {
      color: '#98FB98',
      weight: 4,
      opacity: 0.85,
    });
    trackLayerRef.current = trackLine;
    trackLine.addTo(map);

    // Start/Finish markers
    if (latLngs.length > 0) {
      const start = latLngs[0] as L.LatLngTuple;
      const end = latLngs[latLngs.length - 1] as L.LatLngTuple;

      const startMarker = L.marker(start, {
        icon: L.divIcon({
          className: 'custom-marker start-marker',
          html: '<div style="background-color:#24a148;color:#fff;border-radius:50%;width:20px;height:20px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;">S</div>',
          iconSize: [20, 20],
          iconAnchor: [10, 10],
        }),
      }).bindPopup(`Start: ${stageData.name}`);

      const finishMarker = L.marker(end, {
        icon: L.divIcon({
          className: 'custom-marker finish-marker',
          html: '<div style="background-color:#da1e28;color:#fff;border-radius:50%;width:20px;height:20px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;">F</div>',
          iconSize: [20, 20],
          iconAnchor: [10, 10],
        }),
      }).bindPopup(`Finish: ${stageData.name}`);

      markersRef.current?.addLayer(startMarker);
      markersRef.current?.addLayer(finishMarker);
    }

    const bounds = trackLine.getBounds();
    map.fitBounds(bounds, { padding: [20, 20] });
  }, [stageData]);


  useEffect(() => {
    const map = leafletMapRef.current;
    // remove old layer (reuse ref for choropleth group)
    if (heatLayerRef.current && map) {
      map.removeLayer(heatLayerRef.current);
      heatLayerRef.current = null as any;
    }

    if (!map || !telemetry?.hasOwnProperty(sensorName) || !telemetry?.hasOwnProperty("lat") || !telemetry?.hasOwnProperty("lon") || !showHeat || !sensorName) return;

    const size = map.getSize();
    if (size.x <= 0 || size.y <= 0) { requestAnimationFrame(() => leafletMapRef.current?.invalidateSize()); return; }
    const colorOf = (t: number) => {
      t = Math.max(0, Math.min(1, t));
      const lerp = (a: number, b: number, u: number) => a + (b - a) * u, toHex = (n: number) => n.toString(16).padStart(2, '0');
      const mix = (c1: [number, number, number], c2: [number, number, number], u: number) =>
        `#${toHex(Math.round(lerp(c1[0], c2[0], u)))}${toHex(Math.round(lerp(c1[1], c2[1], u)))}${toHex(Math.round(lerp(c1[2], c2[2], u)))}`;
      // blue -> yellow -> red
      return t <= 0.5 ? mix([0, 0, 255], [255, 255, 0], t / 0.5) : mix([255, 255, 0], [255, 0, 0], (t - 0.5) / 0.5);
    };

    const maxValue = Math.max(...telemetry[sensorName])
    const minValue = Math.min(...telemetry[sensorName])

    let values = []
    const group = L.layerGroup();
    for (let i = 0; i < telemetry[sensorName].length - 1; i++) {
      if (
        !Number.isFinite(telemetry["lat"][i]) || !Number.isFinite(telemetry["lat"][i + 1]) ||
        !Number.isFinite(telemetry["lon"][i]) || !Number.isFinite(telemetry["lon"][i + 1]) ||
        !Number.isFinite(telemetry[sensorName][i]) || !Number.isFinite(telemetry[sensorName][i + 1])) {
        continue;
      }

      if (
        // ToDO: Somehow the data is not looking good here... 
        Math.abs(telemetry["lat"][i] - telemetry["lat"][i + 1]) > 0.1 ||
        Math.abs(telemetry["lon"][i] - telemetry["lon"][i + 1]) > 0.1
      ) {
        continue;
      }
      const t = (((telemetry[sensorName][i] + telemetry[sensorName][i + 1]) / 2.0) - minValue) / (maxValue - minValue);
      values.push(t)
      group.addLayer(L.polyline([[telemetry["lon"][i], telemetry["lat"][i]], [telemetry["lon"][i + 1], telemetry["lat"][i + 1]]], { color: colorOf(t), weight: 3, opacity: 0.9 }));
    }
    group.addTo(map);
    // @ts-ignore store as generic layer
    heatLayerRef.current = group;
  }, [telemetry, showHeat, mapRef]);

  // Controls
  const handleZoomIn = () => leafletMapRef.current?.zoomIn();
  const handleZoomOut = () => leafletMapRef.current?.zoomOut();
  const handleFitBounds = () => {
    if (trackLayerRef.current && leafletMapRef.current) {
      leafletMapRef.current.fitBounds(trackLayerRef.current.getBounds(), { padding: [20, 20] });
    }
  };
  const handleFullscreen = () => {
    if (mapRef.current?.requestFullscreen) mapRef.current.requestFullscreen();
  };

  useWhenElementShown(mapRef, triggerUpdate);

  return (
    <div className={`p-0 relative ${className}`}>
      <div ref={mapRef} className="w-full relative" style={{ height }}>
        {/* Loading overlay */}
        {loading && (
          <div className="absolute inset-0 bg-white/75 flex items-center justify-center z-[1000]">
            <div className="text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
              <p className="text-sm text-gray-600">Loading stage data...</p>
            </div>
          </div>
        )}

        {/* Error overlay */}
        {error && (
          <div className="absolute inset-0 bg-white/90 flex items-center justify-center z-[1000]">
            <div className="text-center p-4">
              <p className="text-red-600 mb-2">Error loading stage data</p>
              <p className="text-sm text-gray-600">{error}</p>
            </div>
          </div>
        )}

        {/* No stage selected */}
        {!stage && !loading && (
          <div className="absolute inset-0 bg-gray-50 flex items-center justify-center z-[1000]">
            <div className="text-center p-4">
              <Location size={48} className="mx-auto mb-4 text-gray-400" />
              <p className="text-gray-600 mb-2">Select a stage to view the track</p>
              <p className="text-sm text-gray-500">Choose a stage from the filters above</p>
            </div>
          </div>
        )}
      </div>

      {/* Map Controls */}
      <div className="absolute top-4 flex flex-col gap-2 z-[1000]">
        <button onClick={handleZoomIn} className="p-2 bg-black text-white shadow-md rounded hover:bg-gray-700 border" aria-label="Zoom in" title="Zoom in">
          <ZoomIn size={16} />
        </button>
        <button onClick={handleZoomOut} className="p-2 bg-black text-white shadow-md rounded hover:bg-gray-700 border" aria-label="Zoom out" title="Zoom out">
          <ZoomOut size={16} />
        </button>
        <button onClick={handleFitBounds} className="p-2 bg-black text-white shadow-md rounded hover:bg-gray-700 border disabled:opacity-50" aria-label="Fit to track" title="Fit to track" disabled={!trackLayerRef.current}>
          <Location size={16} />
        </button>
        <button onClick={handleFullscreen} className="p-2 bg-black text-white shadow-md rounded hover:bg-gray-700 border" aria-label="Fullscreen" title="Fullscreen">
          <Maximize size={16} />
        </button>
      </div>

      {/* Stage Info */}
      {stageData && (
        <div className="absolute bottom-4 left-4 bg-white/90 rounded p-3 shadow-md z-[1000]">
          <div className="text-xs text-gray-700 space-y-1">
            <h3 className="font-semibold text-sm mb-1">Stage {stageData.name}</h3>
          </div>
        </div>
      )}

    </div>
  );
};

export default RaceMap;

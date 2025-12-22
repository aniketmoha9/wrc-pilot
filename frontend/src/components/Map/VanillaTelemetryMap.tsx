import { useEffect, useRef } from 'react'
import L from 'leaflet'

/**
 * Represents a telemetry data point with GPS coordinates and optional metrics
 */
export interface TelemetryPoint {
  lat: number
  lon: number
  speed?: number
  throttle?: number
  brake?: number
  steering?: number
  elevation?: number
}

/**
 * Props for the VanillaTelemetryMap component
 */
export interface VanillaTelemetryMapProps {
  /** Array of telemetry points to display on the map */
  points: TelemetryPoint[]
  /** Token to trigger map reset and clear selections */
  resetToken?: number
  /** Callback fired when user selects a region on the map */
  onSelectionChange?: (startIndex?: number, endIndex?: number) => void
  /** Custom map container height (default: 100%) */
  height?: string
  /** Custom map container width (default: 100%) */
  width?: string
  /** Minimum height for the map container (default: 400px) */
  minHeight?: string
}

// Fix leaflet default markers
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
})

/**
 * A reusable Leaflet map component for displaying telemetry data with rectangle selection
 * 
 * Features:
 * - Displays GPS track as polyline
 * - Interactive rectangle selection for data filtering
 * - Automatic map bounds fitting
 * - Clean lifecycle management
 * - No React-Leaflet dependencies (vanilla Leaflet)
 * 
 * @param props - Component props
 * @returns JSX element containing the map
 */
export default function VanillaTelemetryMap({ 
  points, 
  onSelectionChange, 
  resetToken,
  height = '100%',
  width = '100%',
  minHeight = '400px'
}: VanillaTelemetryMapProps) {
  const mapContainer = useRef<HTMLDivElement>(null)
  const mapInstance = useRef<L.Map | null>(null)
  const polylineLayer = useRef<L.Polyline | null>(null)
  const currentRectangle = useRef<L.Rectangle | null>(null)
  const isDrawing = useRef(false)
  const startPoint = useRef<L.LatLng | null>(null)
  const tempRectangle = useRef<L.Rectangle | null>(null)

  // Initialize map
  useEffect(() => {
    if (!mapContainer.current || mapInstance.current) return

    // Ensure container has dimensions - delay initialization if needed
    const container = mapContainer.current
    
    if (container.offsetHeight === 0) {
      // Retry after a short delay to allow CSS to apply
      const retryTimeout = setTimeout(() => {
        if (container.offsetHeight > 0 && !mapInstance.current) {
          initializeMap()
        }
      }, 100)
      return () => clearTimeout(retryTimeout)
    }
    
    initializeMap()
    
    function initializeMap() {
      if (!mapContainer.current) return

      const map = L.map(mapContainer.current, {
      center: [0, 0],
      zoom: 2,
      zoomControl: true,
      scrollWheelZoom: true,
      doubleClickZoom: true,
      dragging: true
    })

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map)

    // Force map to invalidate size after a short delay
    setTimeout(() => {
      if (map) {
        map.invalidateSize()
      }
    }, 100)

    mapInstance.current = map
    }

    return () => {
      if (mapInstance.current) {
        mapInstance.current.remove()
        mapInstance.current = null
      }
    }
  }, [])

  // Update polyline when points change
  useEffect(() => {
    if (!mapInstance.current || points.length === 0) return

    const map = mapInstance.current

    // Remove existing polyline
    if (polylineLayer.current) {
      map.removeLayer(polylineLayer.current)
    }

    // Create new polyline
    const latlngs = points.map(p => [p.lat, p.lon] as [number, number])
    polylineLayer.current = L.polyline(latlngs, {
      color: '#0f62fe',
      weight: 3,
      opacity: 0.8
    }).addTo(map)

    // Fit bounds to polyline
    if (latlngs.length > 0) {
      const bounds = L.latLngBounds(latlngs)
      if (bounds.isValid()) {
        mapInstance.current.fitBounds(bounds)
      }
    }
  }, [points])

  // Handle reset token changes
  const prevResetToken = useRef<number | undefined>(undefined)
  useEffect(() => {
    if (!mapInstance.current) return


    // Only act if resetToken actually changed
    if (prevResetToken.current !== resetToken) {
      // Clear existing rectangle
      if (currentRectangle.current) {
        mapInstance.current.removeLayer(currentRectangle.current)
        currentRectangle.current = null
      }

      // Clear selection only when resetToken increases (indicating a real reset)
      if (resetToken && prevResetToken.current !== undefined && resetToken > prevResetToken.current && onSelectionChange) {
        onSelectionChange(undefined, undefined)
      }
      
      prevResetToken.current = resetToken
    }
  }, [resetToken])

  // Setup drawing functionality
  useEffect(() => {
    if (!mapInstance.current) return

    const map = mapInstance.current

    const handleMouseDown = (e: L.LeafletMouseEvent) => {
      if (isDrawing.current) return

      isDrawing.current = true
      startPoint.current = e.latlng

      // Remove existing rectangle
      if (currentRectangle.current) {
        map.removeLayer(currentRectangle.current)
        currentRectangle.current = null
      }

      // Disable map interactions
      map.dragging.disable()
      map.scrollWheelZoom.disable()
      map.getContainer().style.cursor = 'crosshair'

      e.originalEvent.preventDefault()
      e.originalEvent.stopPropagation()
    }

    const handleMouseMove = (e: L.LeafletMouseEvent) => {
      if (!isDrawing.current || !startPoint.current) return

      // Remove temp rectangle
      if (tempRectangle.current) {
        map.removeLayer(tempRectangle.current)
      }

      // Create new temp rectangle
      const bounds = L.latLngBounds(startPoint.current, e.latlng)
      tempRectangle.current = L.rectangle(bounds, {
        color: '#0f62fe',
        weight: 2,
        fillOpacity: 0.1,
        interactive: false
      }).addTo(map)
    }

    const handleMouseUp = (e: L.LeafletMouseEvent) => {
      if (!isDrawing.current || !startPoint.current) return

      isDrawing.current = false

      // Remove temp rectangle
      if (tempRectangle.current) {
        map.removeLayer(tempRectangle.current)
        tempRectangle.current = null
      }

      // Create final rectangle if area is meaningful
      const bounds = L.latLngBounds(startPoint.current, e.latlng)
      const p1 = map.latLngToContainerPoint(startPoint.current)
      const p2 = map.latLngToContainerPoint(e.latlng)
      const dx = Math.abs(p2.x - p1.x)
      const dy = Math.abs(p2.y - p1.y)


      if (dx > 5 && dy > 5) {
        currentRectangle.current = L.rectangle(bounds, {
          color: '#0f62fe',
          weight: 2,
          fillOpacity: 0.1,
          interactive: false
        }).addTo(map)

        // Find points within rectangle bounds
        const selectedIndices: number[] = []
        points.forEach((point, index) => {
          const latlng = L.latLng(point.lat, point.lon)
          if (bounds.contains(latlng)) {
            selectedIndices.push(index)
          }
        })

        // Call selection callback with found indices
        if (selectedIndices.length > 0 && onSelectionChange) {
          selectedIndices.sort((a, b) => a - b)
          const firstIndex = selectedIndices[0]
          const lastIndex = selectedIndices[selectedIndices.length - 1]
          onSelectionChange(firstIndex, lastIndex)
        } else if (onSelectionChange) {
          onSelectionChange(undefined, undefined)
        }
      }

      // Re-enable map interactions
      map.dragging.enable()
      map.scrollWheelZoom.enable()
      map.getContainer().style.cursor = ''
      startPoint.current = null
    }

    // Add event listeners
    map.on('mousedown', handleMouseDown)
    map.on('mousemove', handleMouseMove)
    map.on('mouseup', handleMouseUp)

    return () => {
      map.off('mousedown', handleMouseDown)
      map.off('mousemove', handleMouseMove)
      map.off('mouseup', handleMouseUp)
    }
  }, [points, onSelectionChange])

  return (
    <div style={{ position: 'relative', height, width, minHeight }}>
      <div 
        ref={mapContainer} 
        className="map-root"
        style={{ height: '100%', width: '100%' }}
      />
      <div
        style={{
          position: 'absolute',
          top: '10px',
          left: '10px',
          zIndex: 1000,
          background: 'white',
          padding: '5px',
          borderRadius: '3px',
          fontSize: '12px',
          boxShadow: '0 1px 5px rgba(0,0,0,0.4)',
          pointerEvents: 'none'
        }}
      >
        Click and drag to select area
      </div>
    </div>
  )
}

import React, { useMemo } from 'react'
import PropTypes from 'prop-types'
import { LineChart, ScatterChart } from '@carbon/charts-react'

// Carbon styles
import '@carbon/styles/css/styles.css'
import '@carbon/charts-react/styles.css'

/**
 * CarbonPlot
 * - Accepts X as seconds (numbers or strings incl. decimal comma)
 * - Adds a zoom slider (zoomBar.top)
 * - Internally maps seconds -> Date so Carbon zoom works (no getTime errors)
 * - Axis shows seconds again (relative or absolute; decimal or h:m:s)
 */
export default function CarbonPlot({
    xData = [], // seconds (number | string)
    yData = [], // numbers
    title = '',
    description = '',
    xLabel = 't (s)',
    yLabel = 'Y',
    chartType = 'line', // 'line' | 'scatter'
    height = '400px',
    relativeX = true, // show seconds relative to first sample
    secondsFormat = 'decimal', // 'decimal' | 'hms'
    decimalDigits = 3, // for decimal format
}) {
    // --- helpers ------------------------------------------------------------
    const toNumber = (v) => {
        if (typeof v === 'number') return v
        if (typeof v === 'string') {
            const cleaned = v.replace(',', '.').trim()
            const num = Number(cleaned)
            return Number.isFinite(num) ? num : NaN
        }
        return NaN
    }

    const formatSeconds = (s) => {
        if (!Number.isFinite(s)) return ''
        if (secondsFormat === 'decimal') {
            const f = typeof decimalDigits === 'number' ? Math.max(0, Math.min(6, decimalDigits)) : 3
            return s.toFixed(f)
        }
        // h:m:s(.ms) format
        const sign = s < 0 ? '-' : ''
        s = Math.abs(s)
        const whole = Math.floor(s)
        const frac = s - whole
        const hh = Math.floor(whole / 3600)
        const mm = Math.floor((whole % 3600) / 60)
        const ss = whole % 60
        const base = hh > 0
            ? `${hh}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`
            : `${mm}:${String(ss).padStart(2, '0')}`
        if (frac > 0) {
            const ms = Math.round(frac * 1000)
            if (ms > 0) return `${sign}${base}.${String(ms).padStart(3, '0')}`
        }
        return `${sign}${base}`
    }

    // --- data prep ----------------------------------------------------------
    const { data, tickFormatter, zoomDomain } = useMemo(() => {
        const n = Math.min(xData.length, yData.length)
        const pts = []
        if (n === 0) return { data: [], tickFormatter: () => '', zoomDomain: undefined }

        // Build pairs, skipping invalids but keeping index alignment for yData
        const pairs = []
        for (let i = 0; i < n; i++) {
            const s = toNumber(xData[i])
            const y = Number(yData[i])
            if (!Number.isFinite(s) || !Number.isFinite(y)) continue
            pairs.push([s, y])
        }
        if (pairs.length === 0) return { data: [], tickFormatter: () => '', zoomDomain: undefined }

        const seconds = pairs.map(p => p[0])
        const yvals = pairs.map(p => p[1])

        const minSec = Math.min(...seconds)
        const offset = relativeX ? minSec : 0 // if relative, start at 0

        let start = null
        let end = null

        for (let i = 0; i < pairs.length; i++) {
            const s = seconds[i]
            const y = yvals[i]
            const d = new Date((s - offset) * 1000)
            pts.push({ group: 'Series 1', x: d, y, xSec: s })
            if (!start || d < start) start = d
            if (!end || d > end) end = d
        }

        // If all times are identical, widen the domain slightly so the chart renders
        if (start && end && start.getTime() === end.getTime()) {
            end = new Date(end.getTime() + 1) // +1 ms
        }

        const tickFormatter = (v) => {
            const ms = v instanceof Date ? v.getTime() : new Date(v).getTime()
            if (!Number.isFinite(ms)) return ''
            const relSec = ms / 1000
            const shown = relativeX ? relSec : relSec + offset
            return formatSeconds(shown)
        }

        return {
            data: pts,
            tickFormatter,
            zoomDomain: start && end ? { start, end } : undefined,
        }
    }, [xData, yData, relativeX, secondsFormat, decimalDigits])

    // --- options ------------------------------------------------------------
    const options = useMemo(() => ({
        title,
        axes: {
            bottom: {
                title: xLabel,
                mapsTo: 'x',
                scaleType: 'time', // required for zoom bar
                ticks: { formatter: tickFormatter },
            },
            left: {
                title: yLabel,
                mapsTo: 'y',
                scaleType: 'linear',
            },
        },
        legend: { enabled: false },
        toolbar: {
            enabled: true,
            numberOfIcons: 4,
            controls: [
                { type: 'Reset zoom' },
                { type: 'Zoom in' },
                { type: 'Zoom out' },
            ],
        },
        zoomBar: { top: { enabled: true } },
        canvasZoom: { enabled: false },
        points: { enabled: chartType === 'scatter' },
        curve: chartType === 'line' ? 'curveLinear' : undefined,
        theme: 'g100',
        tooltip: { enabled: false }, // keep default, robust across versions
        height,
    }), [title, xLabel, yLabel, height, chartType, tickFormatter, zoomDomain])

    const ChartComponent = chartType === 'scatter' ? ScatterChart : LineChart

    return (
        <div className="carbon-plot w-full pb-5">
            <ChartComponent data={data} options={options} />
            {description && (
                <p style={{ marginTop: '1rem', fontSize: '0.875rem' }}>{description}</p>
            )}
        </div>
    )
}

CarbonPlot.propTypes = {
    xData: PropTypes.arrayOf(PropTypes.oneOfType([PropTypes.number, PropTypes.string])).isRequired,
    yData: PropTypes.arrayOf(PropTypes.number).isRequired,
    title: PropTypes.string,
    description: PropTypes.string,
    xLabel: PropTypes.string,
    yLabel: PropTypes.string,
    chartType: PropTypes.oneOf(['line', 'scatter']),
    height: PropTypes.string,
    relativeX: PropTypes.bool,
    secondsFormat: PropTypes.oneOf(['decimal', 'hms']),
    decimalDigits: PropTypes.number,
}

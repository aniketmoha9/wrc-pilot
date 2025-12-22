import os
import json
import numpy as np
import pandas as pd
import dash
from dash import Dash, Output, Input, State, html, dcc
import dash_bootstrap_components as dbc
import dash_leaflet as dl
import plotly.express as px

app = Dash(__name__, external_stylesheets=[dbc.themes.COSMO])

# --- Load data ---
DRIVE_CSV = "drive.csv"
if os.path.exists(DRIVE_CSV):
    drive = pd.read_csv(DRIVE_CSV)
else:
    drive = pd.DataFrame()

# Robustness: only numeric and non-NaN values for lat/lon
if not drive.empty:
    if not {"lat", "lon"}.issubset(drive.columns):
        # Minimal structure
        drive = pd.DataFrame(
            columns=["time_s", "lat", "lon", "speed_kph", "throttle", "brake"])
    else:
        drive["lat"] = pd.to_numeric(drive.get("lat"), errors="coerce")
        drive["lon"] = pd.to_numeric(drive.get("lon"), errors="coerce")
        drive = drive.dropna(subset=["lat", "lon"]).reset_index(drop=True)
else:
    drive = pd.DataFrame(
        columns=["time_s", "lat", "lon", "speed_kph", "throttle", "brake"])  # empty

# Arrays / position lists
drive_positions = drive[["lat", "lon"]
                        ].values.tolist() if not drive.empty else []
drive_lat = drive["lat"].values if "lat" in drive.columns else np.array([])
drive_lon = drive["lon"].values if "lon" in drive.columns else np.array([])

center = [float(np.nanmean(drive_lat)) if drive_lat.size else 50.0,
          float(np.nanmean(drive_lon)) if drive_lon.size else 8.0]

# --- UI ---
map_component = dl.Map(
    id="map",
    center=center,
    zoom=14,
    zoomControl=True,
    dragging=True,
    style={"height": "70vh", "width": "100%", "borderRadius": "12px"},
    children=[
        dl.TileLayer(),
        dl.Polyline(id="drive-track", positions=drive_positions,
                    color="red", weight=3, opacity=0.9),

        # FeatureGroup without 'key' - we remove shapes via draw.geojson
        dl.FeatureGroup(id="draw-group", children=[
            dl.EditControl(
                id="draw",
                position="topleft",
                draw={
                    "rectangle": {"shapeOptions": {"color": "green"}},
                    "polyline": False,
                    "polygon": False,
                    "circle": False,
                    "marker": False,
                    "circlemarker": False,
                },
                edit={"edit": False, "remove": True},
            ),
        ]),

        # Custom layers for visualizing the selection (independent of Leaflet-internal shapes)
        dl.LayerGroup(id="sel-rect-layer"),
        dl.Polyline(id="sel-track", positions=[],
                    color="green", weight=6, opacity=0.9),
        dl.LayerGroup(id="sel-pins"),
    ],
)

right_panel = dbc.Card(
    dbc.CardBody([
        html.H5(
            "Telemetry in rectangle (including first & last point)", className="mb-3"),
        dbc.Row([
            dbc.Col(dbc.Card(dbc.CardBody([
                html.Div("First coordinate", className="text-muted small"),
                html.H5(id="first-text", children="-")
            ])), md=6),
            dbc.Col(dbc.Card(dbc.CardBody([
                html.Div("Last coordinate", className="text-muted small"),
                html.H5(id="last-text", children="-")
            ])), md=6),
        ], className="mb-2"),
        dbc.Row([
            dbc.Col(dbc.Card(dbc.CardBody([
                html.Div("Time span", className="text-muted small"),
                html.H5(id="sel-time", children="-")
            ])), md=4),
            dbc.Col(dbc.Card(dbc.CardBody([
                html.Div("Distance", className="text-muted small"),
                html.H5(id="sel-dist", children="-")
            ])), md=4),
            dbc.Col(dbc.Card(dbc.CardBody([
                html.Div("Top speed", className="text-muted small"),
                html.H5(id="sel-top", children="-")
            ])), md=4),
        ], className="mb-2"),
        dcc.Tabs(id="tabs", value="tab-speed", children=[
            dcc.Tab(label="Speed", value="tab-speed"),
            dcc.Tab(label="Throttle/Brake", value="tab-inputs"),
            dcc.Tab(label="Steering angle", value="tab-steer"),
            dcc.Tab(label="Elevation profile", value="tab-elev"),
        ]),
        dcc.Graph(id="fig-main", style={"height": "48vh"}),
        dbc.Button("Download segment as CSV", id="btn-dl",
                   size="sm", color="primary", className="mt-2"),
        dcc.Download(id="dl-seg"),
        dcc.Store(id="sel-range", data=None),  # [first_i, last_i]
        html.Hr(),
        html.Details([
            html.Summary("Show debug info"),
            html.Div("Triggered / Counters", className="text-muted small"),
            html.Pre(id="debug-ctx", style={"maxHeight": "18vh", "overflow": "auto",
                     "background": "#111", "color": "#0f0", "padding": "8px"}),
            html.Div("Last feature / Bounds / Indices",
                     className="text-muted small"),
            html.Pre(id="debug-last", style={"maxHeight": "24vh", "overflow": "auto",
                     "background": "#111", "color": "#0f0", "padding": "8px"}),
        ]),
    ]), className="shadow-sm"
)

app.layout = dbc.Container([
    html.H4("Box selection by drag & release"),
    html.Div("Click the rectangle icon in the toolbar (top left), then drag & release.",
             className="text-muted"),
    dbc.Row([
        dbc.Col(map_component, md=6),
        dbc.Col(right_panel, md=6)
    ], className="mt-3"),
], fluid=True)

# --- Helpers ---


def _edit_control():
    """Re-mount toolbar (optional); shapes are also cleared via draw.geojson."""
    return dl.EditControl(
        id="draw",
        position="topleft",
        draw={
            "rectangle": {"shapeOptions": {"color": "green"}},
            "polyline": False,
            "polygon": False,
            "circle": False,
            "marker": False,
            "circlemarker": False,
        },
        edit={"edit": False, "remove": True},
    )


def hav_km(lat1, lon1, lat2, lon2):
    """Haversine distance between two lat/lon pairs in kilometers."""
    from math import radians, sin, cos, atan2, sqrt
    R = 6371.0088
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2*atan2(sqrt(1-a), sqrt(a))
    return R * c


def path_length_km(lat_arr, lon_arr):
    """Total path length from arrays of lat/lon in kilometers."""
    if len(lat_arr) < 2:
        return 0.0
    total = 0.0
    for i in range(1, len(lat_arr)):
        total += hav_km(lat_arr[i-1], lon_arr[i-1], lat_arr[i], lon_arr[i])
    return total


def _make_figure(segment: pd.DataFrame, tab: str):
    """Create a Plotly figure for the given tab and selection."""
    base = drive
    title = {
        "tab-speed": "Speed (km/h)",
        "tab-inputs": "Throttle / Brake (0-1)",
        "tab-steer": "Steering angle (°)",
        "tab-elev": "Elevation profile (m)",
    }[tab]

    def ensure_col(df, col):
        return df if col in df.columns else df.assign(**{col: np.nan})

    if tab == "tab-speed":
        base = ensure_col(base, "speed_kph")
        fig = px.line(base, x="time_s", y="speed_kph", title=title)
        if len(segment) > 1:
            segment = ensure_col(segment, "speed_kph")
            hi = px.line(segment, x="time_s", y="speed_kph").data[0]
            hi.update(line=dict(width=4))
            fig.add_trace(hi)
    elif tab == "tab-inputs":
        base = ensure_col(base, "throttle")
        base = ensure_col(base, "brake")
        fig = px.line(base, x="time_s", y=["throttle", "brake"], title=title)
        if len(segment) > 1:
            segment = ensure_col(segment, "throttle")
            segment = ensure_col(segment, "brake")
            for tr in px.line(segment, x="time_s", y=["throttle", "brake"]).data:
                tr.update(line=dict(width=4))
                fig.add_trace(tr)
    elif tab == "tab-steer":
        base = ensure_col(base, "steering_deg")
        fig = px.line(base, x="time_s", y="steering_deg", title=title)
        if len(segment) > 1:
            segment = ensure_col(segment, "steering_deg")
            hi = px.line(segment, x="time_s", y="steering_deg").data[0]
            hi.update(line=dict(width=4))
            fig.add_trace(hi)
    else:
        base = ensure_col(base, "elev_m")
        fig = px.line(base, x="time_s", y="elev_m", title=title)
        if len(segment) > 1:
            segment = ensure_col(segment, "elev_m")
            hi = px.line(segment, x="time_s", y="elev_m").data[0]
            hi.update(line=dict(width=4))
            fig.add_trace(hi)

    fig.update_layout(margin=dict(l=40, r=20, t=50, b=40), height=480)
    return fig


EMPTY_FC = {"type": "FeatureCollection", "features": []}

# --- Combined callback ---


@app.callback(
    Output("sel-rect-layer", "children"),
    Output("sel-pins", "children"),
    Output("sel-track", "positions"),
    Output("first-text", "children"),
    Output("last-text", "children"),
    Output("sel-time", "children"),
    Output("sel-dist", "children"),
    Output("sel-top", "children"),
    Output("sel-range", "data"),
    Output("fig-main", "figure"),
    Output("draw-group", "children"),
    Output("debug-ctx", "children"),
    Output("debug-last", "children"),
    Output("draw", "geojson"),              # NEW: actively clear drawn shapes
    Input("draw", "geojson"),
    Input("tabs", "value"),
    State("sel-range", "data"),
    prevent_initial_call=True,
)
def update_selection_and_figure(geojson, tab, sel_range):
    from dash import callback_context as ctx
    prop_id = (ctx.triggered[0]["prop_id"] if ctx.triggered else "")

    def to_json(obj):
        try:
            return json.dumps(obj, ensure_ascii=False, indent=2, default=str)
        except Exception:
            return str(obj)

    # Tab change: only re-render figure, keep drawn shapes untouched (geojson no_update)
    if prop_id.startswith("tabs."):
        if sel_range and len(sel_range) == 2 and not drive.empty:
            first_i, last_i = sel_range
            seg = drive.iloc[first_i:last_i+1].copy()
            sel_positions = seg[["lat", "lon"]].values.tolist()
        else:
            seg = drive.iloc[:0]
            sel_positions = []
        fig = _make_figure(seg, tab)
        debug_ctx = to_json({"prop_id": prop_id, "features": None})
        return (dash.no_update, dash.no_update, sel_positions, dash.no_update, dash.no_update,
                dash.no_update, dash.no_update, dash.no_update, dash.no_update, fig,
                [_edit_control()],  # keep toolbar consistent
                debug_ctx, dash.no_update,
                dash.no_update)

    # GeoJSON change (draw/edit/delete)
    features = (geojson or {}).get(
        "features", []) if isinstance(geojson, dict) else []
    debug_ctx = to_json({"prop_id": prop_id, "features_len": len(features)})

    # No shapes -> reset and also clear Leaflet for safety
    if len(features) == 0:
        empty_fig = _make_figure(drive.iloc[:0], tab)
        return [], [], [], "-", "-", "-", "-", "-", None, empty_fig, \
               [_edit_control()], debug_ctx, to_json(
                   {"event": "no-features"}), EMPTY_FC

    # Use only the last rectangle
    feat = features[-1]
    geom = feat.get("geometry", {})
    if geom.get("type") != "Polygon":
        empty_fig = _make_figure(drive.iloc[:0], tab)
        return [], [], [], "-", "-", "-", "-", "-", None, empty_fig, \
               [_edit_control()], debug_ctx, to_json(
                   {"event": "non-polygon"}), EMPTY_FC

    coords = geom.get("coordinates", [])
    if not coords:
        empty_fig = _make_figure(drive.iloc[:0], tab)
        return [], [], [], "-", "-", "-", "-", "-", None, empty_fig, \
               [_edit_control()], debug_ctx, to_json(
                   {"event": "no-coordinates"}), EMPTY_FC

    ring = coords[0]  # [[lon, lat], ...]
    lats = [pt[1] for pt in ring]
    lons = [pt[0] for pt in ring]
    lat_min, lat_max = float(min(lats)), float(max(lats))
    lon_min, lon_max = float(min(lons)), float(max(lons))

    # Show rectangle on our own layer (slightly transparent)
    rect = dl.Rectangle(
        bounds=[[lat_min, lon_min], [lat_max, lon_max]],
        color="green", weight=2, opacity=0.9, fill=True, fillOpacity=0.1
    )

    if drive.empty:
        empty_fig = _make_figure(drive.iloc[:0], tab)
        return [rect], [], [], "-", "-", "-", "-", "-", None, empty_fig, \
               [_edit_control()], debug_ctx, to_json(
                   {"event": "no-drive-data"}), EMPTY_FC

    mask = (drive["lat"].between(lat_min, lat_max)) & (
        drive["lon"].between(lon_min, lon_max))
    idx = np.flatnonzero(mask.values)

    if idx.size == 0:
        empty_fig = _make_figure(drive.iloc[:0], tab)
        debug_last = to_json({"event": "empty-selection",
                              "bounds": [lat_min, lat_max, lon_min, lon_max]})
        # Keep our transparent rectangle for visualization; also clear Leaflet-Draw
        return [rect], [], [], "(No points inside rectangle)", "-", "-", "-", "-", None, empty_fig, \
               [_edit_control()], debug_ctx, debug_last, EMPTY_FC

    first_i, last_i = int(idx[0]), int(idx[-1])
    first_pos = [float(drive.loc[first_i, "lat"]),
                 float(drive.loc[first_i, "lon"])]
    last_pos = [float(drive.loc[last_i,  "lat"]),
                float(drive.loc[last_i,  "lon"])]

    pins = [
        dl.Marker(position=first_pos, children=[dl.Tooltip("First point")]),
        dl.Marker(position=last_pos,  children=[dl.Tooltip("Last point")]),
    ]

    first_txt = f"{first_pos[0]:.6f}, {first_pos[1]:.6f} (Index {first_i})"
    last_txt = f"{last_pos[0]:.6f}, {last_pos[1]:.6f} (Index {last_i})"

    seg = drive.iloc[first_i:last_i+1].copy()
    sel_positions = seg[["lat", "lon"]].values.tolist()

    # KPIs
    if "time_s" in seg.columns and seg.shape[0] > 0 and pd.notna(seg["time_s"]).any():
        t = float(seg["time_s"].iloc[-1]) - float(seg["time_s"].iloc[0])
        time_txt = f"{t:.1f} s"
    else:
        time_txt = "-"

    dist_km = path_length_km(
        seg["lat"].values, seg["lon"].values) if seg.shape[0] > 1 else 0.0
    dist_txt = f"{dist_km*1000:.0f} m" if seg.shape[0] > 1 else "0 m"

    if "speed_kph" in seg.columns and pd.notna(seg["speed_kph"]).any():
        top = float(seg["speed_kph"].max())
        top_txt = f"{top:.1f} km/h"
    else:
        top_txt = "-"

    fig = _make_figure(seg, tab)
    debug_last = to_json({
        "event": "geojson-update",
        "bounds": [lat_min, lat_max, lon_min, lon_max],
        "idx_len": int(idx.size),
        "first_i": first_i, "last_i": last_i,
        "first_pos": first_pos, "last_pos": last_pos,
    })

    # IMPORTANT: Clear Leaflet-Draw so the previous rectangle disappears
    return [rect], pins, sel_positions, first_txt, last_txt, time_txt, dist_txt, top_txt, \
           [first_i, last_i], fig, [_edit_control()], debug_ctx, debug_last, EMPTY_FC


# Download the selected segment
@app.callback(
    Output("dl-seg", "data"),
    Input("btn-dl", "n_clicks"),
    State("sel-range", "data"),
    prevent_initial_call=True,
)
def download_seg(_n, sel_range):
    if not sel_range or len(sel_range) != 2:
        return dcc.send_data_frame(pd.DataFrame().to_csv, "selection.csv", index=False)
    first_i, last_i = sel_range
    seg = drive.iloc[first_i:last_i+1].copy()
    return dcc.send_data_frame(seg.to_csv, "selection.csv", index=False)


if __name__ == "__main__":
    app.run(debug=True)

from scipy.ndimage import gaussian_filter1d
import numpy as np
import pandas as pd
import gpxpy
from math import radians, cos, sin, atan2, sqrt, isfinite, atan, degrees

# =========================
# Config (tweak as you like)
# =========================
GPX_FILE = "./data/Rally-de-Portugal-2019/amarante.gpx"   # local GPX file
HZ = 10.0         # sampling frequency (10 Hz)
DT = 1.0 / HZ
MASS_KG = 1250.0       # car mass (Rally2-ish)
WHEELBASE_M = 2.6          # for steering estimate (bicycle model)
MAX_SPEED_KPH = 170.0        # stage top speed
MAX_SPEED_MS = MAX_SPEED_KPH / 3.6

# Longitudinal limits (gravel-ish, adjust to taste)
MAX_ACCEL_MS2 = 5.0          # full throttle straight-line accel
MAX_BRAKE_MS2 = -9.0         # full brake decel (negative)

# Lateral grip (sets corner speed)
MAX_LAT_G = 0.95         # ~0.95 g on gravel with good tires
G = 9.81

# Resistances
C_RR = 0.02         # rolling resistance coefficient (gravel)
RHO_AIR = 1.225        # kg/m^3
CD_A = 0.80         # CdA (drag area) m^2

# Controller
LOOKAHEAD_MIN_M = 30.0         # lookahead distance for corner preview
LOOKAHEAD_TIME = 2.0          # or v*2s, whichever larger
KP_THROTTLE = 0.6          # proportional controller gains
KP_BRAKE = 0.9
SPEED_TOL_MS = 0.5          # deadband for speed target

# ==================================
# Utility: load GPX and prep geometry
# ==================================


def load_gpx_points(gpx_path):
    with open(gpx_path, "r", encoding="utf-8") as f:
        gpx = gpxpy.parse(f)
    pts = []
    for trk in gpx.tracks:
        for seg in trk.segments:
            for p in seg.points:
                pts.append((p.latitude, p.longitude, p.elevation or 0.0))
    if len(pts) < 3:
        raise ValueError("GPX must have at least 3 points.")
    return np.array(pts)  # (N, 3) lat, lon, elev


def ll_to_local_xy(latlon, lat0=None, lon0=None):
    # Simple local tangent plane (equirectangular) in meters
    R = 6371000.0
    lat = np.radians(latlon[:, 0])
    lon = np.radians(latlon[:, 1])
    if lat0 is None:
        lat0 = lat[0]
    if lon0 is None:
        lon0 = lon[0]
    x = (lon - lon0) * R * np.cos(lat0)
    y = (lat - lat0) * R
    return np.column_stack([x, y])


def segment_lengths_xy(xy):
    d = np.sqrt(np.sum(np.diff(xy, axis=0)**2, axis=1))
    # Remove degenerate zero-length segments robustly
    d = np.where(d < 1e-6, 1e-6, d)
    return d


def cumulative_s(ds):
    s = np.concatenate([[0.0], np.cumsum(ds)])
    return s

# Curvature + radius via 3-point circumcircle (robust for small noise)


def curvature_radius(xy):
    N = xy.shape[0]
    R = np.full(N, np.inf)
    sign = np.zeros(N)

    # Use middle-point curvature
    for i in range(1, N-1):
        x1, y1 = xy[i-1]
        x2, y2 = xy[i]
        x3, y3 = xy[i+1]
        a = np.hypot(x2-x1, y2-y1)
        b = np.hypot(x3-x2, y3-y2)
        c = np.hypot(x3-x1, y3-y1)
        # Heron / circumradius
        s = (a + b + c) / 2.0
        area = max(s*(s-a)*(s-b)*(s-c), 0.0)
        if area < 1e-12 or a*b*c < 1e-12:
            R[i] = np.inf
            sign[i] = 0.0
            continue
        A = sqrt(area)
        Ri = (a*b*c) / (4.0*A)
        # Signed curvature via cross product sign
        cross = (x2-x1)*(y3-y1) - (y2-y1)*(x3-x1)
        sgn = np.sign(cross)  # + left curve, - right (depending on axis)
        R[i] = Ri
        sign[i] = sgn
    # Copy neighbors for ends
    R[0], R[-1] = R[1], R[-2]
    sign[0], sign[-1] = sign[1], sign[-2]
    return R, sign


def interpolate_along_s(S, s_query, arr):
    """
    Interpolate array 'arr' (len N) defined at cumulative arc-length S (len N)
    for query positions s_query (len M).
    Linear between points.
    """
    idx = np.searchsorted(S, s_query, side="right") - 1
    idx = np.clip(idx, 0, len(S)-2)
    s0 = S[idx]
    s1 = S[idx+1]
    t = np.clip((s_query - s0) / (s1 - s0 + 1e-12), 0.0, 1.0)
    return (1-t)*arr[idx] + t*arr[idx+1], idx, t

# ======================
# Physics helper methods
# ======================


def corner_speed_from_radius(R):
    if not isfinite(R) or R <= 0:
        return MAX_SPEED_MS  # straight or invalid -> no limit from lateral
    return sqrt(MAX_LAT_G * G * R)


def resistive_accel(v_ms, grade):
    # grade > 0 uphill; downhill negative
    a_roll = C_RR * G * np.sign(v_ms)          # ~constant rolling loss
    a_drag = (RHO_AIR * CD_A) * (v_ms**2) / (2.0 * MASS_KG)
    # v component cancels; grade = dz/ds (slope)
    a_grade = grade * G
    # total opposing acceleration (always >=0 when moving uphill / drag positive)
    return a_roll + a_drag + a_grade


def steering_from_radius(R, sign_curv):
    if not isfinite(R) or R <= 0:
        return 0.0
    # bicycle model: delta ~ arctan(L/R)
    delta = atan(WHEELBASE_M / R)
    return degrees(delta) * (1.0 if sign_curv >= 0 else -1.0)


# ======================
# Load & preprocess GPX
# ======================
pts = load_gpx_points(GPX_FILE)            # lat, lon, elev
ll = pts[:, :2]
elev = pts[:, 2]
xy = ll_to_local_xy(ll)                   # meters in local frame

ds = segment_lengths_xy(xy)              # per-segment distances
S = cumulative_s(ds)                    # cumulative arc-length (len N)
total_len = S[-1]

# Smooth elevation a bit to avoid wild grade noise (optional)
elev_smooth = gaussian_filter1d(elev, sigma=2)

# Curvature radius & sign per node
R_nodes, sign_nodes = curvature_radius(xy)

# ======================
# Simulation loop (10 Hz)
# ======================
time_s = []
s_track = []
lat_out = []
lon_out = []
elev_out = []
speed_kph = []
throttle = []
brake = []
steer_deg = []
long_g = []
lat_g = []

s = 0.0           # current arc-length along route
v = 0.0           # current speed (m/s)
t = 0.0

while s < total_len:
    # Lookahead for target speed
    lookahead_m = max(LOOKAHEAD_MIN_M, v * LOOKAHEAD_TIME)
    s_future = min(s + lookahead_m, total_len)

    # Query curvature radius at current & future window
    # (sample a few points and take the min corner speed)
    sample_positions = np.linspace(s, s_future, 15)
    _, idx_samples, _ = interpolate_along_s(S, sample_positions, S)
    R_sample = R_nodes[idx_samples]
    v_corner_limits = np.array(
        [corner_speed_from_radius(Ri) for Ri in R_sample])
    v_target = min(MAX_SPEED_MS, np.nanmin(v_corner_limits))

    # Local slope (grade = dz/ds)
    # interpolate elevation at s and s+1m
    (z_now, _, _) = interpolate_along_s(S, np.array([s]), elev_smooth)
    (z_a, _, _) = interpolate_along_s(S, np.array(
        [min(s+1.0, total_len-1e-6)]), elev_smooth)
    grade = float((z_a - z_now) / 1.0)  # dz/ds

    # Resistive accel at current v
    a_resist = resistive_accel(v, grade)

    # Simple P-controllers for throttle & brake
    err = v_target - v
    thr_cmd = 0.0
    brk_cmd = 0.0
    if err > SPEED_TOL_MS:
        thr_cmd = np.clip(KP_THROTTLE * err /
                          (MAX_ACCEL_MS2 * LOOKAHEAD_TIME), 0.0, 1.0)
        brk_cmd = 0.0
    elif err < -SPEED_TOL_MS:
        brk_cmd = np.clip(KP_BRAKE * (-err) /
                          (abs(MAX_BRAKE_MS2) * LOOKAHEAD_TIME), 0.0, 1.0)
        thr_cmd = 0.0

    # Net longitudinal accel (include resistances)
    a_long = thr_cmd * MAX_ACCEL_MS2 + brk_cmd * MAX_BRAKE_MS2 - a_resist

    # Apply lateral cap at current point too (emergency brake if overspeed)
    (_, idx_now, _) = interpolate_along_s(S, np.array([s]), S)
    idx_now = int(idx_now[0])
    R_now = R_nodes[idx_now]
    v_lat_cap = corner_speed_from_radius(R_now)
    if v > v_lat_cap:
        # Override to brake to grip limit
        brk_cmd = 1.0
        thr_cmd = 0.0
        a_long = MAX_BRAKE_MS2 - a_resist

    # Integrate speed & clamp
    v = max(0.0, min(v + a_long * DT, MAX_SPEED_MS))

    # Advance along track by arc-length
    s = min(s + max(v, 0.01) * DT, total_len)

    # Interpolate position/elevation/heading/steering at new s
    (lat_interp, idx_here, tau) = interpolate_along_s(
        S, np.array([s]), pts[:, 0])
    (lon_interp, _,     _) = interpolate_along_s(S, np.array([s]), pts[:, 1])
    (elev_interp, _,    _) = interpolate_along_s(S, np.array([s]), elev_smooth)

    # Steering from radius (signed)
    idx_here = int(idx_here[0])
    steer = steering_from_radius(R_nodes[idx_here], sign_nodes[idx_here])

    # Telemetry outputs
    time_s.append(t)
    s_track.append(s)
    lat_out.append(float(lat_interp))
    lon_out.append(float(lon_interp))
    elev_out.append(float(elev_interp))
    speed_kph.append(v * 3.6)
    throttle.append(float(thr_cmd))
    brake.append(float(brk_cmd))
    steer_deg.append(float(steer))
    long_g.append(a_long / G)
    # lateral g from current radius (bounded)
    if isfinite(R_now) and R_now > 0:
        lat_g.append(min((v*v)/(R_now*G), MAX_LAT_G) *
                     (1.0 if sign_nodes[idx_now] >= 0 else -1.0))
    else:
        lat_g.append(0.0)

    # step time
    t += DT

# Build DataFrame
df = pd.DataFrame({
    "time_s": time_s,
    "lat": lat_out,
    "lon": lon_out,
    "elev_m": elev_out,
    "speed_kph": speed_kph,
    "throttle": throttle,     # 0..1
    "brake": brake,           # 0..1
    "steering_deg": steer_deg,
    "long_g": long_g,
    "lat_g": lat_g
})

df.to_csv("rally_physics.csv", index=False)
print("Saved rally_physics.csv with", len(df), "rows")


def smooth_track(latitudes, longitudes, window_size=5):
    """Simple moving average smoothing for GPS points."""
    lat_smooth = np.convolve(latitudes, np.ones(
        window_size)/window_size, mode='valid')
    lon_smooth = np.convolve(longitudes, np.ones(
        window_size)/window_size, mode='valid')
    return lat_smooth, lon_smooth


# Extract track
track_df = df[["lat", "lon", "elev_m"]].copy()

# Smooth
lat_s, lon_s = smooth_track(track_df["lat"].values, track_df["lon"].values)
elev_s = track_df["elev_m"].iloc[:len(lat_s)].values

# Save smoothed track
track_smooth_df = pd.DataFrame({
    "lat": lat_s,
    "lon": lon_s,
    "elev_m": elev_s
})
track_smooth_df.to_csv("track_only.csv", index=False)
print("Smoothed track saved to track_only.csv")

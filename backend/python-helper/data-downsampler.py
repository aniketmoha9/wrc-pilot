#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV → LTTB-Downsampling → Array-JSON (oder CSV)
- Mehrere Y-Spalten via --y-cols
- Auswahl der Downsampling-Indizes anhand einer Referenzspalte (--ref-col)
- Einheitliche X-Indizes für alle Y-Spalten
- Wunschformat: { x_col: [...], y1: [...], y2: [...], ... }

Beispiele:
  python downsample_multi.py in.csv out.json --x-col time --y-cols ch1 ch2 ch3 --points 5 --parse-datetime --format arrayjson
  python downsample_multi.py in.csv out.csv  --x-col x    --y-cols y1 y2       --points 5 --format csv
"""
import argparse
import json
import math
from typing import List, Tuple

import numpy as np
import pandas as pd


def lttb_indices(x: np.ndarray, y: np.ndarray, threshold: int) -> np.ndarray:
    """
    LTTB – gibt die ausgewählten INDIZES zurück (bezogen auf x/y, die sortiert sein sollten).
    Quelle: Algorithmus nach Sveinn Steinarsson (2013), hier indexbasiert implementiert.
    """
    n = len(x)
    if n == 0:
        return np.array([], dtype=int)
    if threshold >= n:
        return np.arange(n, dtype=int)
    if threshold < 3:
        # Mindestens 3 Punkte für sinnvolle Form
        threshold = 3

    idxs = np.empty(threshold, dtype=int)
    idxs[0] = 0
    idxs[-1] = n - 1

    bucket_size = (n - 2) / (threshold - 2)
    a = 0  # Index des zuletzt gewählten Punkts

    # Vorberechnung kumulativer Summen für schnelle Mittelwerte
    x_cum = np.cumsum(x, dtype=float)
    y_cum = np.cumsum(y, dtype=float)

    def range_mean(i_start: int, i_end: int) -> Tuple[float, float]:
        # Mittelwert auf [i_start, i_end) (halb-offen), mit Clamps
        i_start = max(0, i_start)
        i_end = max(i_start + 1, min(n, i_end))
        cnt = i_end - i_start
        sx = x_cum[i_end - 1] - (x_cum[i_start - 1] if i_start > 0 else 0.0)
        sy = y_cum[i_end - 1] - (y_cum[i_start - 1] if i_start > 0 else 0.0)
        return sx / cnt, sy / cnt

    out_pos = 1
    for i in range(0, threshold - 2):
        # Bereich dieses Buckets
        range_offs = int(math.floor(i * bucket_size)) + 1
        range_to = int(math.floor((i + 1) * bucket_size)) + 1
        range_to = min(range_to, n - 1)

        # Bereich des nächsten Buckets (für Durchschnittspunkt)
        avg_start = int(math.floor((i + 1) * bucket_size)) + 1
        avg_end = int(math.floor((i + 2) * bucket_size)) + 1
        avg_end = min(avg_end, n - 1)
        avg_x, avg_y = range_mean(avg_start, avg_end)

        ax = x[a]
        ay = y[a]

        # Suche im aktuellen Bucket den Punkt mit größter Dreiecksfläche
        idx_best = range_offs
        max_area = -1.0
        for idx in range(range_offs, range_to):
            px = x[idx]
            py = y[idx]
            area = abs((ax - avg_x) * (py - ay) -
                       (ax - px) * (avg_y - ay)) * 0.5
            if area > max_area:
                max_area = area
                idx_best = idx

        idxs[out_pos] = idx_best
        out_pos += 1
        a = idx_best

    return idxs


def main():
    ap = argparse.ArgumentParser(
        description="Downsample mehrere Spalten mit LTTB auf gemeinsame Indizes.")
    ap.add_argument("input", help="Eingabe-CSV")
    ap.add_argument("output", help="Ausgabe-Datei (.json oder .csv)")
    ap.add_argument("--x-col", required=True,
                    help="Spaltenname für X (z. B. time)")
    ap.add_argument("--y-cols", nargs="+", required=True,
                    help="Eine oder mehrere Y-Spalten")
    ap.add_argument("--ref-col", default=None,
                    help="Referenzspalte für LTTB (Default: erste Y-Spalte)")
    ap.add_argument("--points", type=int, default=5,
                    help="Zielanzahl Punkte (Default: 5)")
    ap.add_argument("--parse-datetime", action="store_true",
                    help="X als Datetime parsen (ISO/Unix ms/sec)")
    ap.add_argument("--format", choices=["arrayjson", "csv"], default=None,
                    help="Ausgabeformat (Standard: aus Dateiendung abgeleitet)")
    ap.add_argument("--drop-na", action="store_true",
                    help="Zeilen mit NaN in X oder Y verwerfen (sonst Fehler bei Non-Numerics)")
    args = ap.parse_args()

    df = pd.read_csv(args.input)

    cols_needed = [args.x_col] + args.y_cols
    for c in cols_needed:
        if c not in df.columns:
            raise SystemExit(
                f"Spalte '{c}' fehlt. Verfügbar: {list(df.columns)}")

    # Optional NaNs entfernen
    if args.drop_na:
        df = df.dropna(subset=cols_needed)

    # X in numerische Achse überführen (für LTTB), Original für Ausgabe merken
    x_orig = df[args.x_col].copy()

    if args.parse_datetime:
        # Versuche: ISO → ns → s
        try:
            x_dt = pd.to_datetime(
                x_orig, utc=True, infer_datetime_format=True, errors="raise")
            x_num = (x_dt.view("int64") / 1e9).astype(float)
            x_is_dt = True
        except Exception:
            # Vielleicht Unix ms/s im CSV
            x_num = pd.to_numeric(x_orig, errors="raise").astype(float)
            # Heuristik: große Zahlen → wahrscheinlich ms → zu s normalisieren
            if x_num.max() > 1e12:
                x_num = (x_num / 1000.0).astype(float)
            x_is_dt = False
    else:
        x_num = pd.to_numeric(x_orig, errors="raise").astype(float)
        x_is_dt = False

    # Sortierung nach X (stabil)
    order = np.argsort(x_num.values, kind="mergesort")
    df_sorted = df.iloc[order].reset_index(drop=True)
    x_num_sorted = x_num.iloc[order].to_numpy()

    # Referenzspalte wählen
    ref = args.ref_col or args.y_cols[0]
    if ref not in args.y_cols:
        raise SystemExit(f"--ref-col '{ref}' ist nicht in --y-cols enthalten.")

    # Y numerisch machen
    for yc in args.y_cols:
        df_sorted[yc] = pd.to_numeric(df_sorted[yc], errors="raise")

    y_ref = df_sorted[ref].to_numpy(dtype=float)

    # Indizes via LTTB auf der Referenz
    k = max(3, int(args.points))
    sel = lttb_indices(x_num_sorted, y_ref, k)

    # Auswahl auf alle Spalten anwenden
    out_df = df_sorted.iloc[sel, [df_sorted.columns.get_loc(
        args.x_col)] + [df_sorted.columns.get_loc(y) for y in args.y_cols]]

    # Ausgabeformat bestimmen
    out_fmt = args.format
    if out_fmt is None:
        out_fmt = "arrayjson" if args.output.lower().endswith(".json") else "csv"

    if out_fmt == "csv":
        out_df.to_csv(args.output, index=False)
    else:
        # Gewünschtes Array-JSON:
        # { x_col: [...], y1: [...], y2: [...], ... }
        if args.parse_datetime and x_is_dt:
            # in ISO-Strings ausgeben
            x_series = pd.to_datetime((x_num_sorted[sel]), unit="s", utc=True).tz_convert(
                None).astype(str).tolist()
        else:
            x_series = out_df[args.x_col].astype(object).tolist()

        obj = {args.x_col: x_series}
        for yc in args.y_cols:
            obj[yc] = out_df[yc].astype(float).tolist()

        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)

    print(
        f"Fertig: {len(df)} → {len(out_df)} Punkte (Referenz: {ref}) in {args.output}")


if __name__ == "__main__":
    main()

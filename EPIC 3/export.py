#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 14:36:49 2026

@author: darjasvincicka
                  fernandasandoval
"""



import csv
import numpy as np

from astropy.io import fits


# ============================================================
# EXPORT PLOT
# ============================================================

def export_plot(fig, file_path):
    """
    Save a plot as an image or vector graphics file.

    Supported formats:
        SVG, PDF, PNG, JPEG
    """

    fig.savefig(
        file_path,
        dpi=400,
        facecolor=fig.get_facecolor(),
        edgecolor="none"
    )


# ============================================================
# EXPORT EPHEMERIS RESULTS
# ============================================================

def export_results(results, file_path, planet_name,
                   latitude, longitude, elevation):
    """
    Export planetary ephemeris results to CSV or FITS.
    """

    if not results:
        raise ValueError("No ephemeris results available for export.")

    if file_path.lower().endswith(".fits"):

        dt_str = [str(t) for t in results['datetime']]
        max_len = max((len(s) for s in dt_str), default=20)

        cols = [
            fits.Column(
                name="DATETIME",
                format=f"{max_len}A",
                array=np.array(dt_str)
            ),
            fits.Column(
                name="RA",
                format="D",
                unit="deg",
                array=np.asarray(results['RA'], dtype=float)
            ),
            fits.Column(
                name="DEC",
                format="D",
                unit="deg",
                array=np.asarray(results['DEC'], dtype=float)
            ),
            fits.Column(
                name="ALTITUDE",
                format="D",
                unit="deg",
                array=np.asarray(results['altitude'], dtype=float)
            ),
            fits.Column(
                name="AZIMUTH",
                format="D",
                unit="deg",
                array=np.asarray(results['azimuth'], dtype=float)
            ),
            fits.Column(
                name="MAGNITUDE",
                format="D",
                unit="mag",
                array=np.asarray(results['magnitude'], dtype=float)
            ),
            fits.Column(
                name="SOLAR_ELONGATION",
                format="D",
                unit="deg",
                array=np.asarray(results['solar_elongation'], dtype=float)
            ),
        ]

        hdr = fits.Header()
        hdr["TARGET"] = planet_name
        hdr["OBSLAT"] = float(latitude)
        hdr["OBSLON"] = float(longitude)
        hdr["OBSELEV"] = float(elevation)

        fits.HDUList([
            fits.PrimaryHDU(header=hdr),
            fits.BinTableHDU.from_columns(cols)
        ]).writeto(file_path, overwrite=True)

    else:

        with open(file_path, mode="w", newline="", encoding="utf-8") as f:

            writer = csv.writer(f)

            writer.writerow([
                "datetime",
                "RA",
                "DEC",
                "altitude",
                "azimuth",
                "magnitude",
                "solar_elongation"
            ])

            for i in range(len(results['datetime'])):

                writer.writerow([
                    results['datetime'][i],
                    results['RA'][i],
                    results['DEC'][i],
                    results['altitude'][i],
                    results['azimuth'][i],
                    results['magnitude'][i],
                    results['solar_elongation'][i]
                ])


# ============================================================
# EXPORT FAVOURABLE OBSERVING PERIODS
# ============================================================

def export_periods(periods, file_path, planet_name,
                   latitude, longitude, elevation):
    """
    Export favourable observing periods to CSV or FITS.
    """

    if not periods:
        raise ValueError("No favourable observing periods available.")

    if file_path.lower().endswith(".fits"):

        starts = [str(p['start']) for p in periods]
        ends = [str(p['end']) for p in periods]

        max_len = max(
            (max(len(s), len(e)) for s, e in zip(starts, ends)),
            default=20
        )

        cols = [
            fits.Column(
                name="PERIOD",
                format="J",
                array=np.arange(1, len(starts) + 1)
            ),
            fits.Column(
                name="START",
                format=f"{max_len}A",
                array=np.array(starts)
            ),
            fits.Column(
                name="END",
                format=f"{max_len}A",
                array=np.array(ends)
            ),
        ]

        hdr = fits.Header()
        hdr["TARGET"] = planet_name
        hdr["OBSLAT"] = float(latitude)
        hdr["OBSLON"] = float(longitude)
        hdr["OBSELEV"] = float(elevation)

        fits.HDUList([
            fits.PrimaryHDU(header=hdr),
            fits.BinTableHDU.from_columns(cols)
        ]).writeto(file_path, overwrite=True)

    else:

        with open(file_path, mode="w", newline="", encoding="utf-8") as f:

            writer = csv.writer(f)
            writer.writerow(["period", "start", "end"])

            for i, period in enumerate(periods, start=1):
                writer.writerow([
                    i,
                    period['start'],
                    period['end']
                ])

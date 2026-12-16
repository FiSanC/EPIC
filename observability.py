"""
EPIC – Observability Module

Evaluates planetary observability and identifies favourable observing periods.

Authors:

    Darja Svincicka
    Fernanda Sandoval
"""


#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np

from config import (
    MIN_ALTITUDE,
    MIN_SOLAR_ELONGATION,
    MAX_SUN_ALTITUDE
)


# ============================================================
# OBSERVABILITY EVALUATION
# ============================================================

def evaluate_observability(results,
                           sun_altitude,
                           min_altitude=MIN_ALTITUDE,
                           min_elongation=MIN_SOLAR_ELONGATION,
                           max_sun_altitude=MAX_SUN_ALTITUDE):
    """
    Evaluate the observability of a planet over a given time interval.

    Observability criteria:
        Planet altitude >= minimum altitude
        Solar elongation >= minimum elongation
        Sun altitude <= maximum Sun altitude

    Parameters:
        results: Dictionary containing planetary ephemerides
        sun_altitude: Array containing the Sun's altitude
        min_altitude: Minimum acceptable planetary altitude (degrees)
        min_elongation: Minimum solar elongation (degrees)
        max_sun_altitude: Maximum acceptable solar altitude (degrees)

    Returns:
        List of favorable observing periods.
    """

    altitude = np.asarray(results['altitude'], dtype=float)
    elongation = np.asarray(results['solar_elongation'], dtype=float)
    sun_altitude = np.asarray(sun_altitude, dtype=float)
    time = results['datetime']

    # Check that all ephemeris arrays have the same length
    if not (
        len(altitude) == len(elongation) == len(sun_altitude) == len(time)
    ):
        raise ValueError(
            "Planetary and solar ephemeris arrays must have the same length."
        )

    if len(time) == 0:
        return []

    # Evaluate all observability criteria
    favourable = (
        (altitude >= min_altitude) &
        (elongation >= min_elongation) &
        (sun_altitude <= max_sun_altitude)
    )

    favourable_periods = []
    start = None

    for i in range(len(favourable)):

        if favourable[i] and start is None:
            start = i

        elif not favourable[i] and start is not None:

            favourable_periods.append({
                'start': time[start],
                'end': time[i - 1],
                'altitude': altitude[start:i],
                'solar_elongation': elongation[start:i]
            })

            start = None

    # Check whether the final observation is favourable
    if start is not None:

        favourable_periods.append({
            'start': time[start],
            'end': time[-1],
            'altitude': altitude[start:],
            'solar_elongation': elongation[start:]
        })

    return favourable_periods

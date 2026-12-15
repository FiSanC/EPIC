#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 14:18:09 2026

@author: darjasvincicka
                  fernandasandoval
"""

from zoneinfo import ZoneInfo


# ============================================================
# OBJECTS IMPORTED FROM JPL HORIZONS
# ============================================================

PLANETS = [
    'Mercury',
    'Venus',
    'Mars',
    'Jupiter',
    'Saturn',
    'Uranus',
    'Neptune'
]

# IDs from the JPL Horizons database
PLANET_IDS = {
    'Mercury': '199',
    'Venus': '299',
    'Mars': '499',
    'Jupiter': '599',
    'Saturn': '699',
    'Uranus': '799',
    'Neptune': '899',
    'Sun': '10'
}


# ============================================================
# DEFAULT OBSERVER LOCATION (NICE, FRANCE)
# ============================================================

DEFAULT_LOCATION = {
    'latitude': 43.7102,
    'longitude': 7.2620,
    'elevation': 10
}

DEFAULT_TIMEZONE_NAME = 'Europe/Paris'
DEFAULT_TIMEZONE = ZoneInfo(DEFAULT_TIMEZONE_NAME)


# ============================================================
# DEFAULT OBSERVATION INTERVAL
# ============================================================

DEFAULT_STEP = '30m'


# ============================================================
# OBSERVABILITY CRITERIA
# ============================================================

MIN_ALTITUDE = 30                  # deg
MIN_SOLAR_ELONGATION = 30          # deg
MAX_SUN_ALTITUDE = -10             # deg


# ============================================================
# OBSERVABILITY MODES
# ============================================================

SEARCH_DAYS = 7
TONIGHT_START_HOUR = 18
TONIGHT_END_HOUR = 6

OBSERVATION_MODES = {
    '1': 'Observe tonight',
    '2': f'Find best observing period (next {SEARCH_DAYS} days)',
    '3': 'Custom time interval'
}

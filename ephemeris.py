"""
EPIC – Ephemeris Module

Retrieves planetary ephemerides from NASA JPL Horizons
for the selected observer location and time interval.

Authors:
    Darja Svincicka
    Fernanda Sandoval
"""


import numpy as np
import astropy.units as u

from astroquery.jplhorizons import Horizons
from datetime import timezone

from config import PLANET_IDS


# ============================================================
# OBSERVER LOCATION
# ============================================================

def create_observer_location(latitude, longitude, elevation):
    """
    Define the observer's location for JPL Horizons.

    Parameters:
        latitude: Observer's latitude in degrees
        longitude: Observer's longitude in degrees
        elevation: Observer's elevation in meters
    """

    return {
        'lon': longitude * u.deg,
        'lat': latitude * u.deg,
        'elevation': (elevation / 1000) * u.km
    }


# ============================================================
# TIME CONVERSION
# ============================================================

def convert_to_utc(start_dt, stop_dt):
    """
    Convert the observer's local time to UTC.

    Parameters:
        start_dt: Start datetime with timezone information
        stop_dt: Stop datetime with timezone information
    """

    if start_dt.tzinfo is None or stop_dt.tzinfo is None:
        raise ValueError("Both dates must include timezone information.")

    if stop_dt <= start_dt:
        raise ValueError("Stop time must be later than start time.")

    start_utc = start_dt.astimezone(timezone.utc)
    stop_utc = stop_dt.astimezone(timezone.utc)

    # Format dates for JPL Horizons
    start = start_utc.strftime('%Y-%m-%d %H:%M')
    stop = stop_utc.strftime('%Y-%m-%d %H:%M')

    return start, stop


# ============================================================
# EPHEMERIS OF PLANETS
# ============================================================

def calculate_planet_position(planet_name, start_dt, stop_dt, step,
                              latitude, longitude, elevation):
    """
    Ephemeris of a planet over a given time interval.

    Parameters:
        planet_name: Name of the planet
        start_dt: Start date and time
        stop_dt: End date and time
        step: Time step between calculations
        latitude: Observer's latitude in degrees
        longitude: Observer's longitude in degrees
        elevation: Observer's elevation in meters
    """

    if planet_name not in PLANET_IDS or planet_name == 'Sun':
        raise ValueError(f"Unsupported target planet: {planet_name}")

    if not step:
        raise ValueError("Time step cannot be empty.")

    observer_location = create_observer_location(
        latitude, longitude, elevation
    )

    # Convert observer's local time to UTC
    start, stop = convert_to_utc(start_dt, stop_dt)

    # Create a request for the selected planet
    planet = Horizons(
        id=PLANET_IDS[planet_name],
        location=observer_location,
        epochs={
            'start': start,
            'stop': stop,
            'step': step
        }
    )

    # Retrieve the planetary data
    data = planet.ephemerides()

    if len(data) == 0:
        raise ValueError(f"No ephemeris data returned for {planet_name}.")

    results = {
        'planet': str(data['targetname'][0]),
        'datetime': [str(t) for t in data['datetime_str']],
        'RA': np.asarray(data['RA'], dtype=float),
        'DEC': np.asarray(data['DEC'], dtype=float),
        'altitude': np.asarray(data['EL'], dtype=float),
        'azimuth': np.asarray(data['AZ'], dtype=float),
        'distance_earth': np.asarray(data['delta'], dtype=float),
        'distance_sun': np.asarray(data['r'], dtype=float),
        'magnitude': np.asarray(data['V'], dtype=float),
        'solar_elongation': np.asarray(data['elong'], dtype=float),
    }

    return results


# ============================================================
# SUN ALTITUDE
# ============================================================

def calculate_sun_altitude(start_dt, stop_dt, step,
                           latitude, longitude, elevation):

    # Observer location
    observer_location = create_observer_location(
        latitude, longitude, elevation
    )

    # Convert local time to UTC
    start, stop = convert_to_utc(start_dt, stop_dt)

    # Request Sun ephemerides
    sun = Horizons(
        id=PLANET_IDS['Sun'],
        location=observer_location,
        epochs={
            'start': start,
            'stop': stop,
            'step': step
        }
    )

    data = sun.ephemerides()

    if len(data) == 0:
        raise ValueError("No solar ephemeris data returned.")

    return np.asarray(data['EL'], dtype=float)

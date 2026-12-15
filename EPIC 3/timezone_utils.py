#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 14:18:09 2026

@author: darjasvincicka
                 fernandasandoval
"""
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from timezonefinder import TimezoneFinder

# ============================================================

# TIMEZONE DETECTION

# ============================================================

class TimezoneResolver:

    """Resolve the local timezone from geographic coordinates."""

    def __init__(self):

        self.tf = TimezoneFinder()

    def resolve(self, latitude: float, longitude: float) -> str:

        """

        Determine the IANA timezone using geographic coordinates.

        Parameters:

            latitude: Observer's latitude in degrees

            longitude: Observer's longitude in degrees

        Returns:

            IANA timezone name (e.g. 'Europe/Paris')

        Raises:

            ValueError: If coordinates are invalid or no timezone is found.

        """

        if not -90 <= latitude <= 90:

            raise ValueError("Latitude must be between -90 and 90 degrees.")

        if not -180 <= longitude <= 180:

            raise ValueError("Longitude must be between -180 and 180 degrees.")

        tz_name = self.tf.timezone_at(

            lng=longitude,

            lat=latitude

        )

        if tz_name is None:

            raise ValueError(

                "Could not determine the timezone for these coordinates. "

                "Please enter a valid IANA timezone manually."

            )

        # Verify that the timezone is supported by zoneinfo

        try:

            ZoneInfo(tz_name)

        except ZoneInfoNotFoundError:

            raise ValueError(

                f"Timezone '{tz_name}' is not available on this system."

            )

        return tz_name

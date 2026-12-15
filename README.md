# EPIC

Ephemeris for Planetary Identification and Calculation


About

Epic is a tool created to retrieve ephemerides of planets in the solar system.

EPIC is released by Fernanda Sandoval and Darja Svincicka as a final project for the Astronomical Software Engineer course of the MASS program. 

This app is written in python, so to use it is necessary to have installed Python3.10 or superior and some libraries are required:
+ numpy
+ matplotlib
+ astropy
+ astroquery
+ timezonefinder

The code is organized in a modular format:

__**EPIC/**__
  - gui.py
    - Principal graphic interface 
  - config.py
    - Import objects from JLP HOrizons
    - Defines default location, timezone and Observation interval
    - Defines the 3 possible observabiliy modes inside the app
  - ephemeris.py
    - Defines the observer location to use JLP horizon and calculate the ephemeris
    - Calculate the ephemeris of each planet, start and end time, time step and the observer location
    - Calculate the sun altitude using the observer location and start/end time and time step 
  - export.py
    - Define the different exportation options for plots and tables (svg,pdf,png,jpeg, csv, fits)
  - main.py
    - Callable to open the app
  - observability.py
    - Evaluates the observability of a planet over a given interval and returns a list of favorable observing periods
  - timezone_utils.py
    - Resolve the local timezone from geographic coordinates using latitude and longitude returning the IANA timezone name (e.g. Europe/Paris) and raises error if the coordinates are invalid or a timezone is not found
  - visualization.py
    - Visualization of the different plot options (2D time series and 3D sky trajectory) 
  - README.md
    - Project documentation
  

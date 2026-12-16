# EPIC

*Ephemeris for Planetary Identification and Calculation*

---

## About

EPIC is a Python-based application designed to retrieve planetary ephemerides from the NASA JPL Horizons System and assist users in planning observations of Solar System planets.

The application provides planetary ephemeris data, visualisations of apparent planetary motion, and identifies favourable observing periods based on selected observing criteria.

EPIC was developed by Fernanda Sandoval and Darja Svincicka as a final project for the Astronomical Software Engineering course of the Erasmus Mundus Joint Master’s programme in Astrophysics and Space Science (MASS).

⸻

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
### In order to run:
- Open the App in a Python terminal using main.py
- To calculate the ephemerides:
  1. Select a planet of the given list
  2. Select between 3 observation modes:
    - Observe tonight: Obtain one observation window
    - Find the best observation period: Look for the best observation windows in the next 7 days
    - Custom time interval: Look for the best observation windows in a given range.
  3. For each of the modes is necessary to choose a time step, this can be given in minutes (m) or hours (h) taking care of not mix the elements (e.g. 1h30m is not accepted by the app but 90m is)
  4. Provide observer coordinates:
    - Default: Use the default coordinates located in Nice, France
    - Custom Location: The observer should compute the desired coordinates
    - The timezone is automatically calculated once the location is selected
  5. Calculate Ephemerides to calculate and provide the data.
- Once the user input the necessary information for the program to calculate is possible to visualize information:
  1. Visualization: Once the user press "Calculate ephemerides" the software provide plots with information for a interval of time and location given by the user. For the Sky trajectory, the software provides a single plot with the trajectory followed by the planet, showing the initial and final Alt/Az coordinates.
  2. Best observing periods: Once the user press "Calculate ephemerides" the software display the best periods to observe the planet on a determined time interval.
  3. Planetary ephemeris: Once the user press "Calculate ephemerides" the software display the information available about the planet on a determined time interval 

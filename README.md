# EPIC

*Ephemeris for Planetary Identification and Calculation*

---

## About

EPIC is a Python-based application designed to retrieve planetary ephemerides from the NASA JPL Horizons System and assist users in planning observations of Solar System planets.

The application provides planetary ephemeris data, visualisations of apparent planetary motion, and identifies favourable observing periods based on selected observing criteria.

EPIC was developed by Fernanda Sandoval and Darja Svincicka as a final project for the Astronomical Software Engineering course of the Erasmus Mundus Joint Master’s programme in Astrophysics and Space Science (MASS).

---

## Main Features

- Retrieval of planetary ephemerides from NASA JPL Horizons.
- Evaluation of planetary observability and identification of favourable observing periods.
- 2D and 3D visualisation of planetary motion.
- Export of numerical data and graphical results.
- Automatic time zone detection based on geographical coordinates.

---

## Requirements

- Python 3.12 or newer.
- An internet connection.
- Required Python packages listed in `requirements.txt`.

---


## Project Structure

The code is organised into a modular structure, with separate Python modules responsible for different application functionalities.

EPIC/



* gui.py
    * Implements the main graphical user interface.
* config.py
    * Defines the default observing location, time zone and observation interval.
    * Stores the three available observing modes and default configuration parameters.
* ephemeris.py
    * Retrieves planetary ephemerides from NASA JPL Horizons.
    * Calculates planetary positions for the selected time interval, time step and observer location.
    * Calculates the Sun’s altitude for the selected observing location and time interval.
* observability.py
    * Evaluates the observability of a planet over a given time interval.
    * Identifies and returns favourable observing periods.
* visualization.py
    * Generates the available graphical representations, including 2D time-series plots and 3D sky trajectories.
* export.py
    * Provides export options for numerical data and graphical results.
    * Supports SVG, PDF, PNG, JPEG, CSV and FITS formats.
* main.py
    * Application entry point used to launch the software.
* timezone_utils.py
    * Determines the local time zone from geographical coordinates (latitude and longitude).
    * Returns the corresponding IANA time zone name (e.g. Europe/Paris).
* requirements.txt
    * Lists the Python packages required to run the application.

---

## Data Source

EPIC retrieves planetary ephemerides from the [NASA JPL Horizons System](https://ssd.jpl.nasa.gov/horizons/).

---

## Documentation

For installation instructions and detailed guidance on using the application, see the [User Manual](USER_MANUAL.md).

---

## Authors

Fernanda Sandoval and Darja Svincicka


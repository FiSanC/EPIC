# EPIC

![EPIC banner](https://github.com/user-attachments/assets/b1751c7b-5052-4c6f-8c57-43076694c8c1)

*Ephemeris for Planetary Identification and Calculation*

---

## About

EPIC is a software tool that helps researchers and astronomers plan observations of Solar System planets. Users can select a planet, a time interval and their geographical location. The program retrieves ephemeris data and checks the observing conditions, taking into account the planet’s altitude, its angular distance from the Sun and the Sun’s altitude. Based on these conditions, it finds suitable periods for observation.

The results, including ephemeris data, observing periods and plots of the planet’s apparent motion, are shown in the application.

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

The code is organised into separate Python modules, each responsible for a specific part of the application.

```text
EPIC/
│
├── gui.py
│   Contains the main graphical interface of EPIC.
│
├── config.py
│   Stores default settings, planet IDs and observing criteria.
│
├── ephemeris.py
│   Retrieves planetary data from NASA JPL Horizons.
│   Retrieves the Sun's altitude.
│
├── observability.py
│   Checks whether a planet is suitable for observation.
│   Finds favourable observing periods.
│
├── visualization.py
│   Creates 2D plots and 3D views of planetary motion.
│
├── export.py
│   Exports numerical data and graphs.
│   Supports SVG, PDF, PNG, JPEG, CSV and FITS formats.
│
├── main.py
│   Launches the EPIC application.
│
├── timezone_utils.py
│   Finds the local time zone using geographic coordinates.
│
└── requirements.txt
    Lists the Python packages needed to run EPIC.

```
---

## Data Source

EPIC retrieves planetary ephemerides from the [NASA JPL Horizons System](https://ssd.jpl.nasa.gov/horizons/).

---

## Documentation

For installation instructions and detailed guidance on using the application, see the [User Manual](USER_MANUAL.md).

---

## Authors

Fernanda Sandoval and Darja Svincicka


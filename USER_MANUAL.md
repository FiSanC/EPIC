# EPIC – User Manual

*Ephemeris for Planetary Identification and Calculation*

---

## 1. Introduction

EPIC is a software tool designed to assist researchers and astronomers in planning observations of Solar System planets.

This manual provides instructions for installing, launching and operating the application.

## 2. System Requirements

To run EPIC, the following are required:

* Python 3.12 or newer.
* An internet connection for retrieving ephemeris data.
* The Python packages listed in   `requirements.txt`.

## 3. Installation

### 3.1 Downloading the Software

Download the EPIC repository from GitHub by selecting Code → Download ZIP.

Alternatively, the repository can be cloned using Git:

```bash
git clone YOUR_REPOSITORY_LINK
```

### 3.2 Installing Dependencies

Open a terminal and navigate to the EPIC project directory.

Install the required Python packages by running:

```bash
pip install -r requirements.txt
```

## 4. Running EPIC

To launch the application, navigate to the project directory and execute:

```bash
python main.py
```

The EPIC graphical user interface will open.

## 5. Using the Application

### 5.1 Planet Selection

Select the Solar System planet you want to observe from the available list.

### 5.2 Selecting an Observing Mode

EPIC provides three observing modes:

- **Observe Tonight:** Identifies an observing window for the current night.
- **Find the Best Observation Period:** Searches for favourable observing windows over the next seven days.
- **Custom Time Interval:** Searches for favourable observing windows within a user-defined time interval.

### 5.3 Selecting the Time Step

For each observing mode, the user must specify a time step for the calculation.

The time step can be expressed in minutes (m) or hours (h).

The two units should not be mixed in a single input. For example:

- `90m` — accepted.
- `1h30m` — not accepted.

### 5.4 Specifying the Observer’s Location

The application provides two location options:

- **Default Location:** Uses the predefined geographical coordinates for Nice, France.
- **Custom Location:** Allows the user to enter the desired geographical coordinates.

The local time zone is automatically determined from the selected location using its latitude and longitude.

### 5.5 Running the Calculation

After selecting a planet, observing mode, time step and observing location, click **Calculate Ephemerides** to retrieve and process the required data.

⸻

## 6. Viewing Results

Once the calculation is complete, EPIC displays three main types of results.

### 6.1 Planetary Ephemeris

Displays the available planetary ephemeris data for the selected planet and observation interval.

### 6.2 Visualisation

Provides graphical representations of planetary motion.

Available visualisations include:

* 2D Time-Series Plots: Show the evolution of selected planetary parameters over the specified time interval.
* 3D Sky Trajectory: Displays the apparent trajectory of the planet in the sky, including its initial and final altitude and azimuth coordinates.

### 6.3 Best Observing Periods

Displays favourable observing periods for the selected planet within the specified time interval, based on the predefined observing criteria.

⸻

## 7. Exporting Results

EPIC supports exporting numerical data and graphical results.

| Output | Available Formats |
|:---|:---|
| Numerical data | CSV, FITS |
| Graphical results | SVG, PDF, PNG, JPEG |


⸻

## 8. Data Source

EPIC uses the NASA JPL Horizons System as its primary external source of planetary ephemeris data.

For additional information, visit the [NASA JPL Horizons System](https://ssd.jpl.nasa.gov/horizons/).



⸻

## Authors

Fernanda Sandoval and Darja Svincicka


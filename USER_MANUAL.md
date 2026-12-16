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

1. Select the Solar System planet you want to observe.
2. Enter the desired observation time interval in local time.
3. Specify the geographical coordinates of your observing location.
4. Run the calculation to retrieve ephemeris data from NASA JPL Horizons and evaluate the observing conditions.
5. Review the calculated results and identified suitable observing periods.

## 6. Viewing and Exporting Results

EPIC presents the calculated results through the graphical interface, including:

* Planetary ephemeris data.
* Graphs showing the evolution of the planet’s apparent position over time.
* Suitable observing periods based on the predefined observing criteria.

Numerical results can be exported in CSV and FITS formats. Graphs can be exported in image and document formats.

## 7. Data Source

EPIC uses the NASA JPL Horizons System as its primary external source of planetary ephemeris data.

For additional information, visit:

https://ssd.jpl.nasa.gov/horizons/

## 8. Project Structure

The software follows a modular structure, with separate Python modules responsible for:

* Application entry point.
* Default parameters and configuration.
* Graphical user interface.
* Ephemeris data retrieval.
* Observability calculations.
* Data visualisation.
* Data export.
* Time zone handling.

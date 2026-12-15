EPIC – User Manual

Ephemeris and Planetary Observation Conditions

1. Introduction

EPIC is a software tool designed to assist researchers and astronomers in planning observations of Solar System planets.

This manual provides instructions for installing, launching and operating the application.

2. System Requirements

To run EPIC, the following are required:

* Python 3.12
* An internet connection for retrieving ephemeris data.
* The Python packages listed in requirements.txt.

3. Installation

3.1 Downloading the Software

Download the EPIC repository from GitHub by selecting Code → Download ZIP.

Alternatively, clone the repository using Git:

git clone YOUR_REPOSITORY_LINK


3.2 Installing Dependencies

Open a terminal and navigate to the EPIC project directory.

Install the required Python packages:

pip install -r requirements.txt

4. Running EPIC

To launch the application, navigate to the project directory and execute:

python main.py

The EPIC graphical user interface will open.

5. Using the Application

1. Select the Solar System planet you want to observe.
2. Enter the desired observation time interval in local time.
3. Specify the geographical coordinates of your observing location.
4. Run the calculation to retrieve ephemeris data from NASA JPL Horizons.
5. EPIC evaluates the observing conditions throughout the selected time interval.
6. Review the results, including planetary positions, observing conditions and suitable observing periods.

6. Viewing and Exporting Results

EPIC presents the calculated results through the graphical interface, including:

* Ephemeris data.
* Graphs showing the evolution of the planet’s apparent position over time.
* Suitable observing periods based on the predefined observing criteria.

Results can be exported in CSV and FITS formats.

7. Data Source

EPIC uses the NASA JPL Horizons System as its primary external source of planetary ephemeris data.

For additional information, visit:

https://ssd.jpl.nasa.gov/horizons/

8. Project Structure

The software follows a modular structure, with separate Python modules responsible for:

* Application entry point and configuration.
* Graphical user interface.
* Ephemeris data retrieval.
* Observability calculations.
* Data visualisation.
* Data export.
* Time zone handling.

9. Troubleshooting

The application does not launch:

* Check that Python 3.12 is installed.
* Verify that all required dependencies are installed.
* Make sure you are running the command from the EPIC project directory.

Ephemeris data cannot be retrieved:

* Check your internet connection.
* Verify that the NASA JPL Horizons service is accessible.

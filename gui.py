"""
EPIC – GUI Module

Implements the graphical user interface of EPIC.

Authors:
    Darja Svincicka
    Fernanda Sandoval
"""

# ============================================================
# IMPORTS
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import numpy as np
import matplotlib.dates as mdates

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk
)

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from config import (
    PLANETS,
    DEFAULT_LOCATION,
    DEFAULT_TIMEZONE_NAME,
    DEFAULT_STEP,
    MIN_ALTITUDE,
    MIN_SOLAR_ELONGATION,
    MAX_SUN_ALTITUDE,
    SEARCH_DAYS,
    TONIGHT_START_HOUR,
    TONIGHT_END_HOUR,
    OBSERVATION_MODES
)

from ephemeris import (
    calculate_planet_position,
    calculate_sun_altitude
)

from observability import evaluate_observability

from visualization import draw_sky

from timezone_utils import TimezoneResolver

from export import (
    export_plot,
    export_results,
    export_periods
)


# ============================================================
# DEFAULT TIME INTERVAL
# ============================================================

DEFAULT_START = datetime.now(ZoneInfo(DEFAULT_TIMEZONE_NAME)).replace(
    hour=4, minute=0, second=0, microsecond=0
)
DEFAULT_STOP = DEFAULT_START + timedelta(hours=4)


# ============================================================
# TIMEZONE FALLBACK
# ============================================================

def timezone_from_longitude(longitude):
    """
    Approximate fallback timezone based on longitude.
    IANA Etc/GMT signs are POSIX-inverted.
    """
    clamped_lon = max(-180.0, min(180.0, float(longitude)))
    offset_hours = int(round(clamped_lon / 15.0))
    offset_hours = max(-12, min(12, offset_hours))

    if offset_hours == 0:
        return "Etc/UTC"

    sign = "-" if offset_hours > 0 else "+"
    return f"Etc/GMT{sign}{abs(offset_hours)}"


# ============================================================
# BUILDER
# ============================================================

# Generates and customizes the toolbar (removes the Save button)
class CustomToolbar(NavigationToolbar2Tk):
    toolitems = [
        item for item in NavigationToolbar2Tk.toolitems
        if item[0] != "Save"
    ]


# Body
class EpicApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("EPIC")
        self.geometry("1250x880")
        self.lift()
        self.attributes("-topmost", True)
        self.after_idle(self.attributes, "-topmost", False)

        # Initialize timezone resolver
        self.timezone_resolver = TimezoneResolver()

        self.results = None
        self.favourable_periods = []
        self.selected_night_label = ""

        # Main horizontal split
        self.panes = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.panes.pack(fill=tk.BOTH, expand=True)

        self.control_frame = ttk.Frame(self.panes, padding=10)
        self.panes.add(self.control_frame, weight=1)

        self.display_frame = ttk.Frame(self.panes, padding=10)
        self.panes.add(self.display_frame, weight=3)

        self.create_controls(self.control_frame)
        self.create_display_area(self.display_frame)

        self.on_mode_change()
        self.on_location_mode_change()

    # ========================================================
    # UI CONTROLS
    # ========================================================

    def create_controls(self, parent):

        # Target Planet
        target_frame = ttk.LabelFrame(
            parent, text="Target Selection", padding=2
        )
        target_frame.pack(fill=tk.X, pady=(0, 2))

        ttk.Label(target_frame, text="Planet:").grid(
            row=0, column=0, sticky="w", pady=1
        )

        self.planet_var = tk.StringVar(value=PLANETS[2])

        ttk.Combobox(
            target_frame,
            textvariable=self.planet_var,
            values=PLANETS,
            state="readonly",
            width=18
        ).grid(row=0, column=1, sticky="ew", padx=(1, 0), pady=0)

        # Observation Mode
        mode_frame = ttk.LabelFrame(
            parent, text="Observation Mode", padding=4
        )
        mode_frame.pack(fill=tk.X, pady=(0, 2))

        self.mode_var = tk.StringVar(value="1")

        for key, label in OBSERVATION_MODES.items():
            ttk.Radiobutton(
                mode_frame,
                text=label,
                variable=self.mode_var,
                value=key,
                command=self.on_mode_change
            ).pack(anchor="w", pady=1)

        # Custom Time Window & Step
        time_frame = ttk.LabelFrame(
            parent, text="Time Interval", padding=2
        )
        time_frame.pack(fill=tk.X, pady=(0, 2))

        ttk.Label(
            time_frame,
            text="Start (YYYY-MM-DD HH:MM):"
        ).grid(row=0, column=0, sticky="w", pady=2)

        self.start_var = tk.StringVar(
            value=DEFAULT_START.strftime("%Y-%m-%d %H:%M")
        )
        self.entry_start = ttk.Entry(
            time_frame, textvariable=self.start_var, width=18
        )
        self.entry_start.grid(
            row=0, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        ttk.Label(
            time_frame,
            text="Stop (YYYY-MM-DD HH:MM):"
        ).grid(row=1, column=0, sticky="w", pady=2)

        self.stop_var = tk.StringVar(
            value=DEFAULT_STOP.strftime("%Y-%m-%d %H:%M")
        )
        self.entry_stop = ttk.Entry(
            time_frame, textvariable=self.stop_var, width=18
        )
        self.entry_stop.grid(
            row=1, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        ttk.Label(
            time_frame,
            text="Time step (e.g., 30m, 1h):"
        ).grid(row=2, column=0, sticky="w", pady=2)

        self.step_var = tk.StringVar(value=DEFAULT_STEP)
        ttk.Entry(
            time_frame, textvariable=self.step_var, width=18
        ).grid(row=2, column=1, sticky="ew", padx=(2, 0), pady=2)

        # Observer Location & Timezone
        loc_frame = ttk.LabelFrame(
            parent, text="Observer Location", padding=2
        )
        loc_frame.pack(fill=tk.X, pady=(0, 2))

        self.loc_mode_var = tk.StringVar(value="default")

        ttk.Radiobutton(
            loc_frame,
            text="Default (Nice, France)",
            variable=self.loc_mode_var,
            value="default",
            command=self.on_location_mode_change
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Radiobutton(
            loc_frame,
            text="Custom Location",
            variable=self.loc_mode_var,
            value="custom",
            command=self.on_location_mode_change
        ).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 2)
        )

        ttk.Label(loc_frame, text="Latitude (deg):").grid(
            row=2, column=0, sticky="w", pady=2
        )
        self.lat_var = tk.DoubleVar(
            value=DEFAULT_LOCATION["latitude"]
        )
        self.entry_lat = ttk.Entry(
            loc_frame, textvariable=self.lat_var, width=17
        )
        self.entry_lat.grid(
            row=2, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        ttk.Label(loc_frame, text="Longitude (deg):").grid(
            row=3, column=0, sticky="w", pady=2
        )
        self.lon_var = tk.DoubleVar(
            value=DEFAULT_LOCATION["longitude"]
        )
        self.entry_lon = ttk.Entry(
            loc_frame, textvariable=self.lon_var, width=17
        )
        self.entry_lon.grid(
            row=3, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        # Automatically update timezone when coordinates change
        for entry in (self.entry_lat, self.entry_lon):
            entry.bind("<KeyRelease>", self.update_auto_timezone)
            entry.bind("<FocusOut>", self.update_auto_timezone)
            entry.bind("<Return>", self.update_auto_timezone)

        ttk.Label(loc_frame, text="Elevation (m):").grid(
            row=4, column=0, sticky="w", pady=2
        )
        self.elev_var = tk.DoubleVar(
            value=DEFAULT_LOCATION["elevation"]
        )
        self.entry_elev = ttk.Entry(
            loc_frame, textvariable=self.elev_var, width=17
        )
        self.entry_elev.grid(
            row=4, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        ttk.Label(loc_frame, text="Timezone:").grid(
            row=5, column=0, sticky="w", pady=2
        )
        self.tz_var = tk.StringVar(value=DEFAULT_TIMEZONE_NAME)
        self.entry_tz = ttk.Entry(
            loc_frame,
            textvariable=self.tz_var,
            width=17,
            state="readonly"
        )
        self.entry_tz.grid(
            row=5, column=1, sticky="ew", padx=(2, 0), pady=2
        )

        # Calculate Button
        self.btn_calculate = ttk.Button(
            parent,
            text="Calculate Ephemerides",
            command=self.run_calculations
        )
        self.btn_calculate.pack(fill=tk.X, pady=(0, 2))

        # Plot Selector
        plot_ctrl_frame = ttk.LabelFrame(
            parent, text="Visualization", padding=2
        )
        plot_ctrl_frame.pack(fill=tk.X, pady=(0, 2))

        self.plot_type_var = tk.StringVar(value="altitude")

        plot_options = [
            ("Altitude vs Time", "altitude"),
            ("Azimuth vs Time", "azimuth"),
            ("Solar Elongation vs Time", "solar_elongation"),
            ("Magnitude vs Time", "magnitude"),
            ("Apparent Sky Trajectory", "sky_trajectory")
        ]

        for text, value in plot_options:
            row = ttk.Frame(plot_ctrl_frame)
            row.pack(fill=tk.X, pady=1)

            ttk.Radiobutton(
                row,
                text=text,
                variable=self.plot_type_var,
                value=value,
                command=self.update_plot
            ).pack(side=tk.LEFT)

            ttk.Button(
                row,
                text="Download",
                width=8,
                command=lambda v=value: self.export_plot_image(v)
            ).pack(side=tk.RIGHT)

        # Favorable Observing Periods
        fav_frame = ttk.LabelFrame(
            parent,
            text=(
                f"Best Observing Periods "
                f"(Alt ≥ {MIN_ALTITUDE}°, "
                f"Elong ≥ {MIN_SOLAR_ELONGATION}°, "
                f"Sun ≤ {MAX_SUN_ALTITUDE}°)"
            ),
            padding=2
        )
        fav_frame.pack(fill=tk.BOTH, expand=True)

        self.txt_favourable = tk.Text(
            fav_frame,
            height=6,
            width=35,
            state="disabled",
            wrap=tk.WORD
        )
        self.txt_favourable.pack(fill=tk.BOTH, expand=True)

        self.btn_download_periods = ttk.Button(
            fav_frame,
            text="Download",
            command=self.export_periods
        )
        self.btn_download_periods.pack(fill=tk.X, pady=(0, 0))

    def on_mode_change(self):
        state = "normal" if self.mode_var.get() == "3" else "disabled"
        self.entry_start.config(state=state)
        self.entry_stop.config(state=state)

    def resolve_timezone(self, lat, lon):
        """
        Resolve the political IANA timezone from coordinates.
        If no timezone is found, use a longitude-based fallback.
        """
        try:
            return self.timezone_resolver.resolve(lat, lon)
        except (ValueError, Exception):
            return timezone_from_longitude(lon)

    def update_auto_timezone(self, event=None):
        """Update timezone automatically in custom location mode."""
        if self.loc_mode_var.get() != "custom":
            return

        try:
            lat = float(self.entry_lat.get())
            lon = float(self.entry_lon.get())
        except (ValueError, tk.TclError):
            return

        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            self.tz_var.set(self.resolve_timezone(lat, lon))

    def on_location_mode_change(self):
        if self.loc_mode_var.get() == "default":
            self.lat_var.set(DEFAULT_LOCATION["latitude"])
            self.lon_var.set(DEFAULT_LOCATION["longitude"])
            self.elev_var.set(DEFAULT_LOCATION["elevation"])
            self.tz_var.set(DEFAULT_TIMEZONE_NAME)
            state = "disabled"
        else:
            state = "normal"
            self.update_auto_timezone()

        self.entry_lat.config(state=state)
        self.entry_lon.config(state=state)
        self.entry_elev.config(state=state)

    # ========================================================
    # DISPLAY AREA (PLOT + DATA TABLE)
    # ========================================================

    def create_display_area(self, parent):

        self.plot_container = ttk.Frame(parent)
        self.plot_container.pack(
            fill=tk.BOTH, expand=True, pady=(0, 6)
        )

        self.fig = Figure(figsize=(9, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.fig, master=self.plot_container
        )
        self.canvas.get_tk_widget().pack(
            fill=tk.BOTH, expand=True
        )

        # Interactive toolbar
        self.toolbar = CustomToolbar(
            self.canvas,
            self.plot_container,
            pack_toolbar=False
        )
        self.toolbar.update()
        self.toolbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Scroll-wheel zoom
        self.canvas.mpl_connect(
            "scroll_event", self.on_plot_scroll
        )

        # Floating Help Menubutton
        self.help_menubutton = ttk.Menubutton(
            self.plot_container, text="Help"
        )
        self.help_menu = tk.Menu(
            self.help_menubutton, tearoff=0
        )
        self.help_menubutton["menu"] = self.help_menu

        self.help_menu.add_command(
            label="About EPIC", command=self.show_about_app
        )
        self.help_menu.add_command(
            label="Help & Support", command=self.show_help_contact
        )
        self.help_menu.add_command(
            label="Interaction guide", command=self.show_about_plots
        )

        self.help_menubutton.place(
            relx=1.0, rely=0.0, anchor="ne", x=-8, y=8
        )

        table_frame = ttk.LabelFrame(
            parent, text="Planetary Ephemeris", padding=8
        )
        table_frame.pack(fill=tk.X, expand=False)

        btn_bar = ttk.Frame(table_frame)
        btn_bar.pack(fill=tk.X, pady=(0, 4))

        self.btn_download_results = ttk.Button(
            btn_bar,
            text="Download",
            command=self.export_results
        )
        self.btn_download_results.pack(side=tk.RIGHT)

        columns = (
            "datetime", "RA", "DEC", "altitude",
            "azimuth", "magnitude", "solar_elongation"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=9
        )

        headers = {
            "datetime": "Date / Time (UTC)",
            "RA": "RA (deg)",
            "DEC": "DEC (deg)",
            "altitude": "Alt (deg)",
            "azimuth": "Az (deg)",
            "magnitude": "Mag (V)",
            "solar_elongation": "Elong (deg)"
        }

        for column, heading in headers.items():
            self.tree.heading(column, text=heading)
            self.tree.column(
                column, width=110, anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient=tk.VERTICAL,
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def on_plot_scroll(self, event):
        """Zoom with the mouse wheel on the 3D sky dome."""
        if (
            self.plot_type_var.get() != "sky_trajectory"
            or not self.fig.axes
        ):
            return

        ax = self.fig.axes[0]
        if not hasattr(ax, "get_zlim"):
            return

        scale = 0.9 if event.button == "up" else 1.1

        xlim = ax.get_xlim3d()
        ylim = ax.get_ylim3d()
        zlim = ax.get_zlim3d()

        new_x = max(0.25, min(1.3, xlim[1] * scale))
        new_y = max(0.25, min(1.3, ylim[1] * scale))
        new_z = max(0.25, min(1.3, zlim[1] * scale))

        ax.set_xlim3d(-new_x, new_x)
        ax.set_ylim3d(-new_y, new_y)
        ax.set_zlim3d(0.0, new_z)

        self.canvas.draw_idle()

    # ========================================================
    # HELP MENU DIALOGS
    # ========================================================

    def show_about_app(self):
        messagebox.showinfo(
            "About EPIC",
            "EPIC (Ephemeris for Planetary Identification & Calculation)\n\n"
            "Computes topocentric planetary ephemerides using NASA JPL Horizons.\n"
            "Evaluates nightly observing windows based on target Alt/Az "
            "coordinates and solar elongation, giving the best observing "
            "periods per night and visualizing trajectories in 2D and 3D."
        )

    def show_help_contact(self):
        messagebox.showinfo(
            "Help & Support",
            "In case of issues, suggestions or questions, please contact:\n\n"
            "fernanda.sandoval@oca.eu\n"
            "darja.svincicka@students.uniroma2.eu"
        )

    def show_about_plots(self):
        messagebox.showinfo(
            "Interaction Guide",
            "Interactive Guide:\n\n"
            "> Useful acronyms:\n"
            " * Time Interval:\n - YYYY-MM-DD = YEAR-MONTH-DAY \n - HH:MM = HOURS:MINUTES\n - m = minutes\n - h = hours\n"
            " * Observer Location:\n - deg = DEGREES\n - m = METERS\n\n"
            "> Time step warnings:\n"
            " * Avoid using time steps longer than 150m (=2h30m) as the period estimation is not accurate for longer step sizes\n"
            " * Do not input decimal or mixed values (e.g. 1.5h, 1h30m)as the software will not calculate the ephemerides\n\n"
            "> Toolbar elements:\n"
            "  - Home : Reset original view\n"
            "  - Back (←)/Forward (→): Previous/next view\n"
            "  - Pan (✥): Move and explore the plots (click again to leave pans mode)\n"
            "  - Zoom (⌕): Select the area of interest to zoom in (Click again to leave zoom mode)\n"
            " - Subplots Conf (☵): Subplot parameters configuration\n\n"
            "> General exploring:\n Drag and zoom on the plots using the toolbar below the graph or scroll the mouse wheel (in the 3D view).\n\n"
            "> 2D Time Series:\n Displays Altitude, Azimuth, Solar Elongation, or Apparent magnitude over time.\n\n"
            "> Apparent Sky Trajectory:\n Click and drag on the 3D dome to rotate around the horizon from the observer's point of view.\n\n"
            "> Exporting:\n * Click 'Download' next to any plot to save as scalable vector graphic (.svg, .pdf) or high-resolution image (.png, .jpg)\n > Click 'Download' next to any table to save as comma-separated values (.csv) or astronomical binary table (.fits)."
        )

    # ========================================================
    # CALCULATIONS & OBSERVABILITY LOGIC
    # ========================================================

    def compute_window(
        self, planet_name, start_dt, stop_dt,
        step, lat, lon, elev
    ):
        results = calculate_planet_position(
            planet_name, start_dt, stop_dt,
            step, lat, lon, elev
        )

        sun_altitude = calculate_sun_altitude(
            start_dt, stop_dt, step,
            lat, lon, elev
        )

        favourable = evaluate_observability(
            results,
            sun_altitude,
            min_altitude=MIN_ALTITUDE,
            min_elongation=MIN_SOLAR_ELONGATION,
            max_sun_altitude=MAX_SUN_ALTITUDE
        )

        return results, favourable

    def run_calculations(self):

        planet_name = self.planet_var.get()
        mode = self.mode_var.get()
        step = self.step_var.get().strip() or DEFAULT_STEP

        try:
            lat = float(self.lat_var.get())
            lon = float(self.lon_var.get())
            elev = float(self.elev_var.get())
        except (ValueError, tk.TclError):
            messagebox.showerror(
                "Input Error",
                "Latitude, Longitude, and Elevation must be valid numbers."
            )
            return

        if not -90.0 <= lat <= 90.0:
            messagebox.showerror(
                "Input Error",
                "Latitude must be between -90 and 90 degrees."
            )
            return

        if not -180.0 <= lon <= 180.0:
            messagebox.showerror(
                "Input Error",
                "Longitude must be between -180 and 180 degrees."
            )
            return

        tz_name = (
            DEFAULT_TIMEZONE_NAME
            if self.loc_mode_var.get() == "default"
            else self.resolve_timezone(lat, lon)
        )
        self.tz_var.set(tz_name)

        try:
            tz = ZoneInfo(tz_name)
        except Exception:
            messagebox.showerror(
                "Timezone Error",
                f"Invalid timezone '{tz_name}'."
            )
            return

        now = datetime.now(tz)
        self.selected_night_label = f"Timezone: {tz_name}"

        self.btn_calculate.config(state="disabled")
        self.update_idletasks()

        try:

            # Option 1: Observe tonight
            if mode == "1":

                start_dt = now.replace(
                    hour=TONIGHT_START_HOUR,
                    minute=0, second=0, microsecond=0
                )

                if now >= start_dt:
                    start_dt = now

                stop_dt = start_dt.replace(
                    hour=TONIGHT_END_HOUR,
                    minute=0, second=0, microsecond=0
                )

                if stop_dt <= start_dt:
                    stop_dt += timedelta(days=1)

                self.results, self.favourable_periods = self.compute_window(
                    planet_name, start_dt, stop_dt,
                    step, lat, lon, elev
                )

                self.selected_night_label += (
                    f"\nTonight: {start_dt:%Y-%m-%d %H:%M} "
                    f"→ {stop_dt:%Y-%m-%d %H:%M}"
                )

            # Option 2: Find best observing period
            elif mode == "2":

                self.results = None
                self.favourable_periods = []
                all_night_results = []

                first_night = now.date()
                if now.hour < TONIGHT_END_HOUR:
                    first_night -= timedelta(days=1)

                suitable_nights = 0

                for day in range(SEARCH_DAYS):

                    night_date = first_night + timedelta(days=day)
                    self.update_idletasks()

                    start_dt = datetime(
                        night_date.year,
                        night_date.month,
                        night_date.day,
                        TONIGHT_START_HOUR,
                        tzinfo=tz
                    )

                    stop_dt = start_dt.replace(
                        hour=TONIGHT_END_HOUR
                    )

                    if stop_dt <= start_dt:
                        stop_dt += timedelta(days=1)

                    if start_dt < now:
                        start_dt = now

                    # Skip a night if its end is already in the past
                    if stop_dt <= start_dt:
                        continue

                    night_results, night_periods = self.compute_window(
                        planet_name, start_dt, stop_dt,
                        step, lat, lon, elev
                    )

                    if night_periods:
                        suitable_nights += 1
                        all_night_results.append(night_results)
                        self.favourable_periods.extend(night_periods)

                if not self.favourable_periods:
                    self.results = None
                    self.populate_table()
                    self.update_favourable_text()
                    self.fig.clear()
                    self.canvas.draw()

                    messagebox.showinfo(
                        "No Suitable Nights",
                        f"No suitable observing periods found for "
                        f"{planet_name} in the next {SEARCH_DAYS} days."
                    )
                    return

                self.results = {
                    "planet": all_night_results[0]["planet"],
                    "datetime": [
                        t
                        for result in all_night_results
                        for t in result["datetime"]
                    ],
                    "RA": np.concatenate([
                        result["RA"] for result in all_night_results
                    ]),
                    "DEC": np.concatenate([
                        result["DEC"] for result in all_night_results
                    ]),
                    "altitude": np.concatenate([
                        result["altitude"] for result in all_night_results
                    ]),
                    "azimuth": np.concatenate([
                        result["azimuth"] for result in all_night_results
                    ]),
                    "distance_earth": np.concatenate([
                        result["distance_earth"] for result in all_night_results
                    ]),
                    "distance_sun": np.concatenate([
                        result["distance_sun"] for result in all_night_results
                    ]),
                    "magnitude": np.concatenate([
                        result["magnitude"] for result in all_night_results
                    ]),
                    "solar_elongation": np.concatenate([
                        result["solar_elongation"] for result in all_night_results
                    ])
                }

                self.selected_night_label += (
                    f"\nNext {SEARCH_DAYS} days: "
                    f"{len(self.favourable_periods)} possible period(s) "
                    f"across {suitable_nights} night(s)"
                )

            # Option 3: Custom time interval
            elif mode == "3":

                start_str = self.start_var.get().strip()
                stop_str = self.stop_var.get().strip()

                start_dt = (
                    datetime.strptime(
                        start_str, "%Y-%m-%d %H:%M"
                    ).replace(tzinfo=tz)
                    if start_str
                    else DEFAULT_START.astimezone(tz)
                )

                stop_dt = (
                    datetime.strptime(
                        stop_str, "%Y-%m-%d %H:%M"
                    ).replace(tzinfo=tz)
                    if stop_str
                    else DEFAULT_STOP.astimezone(tz)
                )

                if stop_dt <= start_dt:
                    messagebox.showerror(
                        "Time Error",
                        "End time must be later than start time."
                    )
                    return

                self.results, self.favourable_periods = self.compute_window(
                    planet_name, start_dt, stop_dt,
                    step, lat, lon, elev
                )

        except Exception as error:
            messagebox.showerror(
                "Calculation Error",
                f"Failed to compute ephemerides:\n{error}"
            )
            return

        finally:
            self.btn_calculate.config(state="normal")

        self.populate_table()
        self.update_favourable_text()
        self.update_plot()

    # ========================================================
    # OUTPUT UPDATES
    # ========================================================

    def populate_table(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        if self.results is None:
            return

        for i in range(len(self.results["datetime"])):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    self.results["datetime"][i],
                    f"{self.results['RA'][i]:.4f}",
                    f"{self.results['DEC'][i]:.4f}",
                    f"{self.results['altitude'][i]:.2f}",
                    f"{self.results['azimuth'][i]:.2f}",
                    f"{self.results['magnitude'][i]:.2f}",
                    f"{self.results['solar_elongation'][i]:.2f}"
                )
            )

    def update_favourable_text(self):

        self.txt_favourable.config(state="normal")
        self.txt_favourable.delete("1.0", tk.END)

        if self.selected_night_label:
            self.txt_favourable.insert(
                tk.END, f"{self.selected_night_label}\n\n"
            )

        if not self.favourable_periods:
            self.txt_favourable.insert(
                tk.END,
                f"No favourable observing periods found for "
                f"{self.planet_var.get()}."
            )
        else:
            for i, period in enumerate(
                self.favourable_periods, start=1
            ):
                self.txt_favourable.insert(
                    tk.END,
                    f"Period {i}:\n"
                    f"  Start: {period['start']}\n"
                    f"  End:   {period['end']}\n\n"
                )

        self.txt_favourable.config(state="disabled")

    def update_plot(self):

        if self.results is None:
            return

        self.fig.clear()

        plot_choice = self.plot_type_var.get()
        clean_name = self.planet_var.get()

        if plot_choice == "sky_trajectory":

            self.fig.patch.set_facecolor("#040814")
            ax = self.fig.add_subplot(
                111, projection="3d", facecolor="#040814"
            )

            draw_sky(ax, self.results, clean_name)

            self.fig.subplots_adjust(
                left=0.0, right=1.0, bottom=0.0, top=0.90
            )

        else:

            self.fig.patch.set_facecolor("white")
            ax = self.fig.add_subplot(111)

            raw_times = list(self.results["datetime"])
            times = [
                datetime.strptime(
                    str(value)[:17], "%Y-%b-%d %H:%M"
                )
                for value in raw_times
            ]

            y_values = np.asarray(self.results[plot_choice])

            ax.plot(
                times,
                y_values,
                marker="o",
                markersize=4,
                linestyle="-",
                color="tab:blue"
            )

            ax.set_title(
                f"{clean_name} — "
                f"{plot_choice.replace('_', ' ').title()} vs Time"
            )
            ax.set_ylabel(
                plot_choice.replace("_", " ").title()
            )
            ax.set_xlabel("Time (UTC)")
            ax.grid(True, linestyle="--", alpha=0.6)

            if plot_choice == "altitude":
                ax.axhline(
                    MIN_ALTITUDE,
                    color="tab:red",
                    linestyle="--",
                    label=f"Min Alt ({MIN_ALTITUDE}°)"
                )
                ax.legend()

            # Dynamic date/time ticks
            locator = mdates.AutoDateLocator(
                minticks=4, maxticks=8
            )
            formatter = mdates.ConciseDateFormatter(locator)

            ax.xaxis.set_major_locator(locator)
            ax.xaxis.set_major_formatter(formatter)
            ax.format_xdata = mdates.DateFormatter(
                "%Y-%m-%d %H:%M"
            )

            self.fig.autofmt_xdate(
                rotation=20, ha="right"
            )

        self.fig.tight_layout()
        self.canvas.draw()

    # ========================================================
    # EXPORT
    # ========================================================

    def export_plot_image(self, plot_choice):

        if self.results is None:
            messagebox.showwarning(
                "No Data", "Please run a calculation first."
            )
            return

        if self.plot_type_var.get() != plot_choice:
            self.plot_type_var.set(plot_choice)
            self.update_plot()

        planet_slug = self.planet_var.get().replace(" ", "_")

        file_path = filedialog.asksaveasfilename(
            title="Save as",
            defaultextension=".svg",
            initialfile=f"{planet_slug}_{plot_choice}",
            filetypes=[
                ("SVG Vector Image", "*.svg"),
                ("PDF Vector Document", "*.pdf"),
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg")
            ]
        )

        if not file_path:
            return

        try:
            export_plot(self.fig, file_path)
            messagebox.showinfo(
                "Saved", f"Plot image saved to:\n{file_path}"
            )
        except Exception as error:
            messagebox.showerror(
                "Export Error",
                f"Could not save image:\n{error}"
            )

    def export_results(self):

        if self.results is None:
            messagebox.showwarning(
                "No Data", "Please run a calculation first."
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Save as",
            defaultextension=".csv",
            initialfile=f"{self.planet_var.get()}_ephemeris",
            filetypes=[
                ("CSV files", "*.csv"),
                ("FITS files", "*.fits")
            ]
        )

        if not file_path:
            return

        try:
            export_results(
                self.results,
                file_path,
                self.planet_var.get(),
                float(self.lat_var.get()),
                float(self.lon_var.get()),
                float(self.elev_var.get())
            )

            messagebox.showinfo(
                "Saved", f"Results saved to:\n{file_path}"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                f"Could not save file:\n{error}"
            )

    def export_periods(self):

        if not self.favourable_periods:
            messagebox.showwarning(
                "No Data", "No periods available to download."
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Window(s)",
            defaultextension=".csv",
            initialfile=f"{self.planet_var.get()}_Periods",
            filetypes=[
                ("CSV files", "*.csv"),
                ("FITS files", "*.fits")
            ]
        )

        if not file_path:
            return

        try:
            export_periods(
                self.favourable_periods,
                file_path,
                self.planet_var.get(),
                float(self.lat_var.get()),
                float(self.lon_var.get()),
                float(self.elev_var.get())
            )

            messagebox.showinfo(
                "Saved",
                f"Observing periods saved to:\n{file_path}"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                f"Could not save file:\n{error}"
            )

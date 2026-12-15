#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 14:35:28 2026

@author: darjasvincicka
                  fernandasandoval
"""



import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from datetime import datetime
from matplotlib.figure import Figure


# ============================================================
# APPARENT POSITION ON THE SKY
# ============================================================

# 3D sky trajectory plot
def draw_sky(ax, results, planet_name, subtitle=""):

    az_deg = np.asarray(results['azimuth'], dtype=float)
    alt_deg = np.asarray(results['altitude'], dtype=float)

    if len(az_deg) == 0 or len(alt_deg) == 0:
        raise ValueError("No data available for the sky trajectory.")

    if len(az_deg) != len(alt_deg):
        raise ValueError("Azimuth and altitude arrays must have equal lengths.")

    az_rad = np.deg2rad(az_deg)
    alt_rad = np.deg2rad(alt_deg)

    # Unit-sphere sky coordinates centered on the observer at (0, 0, 0)
    x = np.cos(alt_rad) * np.sin(az_rad)
    y = np.cos(alt_rad) * np.cos(az_rad)
    z = np.sin(alt_rad)

    ax.set_facecolor("#0E0C34")

    # Deep night-sky dome
    u = np.linspace(0, 2 * np.pi, 60)
    v = np.linspace(0, np.pi / 2, 24)

    dome_x = np.outer(np.cos(u), np.cos(v))
    dome_y = np.outer(np.sin(u), np.cos(v))
    dome_z = np.outer(np.ones_like(u), np.sin(v))

    ax.plot_surface(
        dome_x, dome_y, dome_z,
        cmap="Blues_r",
        alpha=0.3,
        edgecolor="none",
        shade=False
    )

    # Subtle alt-az celestial grid lines
    for alt_ring in [15, 30, 45, 60, 75]:

        r_ring = np.cos(np.deg2rad(alt_ring))
        z_ring = np.sin(np.deg2rad(alt_ring))
        t_ring = np.linspace(0, 2 * np.pi, 180)

        ax.plot(
            r_ring * np.sin(t_ring),
            r_ring * np.cos(t_ring),
            np.full_like(t_ring, z_ring),
            color="#6A86B2",
            linewidth=0.5,
            alpha=0.35
        )

    for az_line in range(0, 360, 30):

        a_rad = np.deg2rad(az_line)
        v_arc = np.linspace(0, np.pi / 2, 40)

        ax.plot(
            np.cos(v_arc) * np.sin(a_rad),
            np.cos(v_arc) * np.cos(a_rad),
            np.sin(v_arc),
            color="#3a5a8c",
            linewidth=0.5,
            alpha=0.3
        )

    # 360° Ground Landscape
    theta = np.linspace(0, 2 * np.pi, 360)
    horizon_z = np.zeros_like(theta)

    r_ground = np.linspace(0, 1.0, 12)
    R_g, T_g = np.meshgrid(r_ground, theta)

    X_g = R_g * np.sin(T_g)
    Y_g = R_g * np.cos(T_g)
    Z_g = (R_g ** 3) * np.tile(
        horizon_z[:, None], (1, len(r_ground))
    )

    ax.plot_surface(
        X_g, Y_g, Z_g,
        color="#678775",
        alpha=0.55,
        edgecolor="none",
        shade=False
    )

    # Crisp horizon ridge line
    ax.scatter(
        [0], [0], [0.03],
        color="#71e278",
        marker="^",
        s=80,
        zorder=8,
        label="Observer"
    )

    ax.plot(
        np.sin(theta),
        np.cos(theta),
        horizon_z,
        color="#21d03e",
        linewidth=1.4,
        label="Local Horizon"
    )

    # Cardinal markers above the horizon
    nsew_points = [
        (0.0, 1.0, 0.06, "N"),
        (0.0, -1.0, 0.06, "S"),
        (1.0, 0.0, 0.06, "E"),
        (-1.0, 0.0, 0.06, "W"),
    ]

    ax.scatter(
        [p[0] for p in nsew_points],
        [p[1] for p in nsew_points],
        [p[2] for p in nsew_points],
        color="#D22A27",
        s=65,
        zorder=7,
        depthshade=False
    )

    for cx, cy, cz, label in nsew_points:

        ax.text(
            cx * 1.06,
            cy * 1.06,
            cz + 0.05,
            label,
            color="#ff7b78" if label == "N" else "#ffffff",
            fontsize=12,
            fontweight="bold",
            ha="center",
            va="bottom"
        )

    # Sky trajectory + timestamp start/end
    ax.plot(
        x, y, z,
        color="#ffd166",
        linewidth=2.2,
        label=f"{planet_name} Path"
    )

    ax.scatter(
        [x[0]], [y[0]], [z[0]],
        color="#06d6a0",
        s=55,
        zorder=12
    )

    ax.scatter(
        [x[-1]], [y[-1]], [z[-1]],
        color="#ef476f",
        s=55,
        zorder=12
    )

    ax.text(
        x[0], y[0], z[0] + 0.04,
        f" Start\n Alt:{alt_deg[0]:.1f}°,\n Az:{az_deg[0]:.1f}°",
        color="#06d6a0",
        fontsize=8,
        fontweight="bold"
    )

    ax.text(
        x[-1], y[-1], z[-1] + 0.04,
        f" End\n Alt:{alt_deg[-1]:.1f}°,\n Az:{az_deg[-1]:.1f}°",
        color="#ef476f",
        fontsize=8,
        fontweight="bold"
    )

    # 3D camera inside the dome at the observer's eye level
    mid_idx = len(az_deg) // 2
    mean_az = float(az_deg[mid_idx])
    mean_alt = float(np.clip(np.mean(alt_deg) * 0.55, 15, 35))

    ax.set_xlim(-0.82, 0.82)
    ax.set_ylim(-0.82, 0.82)
    ax.set_zlim(0.0, 0.88)

    try:
        ax.set_box_aspect((1, 1, 0.62))
    except Exception:
        pass

    ax.view_init(elev=mean_alt, azim=-(mean_az - 90))

    ax.set_axis_off()

    title_str = "Ground Base Sky Trajectory"
    ax.set_title(
        title_str,
        color="white",
        fontweight="bold",
        pad=8
    )

    ax.legend(
        loc="upper right",
        facecolor="#140848",
        edgecolor="#2a3f66",
        labelcolor="white",
        fontsize=8
    )


# ============================================================
# 2D TIME SERIES
# ============================================================

def draw_time_series(ax, results, planet_name, parameter):

    raw_times = list(results['datetime'])

    times = [
        datetime.strptime(str(t)[:17], "%Y-%b-%d %H:%M")
        for t in raw_times
    ]

    y_vals = np.asarray(results[parameter], dtype=float)

    if len(times) != len(y_vals):
        raise ValueError("Time and parameter arrays must have equal lengths.")

    ax.plot(
        times,
        y_vals,
        marker="o",
        markersize=4,
        linestyle="-",
        color="tab:blue"
    )

    ax.set_title(
        f"{planet_name} — {parameter.replace('_', ' ').title()} vs Time"
    )

    ax.set_ylabel(parameter.replace('_', ' ').title())
    ax.set_xlabel("Time (UTC)")
    ax.grid(True, linestyle="--", alpha=0.6)

    # Dynamic date/time ticks & cursor readout for zooming
    locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
    formatter = mdates.ConciseDateFormatter(locator)

    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(formatter)
    ax.format_xdata = mdates.DateFormatter("%Y-%m-%d %H:%M")


# ============================================================
# STANDALONE SKY TRAJECTORY
# ============================================================

def plot_sky_trajectory(results, planet_name):

    fig = plt.figure(figsize=(9, 6), facecolor="#141B30")
    ax = fig.add_subplot(111, projection="3d", facecolor="#040814")

    draw_sky(ax, results, planet_name)

    plt.tight_layout()
    plt.show()

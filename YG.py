import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import sys
sys.stdout.reconfigure(encoding='utf-8')

# ==============================
# OUVERTURE
# ==============================
ds = xr.open_dataset("sep2024.nc")

# ==============================
# DETECTION DES NOMS
# ==============================
time_name = 'valid_time' if 'valid_time' in ds else 'time'
level_name = 'pressure_level' if 'pressure_level' in ds else 'level'
lat_name = 'latitude' if 'latitude' in ds else 'lat'
lon_name = 'longitude' if 'longitude' in ds else 'lon'

u_name = 'u' if 'u' in ds.data_vars else list(ds.data_vars)[0]
v_name = 'v' if 'v' in ds.data_vars else list(ds.data_vars)[1]

# ==============================
# PARAMETRES
# ==============================
time_sel = "2024-09-05T06:00:00"

# 🔥 LISTE DES NIVEAUX
levels = [500, 550, 600, 650, 700]

lat_min, lat_max = 0, 30
lon_min, lon_max = -20, 10

lat_target, lon_target = 17.150, -5.281

# ==============================
# BOUCLE SUR LES NIVEAUX
# ==============================
for level_sel in levels:

    print(f"\n=== Traitement niveau {level_sel} hPa ===")

    # --------------------------
    # SELECTION
    # --------------------------
    ds_sel = ds.sel(
        {time_name: time_sel, level_name: level_sel},
        method="nearest"
    )

    ds_zone = ds_sel.sel(
        {lat_name: slice(lat_max, lat_min),
         lon_name: slice(lon_min, lon_max)}
    )

    # --------------------------
    # VENT
    # --------------------------
    u_kn = ds_zone[u_name] * 1.94384
    v_kn = ds_zone[v_name] * 1.94384

    lon = ds_zone[lon_name].values
    lat = ds_zone[lat_name].values

    # --------------------------
    # POINT PROCHE
    # --------------------------
    point = ds_sel.sel(
        {lat_name: lat_target, lon_name: lon_target},
        method="nearest"
    )

    u_pt = float(point[u_name].values) * 1.94384
    v_pt = float(point[v_name].values) * 1.94384
    speed_pt = np.sqrt(u_pt**2 + v_pt**2)

    lat_grid = float(point[lat_name].values)
    lon_grid = float(point[lon_name].values)

    # --------------------------
    # GRILLE
    # --------------------------
    Lon2D, Lat2D = np.meshgrid(lon, lat)

    # --------------------------
    # CARTE
    # --------------------------
    fig = plt.figure(figsize=(12, 7))
    ax = plt.axes(projection=ccrs.PlateCarree())

    ax.set_extent([lon_min, lon_max, lat_min, lat_max])
    ax.coastlines()
    ax.add_feature(cfeature.BORDERS)
    # ==============================
    # GRILLE LAT/LON (IMPORTANT)
    # ==============================
    gl = ax.gridlines(
        draw_labels=True,
        linewidth=0.5,
        linestyle='--'
    )

    gl.top_labels = False
    gl.right_labels = False

    # Optionnel (plus propre)
    gl.xlabel_style = {'size': 9}
    gl.ylabel_style = {'size': 9}

    # --------------------------
    # VECTEURS
    # --------------------------
    step_lat = max(1, len(lat)//20)
    step_lon = max(1, len(lon)//20)

    ax.quiver(
        Lon2D[::step_lat, ::step_lon],
        Lat2D[::step_lat, ::step_lon],
        u_kn.values[::step_lat, ::step_lon],
        v_kn.values[::step_lat, ::step_lon],
        scale=400
    )

    # --------------------------
    # POINT
    # --------------------------
    ax.plot(lon_grid, lat_grid, 'ro')

    # --------------------------
    # TITRE
    # --------------------------
    date_str = np.datetime_as_string(ds_sel[time_name].values, unit='h')
    date_fmt, hour_utc = date_str.split("T")

    plt.title(f"Vent {level_sel} hPa - {date_fmt} {hour_utc} UTC")

    # --------------------------
    # SAUVEGARDE
    # --------------------------
    
    # ==============================
# BOITE D'INFO
# ==============================
    textstr = (
        f"Lat: {lat_grid:.2f}°\n"
        f"Lon: {lon_grid:.2f}°\n"
        f"U: {u_pt:.2f} kt\n"
        f"V: {v_pt:.2f} kt\n"
        f"|V|: {speed_pt:.2f} kt"
    )

    ax.text(
        0.02, 0.98, textstr,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
    )
    # ==============================
    # SAUVEGARDE
    # ==============================
    file_name = f"Vent_{level_sel}hPa_{date_fmt}_{hour_utc}UTC.png"
    plt.savefig(file_name, dpi=300)
    plt.close()  # éviter bug mémoire

    # ==============================
    # AFFICHAGE TERMINAL
    # ==============================
    print(f"✔ Niveau {level_sel} hPa terminé")
    print(f"   → Module du vent au point ({lat_grid:.2f}, {lon_grid:.2f}) : {speed_pt:.2f} kt")

print("\n✅ Toutes les cartes ont été générées !")
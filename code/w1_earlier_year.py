# ECO346 Lab, Part II, Q13 - World change W1: an earlier year (2018 vs 2023)
# FA24-BED-037  (37 is odd, so W1)
# Needs: pip install geopandas pandas matplotlib
# Run from the main folder of the repository:  python code/w1_earlier_year.py

import os
import re
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
os.makedirs("figures", exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "none"          # keep text as text in the SVG

GRAY = "#c9c9c9"
ORANGES = ["#feedde", "#fdbe85", "#fd8d3c", "#d94701", "#7f2704"]
BREAKS = [0, 1, 5, 10, 20, 40.01]          # the SAME limits for both years
LABELS = ["0 to 1", "1 to 5", "5 to 10", "10 to 20", "20 to 40"]
KEY = "ISO_A3_EH"                          # best key from Assignment 3


def compact_svg(path):
    """Cut coordinates to 1 decimal so the SVG file is much smaller. It looks the same."""
    txt = open(path, encoding="utf-8").read()
    txt = re.sub(r"(\d+\.\d)\d+", r"\1", txt)
    txt = re.sub(r"\s*\n\s*", "\n", txt)
    open(path, "w", encoding="utf-8").write(txt)

world = gpd.read_file(BASE + "geo/world_ne110.gpkg")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")

N = 37
focus = countries.iloc[((N - 1) % 217)]    # k-th row, Python counts from 0
print("Focus country:", focus["iso3"], focus["country"])


def one_year(year):
    d = solar[(solar["year"] == year) & solar["solar_share_elec"].notna()]
    d = d[d["iso_code"].notna()]
    return d[~d["iso_code"].str.startswith("OWID_")]


maps = {}
for year in [2018, 2023]:
    d = one_year(year)
    m = world.merge(d[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")
    maps[year] = m[m["ADMIN"] != "Antarctica"]
    has = world[KEY].isin(d["iso_code"]).sum()
    v = d.loc[d["iso_code"] == focus["iso3"], "solar_share_elec"]
    print(f"{year}: data rows {len(d)}, map units with a value {has}, "
          f"{focus['country']} {v.iloc[0] if len(v) else 'no value'}")

# which map units have a value in one year but not the other
a = set(maps[2018].loc[maps[2018]["solar_share_elec"].notna(), "ADMIN"])
b = set(maps[2023].loc[maps[2023]["solar_share_elec"].notna(), "ADMIN"])
print("value in 2018 only:", sorted(a - b), "| value in 2023 only:", sorted(b - a))
print("highest value on the map: 2018", maps[2018]["solar_share_elec"].max(),
      "| 2023", maps[2023]["solar_share_elec"].max())

fig, axs = plt.subplots(1, 2, figsize=(15, 5.4))
norm = BoundaryNorm(BREAKS, len(ORANGES))
for ax, year in zip(axs, [2018, 2023]):
    g = maps[year].to_crs("EPSG:8857")
    g["geometry"] = g.simplify(25000)          # smooth borders to 25 km so the SVG stays small
    g[g["solar_share_elec"].isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    g[g["solar_share_elec"].notna()].plot(ax=ax, column="solar_share_elec", cmap=ListedColormap(ORANGES),
                                           norm=norm, edgecolor="#8a8a8a", linewidth=0.25)
    ax.set_title(str(year), fontsize=13)
    ax.set_axis_off()
fig.suptitle("Solar share of electricity generation, 2018 and 2023", fontsize=14,
             fontweight="bold", x=0.02, ha="left")
fig.text(0.02, 0.885, "Source: Our World in Data energy dataset.  Projection: Equal Earth (EPSG:8857). "
         "Same color classes on both maps. Antarctica left out.", fontsize=9.5, color="#444444")
handles = [Patch(facecolor=c, edgecolor="#8a8a8a", linewidth=0.5, label=l) for c, l in zip(ORANGES, LABELS)]
handles.append(Patch(facecolor=GRAY, label="No data"))
fig.legend(handles=handles, title="% of electricity", loc="lower center", ncol=6, frameon=False,
           fontsize=9, title_fontsize=9)
fig.subplots_adjust(left=0.02, right=0.98, top=0.80, bottom=0.13, wspace=0.03)
fig.savefig("figures/w1_solar_2018_vs_2023.svg", bbox_inches="tight")
compact_svg("figures/w1_solar_2018_vs_2023.svg")
print("saved figures/w1_solar_2018_vs_2023.svg")

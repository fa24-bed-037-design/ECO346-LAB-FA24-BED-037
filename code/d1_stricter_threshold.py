# ECO346 Lab, Part II, Q14 - District change D1: a stricter threshold (fies_raw >= 5)
# FA24-BED-037  (37 mod 3 = 1, so D1)
# Needs: pip install geopandas pandas matplotlib mapclassify
# Run from the main folder of the repository:  python code/d1_stricter_threshold.py

import os
import re
import pandas as pd
import geopandas as gpd
import mapclassify
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
os.makedirs("figures", exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["hatch.linewidth"] = 0.7
plt.rcParams["svg.fonttype"] = "none"          # keep text as text in the SVG

GRAY = "#c9c9c9"
REDS = ["#fee5d9", "#fcae91", "#fb6a4a", "#cb181d", "#67000d"]
LAEA = "+proj=laea +lat_0=30 +lon_0=69.5 +datum=WGS84 +units=m"


def compact_svg(path):
    """Cut coordinates to 1 decimal so the SVG file is much smaller. It looks the same."""
    txt = open(path, encoding="utf-8").read()
    txt = re.sub(r"(\d+\.\d)\d+", r"\1", txt)
    txt = re.sub(r"\s*\n\s*", "\n", txt)
    open(path, "w", encoding="utf-8").write(txt)

dist_map = gpd.read_file(BASE + "geo/pak_districts_pslm2019.gpkg").to_crs(LAEA)
dist_map["geometry"] = dist_map.simplify(2000)   # smooth borders to 2 km so the SVG stays small
hh = pd.read_csv(BASE + "pslm_hh_subset.csv", usecols=["dist_code", "hhweight", "fies_raw"])
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

N = 37
focus = codes.iloc[((N - 1) % 126)]
print("Focus district:", focus["dist_code"], focus["pslm_name"])

n_hh = hh.groupby("dist_code").size()            # all households in the file
valid = hh[hh["fies_raw"].notna()]               # missing FIES left out of every share


def shares(threshold):
    w_insecure = (valid["fies_raw"] >= threshold) * valid["hhweight"]
    g = valid.assign(wi=w_insecure).groupby("dist_code")
    return 100 * g["wi"].sum() / g["hhweight"].sum()


m = dist_map.copy()
m["n_hh"] = m["dist_code"].map(n_hh)
small = m["n_hh"] < 50
f = m["dist_code"] == focus["dist_code"]
results = {}
for t in [4, 5]:
    col = f"share{t}"
    m[col] = m["dist_code"].map(shares(t))
    v = m[col].dropna()
    fj = mapclassify.FisherJenks(v, k=5)
    m.loc[v.index, f"class{t}"] = fj.yb + 1
    results[t] = fj
    print(f"\nfies_raw >= {t}: minimum {v.min():.1f}, Fisher-Jenks breaks {fj.bins.round(1)}, districts {fj.counts}")
    print(f"   {focus['pslm_name']}: share {m.loc[f, col].iloc[0]:.1f}%, class {int(m.loc[f, f'class{t}'].iloc[0])}")

change = (m["class5"] - m["class4"]).dropna()
print("\nclass change, all 126 districts: down", (change < 0).sum(), "| same", (change == 0).sum(), "| up", (change > 0).sum())
c = valid[valid["dist_code"] == focus["dist_code"]]["fies_raw"]
print(f"{focus['pslm_name']}: households with fies 4+ = {(c >= 4).sum()}, of them exactly 4 = {(c == 4).sum()}")
national = {t: 100 * ((valid["fies_raw"] >= t) * valid["hhweight"]).sum() / valid["hhweight"].sum() for t in [4, 5]}
print("all surveyed districts:", {t: round(x, 1) for t, x in national.items()})

fig, axs = plt.subplots(1, 2, figsize=(14, 7.6))
for ax, t, name in [(axs[0], 4, "Assignment 4: 4 or more of 8 FIES items"),
                    (axs[1], 5, "Stricter: 5 or more of 8 FIES items")]:
    m[m[f"class{t}"].isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.4)
    for k in range(1, 6):
        m[m[f"class{t}"] == k].plot(ax=ax, color=REDS[k - 1], edgecolor="white", linewidth=0.4)
    m[small].plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=1.0)
    pt = m[f].geometry.iloc[0].representative_point()
    ax.annotate("Chakwal\n(focus district)", (pt.x, pt.y), xytext=(105, -95), textcoords="offset points",
                fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", color="black", linewidth=0.9))
    fj, v = results[t], m[f"share{t}"].dropna()
    lows = [v.min()] + list(fj.bins[:-1])
    h = [Patch(facecolor=REDS[i], edgecolor="#8a8a8a", linewidth=0.5,
               label=f"{lows[i]:.1f} to {fj.bins[i]:.1f}  ({fj.counts[i]} districts)") for i in range(5)]
    h += [Patch(facecolor=GRAY, label="Not surveyed"),
          Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=h, title="% of households (Fisher-Jenks)", loc="upper left", frameon=False,
              fontsize=8.5, title_fontsize=9)
    ax.set_title(name, fontsize=12)
    ax.set_axis_off()
fig.suptitle("Food-insecure households under two thresholds, 2019-20", fontsize=14, fontweight="bold",
             x=0.02, y=0.985, ha="left")
fig.text(0.02, 0.925, "Source: PSLM 2019-20, weighted.  Projection: Lambert azimuthal equal-area (centre 30N, 69.5E).  "
         "Each map has its own five Fisher-Jenks classes.", fontsize=9.5, color="#444444")
fig.subplots_adjust(left=0.02, right=0.98, top=0.87, bottom=0.02, wspace=0.03)
fig.savefig("figures/d1_fies4_vs_fies5_fisher_jenks.svg", bbox_inches="tight")
compact_svg("figures/d1_fies4_vs_fies5_fisher_jenks.svg")
print("saved figures/d1_fies4_vs_fies5_fisher_jenks.svg")

# %% [markdown]
# # NYC languages: data prep
# Inputs : data-raw/nyc-language-data.csv  (Languages of New York City, ELA)
#          data-raw/nyc_nta_2020.geojson    (2020 NTA boundaries, NYC Open Data)
# Outputs: data/nyc_locations_geocoded.csv  (geocode cache, fix by hand if needed)
#          data/nyc_languages.csv           (one row per language x location)
#          data/nyc_nta_languages.geojson   (NTA polygons + language stats, for the maps)
#
# Run from the repo root:  python scripts/nyc_languages_prep.py
# Needs: pip install pandas geopandas geopy

# %%
import os
import time
import unicodedata
from collections import Counter

import geopandas as gpd
import numpy as np
import pandas as pd

RAW = "data-raw/nyc-language-data.csv"
NTA = "data-raw/nyc_nta_2020.geojson"
GEOCODE_CACHE = "data/nyc_locations_geocoded.csv"
RARE = 10_000  # "rare" = fewer speakers than this worldwide

# %% [markdown]
# ## 1. Load, clean, keep the five boroughs

# %%
df = pd.read_csv(RAW)
df.columns = [c.lower().replace(" ", "_") for c in df.columns]
df["global_speakers"] = pd.to_numeric(df["global_speakers"].str.replace(",", ""), errors="coerce")

# Locations outside NYC carry a state tag, e.g. "Edison (NJ)"
df = df[~df["location"].str.contains(r"\((?:NJ|NY|CT)\)", regex=True)].copy()
print(len(df), "rows in NYC,", df["language"].nunique(), "languages,", df["location"].nunique(), "locations")

# %% [markdown]
# ## 2. Writing script of each endonym
# Every Unicode letter is named after its script, e.g. "DEVANAGARI LETTER KA".

# %%
def detect_script(text):
    if not isinstance(text, str):
        return None
    scripts = Counter(unicodedata.name(ch, "UNKNOWN").split()[0] for ch in text if ch.isalpha())
    return scripts.most_common(1)[0][0].title() if scripts else None

df["script"] = df["endonym"].map(detect_script).replace({"Cjk": "Han"})

# %% [markdown]
# ## 3. Group the 20 world regions into 8 macro-regions

# %%
MACRO = {
    "Southern Asia": "South Asia",
    "Eastern Asia": "East & Southeast Asia", "Southeastern Asia": "East & Southeast Asia",
    "Western Africa": "Africa", "Eastern Africa": "Africa", "Middle Africa": "Africa",
    "Northern Africa": "Africa", "Southern Africa": "Africa",
    "Southern Europe": "Europe", "Eastern Europe": "Europe",
    "Western Europe": "Europe", "Northern Europe": "Europe",
    "Central America": "Latin America & Caribbean", "South America": "Latin America & Caribbean",
    "Caribbean": "Latin America & Caribbean",
    "Northern America": "North America",
    "Western Asia": "West & Central Asia", "Central Asia": "West & Central Asia",
}
df["region_group"] = df["world_region"].map(MACRO).fillna("Oceania")

# %% [markdown]
# ## 4. Geocode each location (once, cached)
# Nominatim allows 1 request per second. Results are limited to a box around NYC.
# After the first run, check the cache CSV and fix wrong coordinates by hand.

# %%
QUERY_FIX = {
    "Murray Hill-QNS": "Murray Hill, Queens",
    "Clifton": "Clifton, Staten Island",
    "Park Hill": "Park Hill, Staten Island",
    "Concourse": "Grand Concourse, Bronx",
}

if os.path.exists(GEOCODE_CACHE):
    locs = pd.read_csv(GEOCODE_CACHE)
else:
    from geopy.geocoders import Nominatim

    geocoder = Nominatim(user_agent="arvin-portfolio-nyc-languages")
    nyc_box = [(40.49, -74.27), (40.92, -73.68)]
    rows = []
    for name in sorted(df["location"].unique()):
        hit = geocoder.geocode(QUERY_FIX.get(name, f"{name}, New York"), viewbox=nyc_box, bounded=True)
        rows.append({"location": name,
                     "lat": hit.latitude if hit else None,
                     "lon": hit.longitude if hit else None,
                     "matched": hit.address if hit else None})
        time.sleep(1)
    locs = pd.DataFrame(rows)
    locs.to_csv(GEOCODE_CACHE, index=False)

print(locs["lat"].isna().sum(), "locations without coordinates")

# %% [markdown]
# ## 5. Put each location inside its NTA polygon

# %%
nta = gpd.read_file(NTA).to_crs(4326)[["nta2020", "ntaname", "boroname", "geometry"]]

pts = df.merge(locs[["location", "lat", "lon"]], on="location").dropna(subset=["lat"])
pts = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts["lon"], pts["lat"]), crs=4326)
pts = gpd.sjoin(pts, nta[["nta2020", "geometry"]], how="left", predicate="within")

outside = pts.loc[pts["nta2020"].isna(), "location"].unique()
print(len(outside), "locations outside every NTA (fix their coordinates):", list(outside))

# Spread languages that share a location in a sunflower pattern, so every
# language gets its own visible dot on the dashboard map (like languagemap.nyc)
i = pts.groupby("location").cumcount()
r = 0.0014 * np.sqrt(i)              # degrees; 52 languages spread over ~1.1 km
angle = i * 2.39996                  # golden angle in radians
pts["lat_j"] = (pts["lat"] + r * np.sin(angle)).round(5)
pts["lon_j"] = (pts["lon"] + r * np.cos(angle) / np.cos(np.radians(pts["lat"]))).round(5)

pts.drop(columns=["geometry", "index_right"]).to_csv("data/nyc_languages.csv", index=False)

# %% [markdown]
# ## 6. Language stats per NTA

# %%
def html_list(items):
    return "<br>".join(sorted(set(items)))

def language_list(g):
    return html_list(
        f"{l} ({e})" if isinstance(e, str) and e != l else l
        for l, e in zip(g["language"], g["endonym"])
    )

def non_latin(s):
    return s[s != "Latin"].dropna()

grouped = pts.groupby("nta2020")
stats = grouped.agg(
    n_languages=("language", "nunique"),
    neighbourhoods=("location", lambda s: ", ".join(sorted(s.unique()))),
    dominant_region=("region_group", lambda s: s.value_counts().index[0]),
    n_scripts_nonlatin=("script", lambda s: non_latin(s).nunique()),
    scripts_nonlatin=("script", lambda s: ", ".join(sorted(non_latin(s).unique()))),
)
stats["languages"] = grouped.apply(language_list, include_groups=False)

SIZE_RANGE = {"Smallest": "0–100", "Small": "100–1,000", "Medium": "1,000–10,000",
              "Large": "10,000–30,000", "Largest": "30,000+"}

rare = pts[pts["global_speakers"] < RARE]
rare_grouped = rare.groupby("nta2020")
rare_stats = rare_grouped.agg(n_rare=("language", "nunique"))
rare_stats["rare_languages"] = rare_grouped.apply(
    lambda g: html_list(f"{l}: {SIZE_RANGE[s]} speakers ({s})" for l, s in zip(g["language"], g["size"])),
    include_groups=False,
)
# %% [markdown]
# ## 7. Save NTA polygons with stats (simplified so the page stays light)

# %%
out = nta.merge(stats, on="nta2020", how="left").merge(rare_stats, on="nta2020", how="left")
for col in ["n_languages", "n_scripts_nonlatin", "n_rare"]:
    out[col] = out[col].fillna(0).astype(int)

out["geometry"] = out.simplify(0.0001, preserve_topology=True)  # ~10 m
out.to_file("data/nyc_nta_languages.geojson", driver="GeoJSON")

out.sort_values("n_languages", ascending=False)[["ntaname", "n_languages", "dominant_region"]].head(10)

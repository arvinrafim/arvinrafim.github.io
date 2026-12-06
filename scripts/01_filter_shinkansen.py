import geopandas as gpd
import pandas as pd                                   # BARU
from shapely.geometry import MultiLineString

n02 = gpd.read_file("data-raw/N02-25_RailroadSection.geojson").to_crs(4326)

# --- Shinkansen penuh (kode "1") ---
shin = n02[n02["N02_002"] == "1"].copy()

names = {
    "東海道新幹線": "Tokaido",
    "山陽新幹線": "Sanyo",
    "九州新幹線": "Kyushu",
    "西九州新幹線": "Nishi-Kyushu",
    "東北新幹線": "Tohoku",
    "上越新幹線": "Joetsu",
    "北陸新幹線": "Hokuriku",
    "北海道新幹線": "Hokkaido",
}
shin["line"] = shin["N02_003"].map(names)

# --- BARU: Mini-Shinkansen (tercatat sebagai jalur JR biasa) ---
b = n02.bounds
lat = (b["miny"] + b["maxy"]) / 2                     # lintang tengah tiap segmen

ou = n02["N02_003"] == "奥羽線"
tazawako = n02["N02_003"] == "田沢湖線"

yamagata = n02[ou & lat.between(37.75, 38.77)].copy()
yamagata["line"] = "Yamagata"

akita = n02[(ou & lat.between(39.46, 39.72)) | tazawako].copy()
akita["line"] = "Akita"

shin = pd.concat([shin, yamagata, akita])
print(shin["line"].value_counts())

# --- Sederhanakan, lalu kumpulkan per jalur ---
shin["geometry"] = shin.simplify(0.0005)

rows = []
for name, group in shin.groupby("line"):
    rows.append({"line": name, "geometry": MultiLineString(list(group.geometry))})

out = gpd.GeoDataFrame(rows, crs=shin.crs)
out.to_file("data/shinkansen.geojson", driver="GeoJSON")
print("Done:", len(out), "lines")
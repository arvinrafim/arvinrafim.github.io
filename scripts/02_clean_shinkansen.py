import geopandas as gpd

shin = gpd.read_file("data-raw/shinkansen_raw.geojson")   # baca file antara (kecil, cepat)

# --- Beri nama jalur yang rapi ---
lines = {
    "西九州新幹線": "Nishi-Kyushu",
    "九州新幹線": "Kyushu",
    "東海道新幹線": "Tokaido",
    "山陽新幹線": "Sanyo",
    "東北新幹線": "Tohoku",
    "上越新幹線": "Joetsu",
    "北陸新幹線": "Hokuriku",
    "北海道新幹線": "Hokkaido",
    "秋田新幹線": "Akita",
    "山形新幹線": "Yamagata",
}

def get_line(name):
    for jp, en in lines.items():
        if jp in name:
            return en
    return None

shin["line"] = shin["name"].apply(get_line)
print(shin["line"].value_counts())


from shapely.geometry import MultiLineString

# --- Sederhanakan, lalu kumpulkan per jalur ---
shin["geometry"] = shin.simplify(0.0005)

rows = []
for name, group in shin.groupby("line"):
    rows.append({"line": name, "geometry": MultiLineString(list(group.geometry))})

out = gpd.GeoDataFrame(rows, crs=shin.crs)

out.to_file("data/shinkansen.geojson", driver="GeoJSON")
print("Done:", len(out), "lines")
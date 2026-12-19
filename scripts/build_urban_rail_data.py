"""Parse the Wikipedia metro table and classify each system's name.

Categories:
  underground  - Underground, Subway, U-Bahn, Subte
  metro        - Metro, Metrorail, Metrorrey
  rapid        - Rapid transit / MRT / LRT / Mass Transit (incl. Rapid KL, Hong Kong MTR)
  other        - names with none of these words (SkyTrain, PATH, "Rail Transit", ...)
"""
import re
import sys
import pandas as pd

src, out_systems, out_countries = sys.argv[1:4]

# Hong Kong and Macau are split from mainland China so they show on the map.
SPLIT_CITY = {"Hong Kong": "Hong Kong", "Macau": "Macau"}

# Names where keyword rules would mislead
OVERRIDE = {
    "Manila Metro Rail Transit System": "rapid",  # known as MRT
    "BART": "rapid",   # Bay Area Rapid Transit
    "MARTA": "rapid",  # Metropolitan Atlanta Rapid Transit Authority
}


ISO_N3 = {
    "Algeria": "012", "Argentina": "032", "Armenia": "051", "Australia": "036",
    "Austria": "040", "Azerbaijan": "031", "Bangladesh": "050", "Belarus": "112",
    "Belgium": "056", "Brazil": "076", "Bulgaria": "100", "Canada": "124",
    "Chile": "152", "China": "156", "Colombia": "170", "Czech Republic": "203",
    "Denmark": "208", "Dominican Republic": "214", "Ecuador": "218", "Egypt": "818",
    "Finland": "246", "France": "250", "Georgia": "268", "Germany": "276",
    "Greece": "300", "Hong Kong": "344", "Hungary": "348", "India": "356",
    "Indonesia": "360", "Iran": "364", "Italy": "380", "Japan": "392",
    "Kazakhstan": "398", "Macau": "446", "Malaysia": "458", "Mexico": "484",
    "Netherlands": "528", "Nigeria": "566", "North Korea": "408", "Norway": "578",
    "Pakistan": "586", "Panama": "591", "Peru": "604", "Philippines": "608",
    "Poland": "616", "Portugal": "620", "Qatar": "634", "Romania": "642",
    "Russia": "643", "Saudi Arabia": "682", "Singapore": "702", "South Korea": "410",
    "Spain": "724", "Sweden": "752", "Switzerland": "756", "Taiwan": "158",
    "Thailand": "764", "Turkey": "792", "Ukraine": "804",
    "United Arab Emirates": "784", "United Kingdom": "826", "United States": "840",
    "Uzbekistan": "860", "Venezuela": "862", "Vietnam": "704",
}


def clean(s):
    s = re.sub(r"\[[^\]]*\]", "", s or "")
    return s.replace("\xa0", " ").strip()


def classify(name):
    if name in OVERRIDE:
        return OVERRIDE[name]
    n = name.lower()
    if re.search(r"rapid|\bmrt\b|\blrt\b|light rail transit|mass transit|transit railway", n):
        return "rapid"
    if re.search(r"subway|underground|u-bahn|subte", n):
        return "underground"
    if re.search(r"\bmetro\b|metrorail|metrorrey", n):
        return "metro"
    return "other"


year = re.compile(r"^\d{4}")
rows, city, country = [], None, None
for line in open(src, encoding="utf-8").read().splitlines()[4:]:
    f = [clean(x) for x in line.split("\t")]
    if not f or not f[0]:
        continue
    i = next(k for k in range(1, len(f)) if year.match(f[k]))
    if i >= 2:
        city = f[1]
    if i >= 3:
        country = f[2]
    rid = re.match(r"([\d,\.]+)\s*\((\d{4})", f[i + 4]) if len(f) > i + 4 else None
    km = re.match(r"([\d\.]+)\s*km", f[i + 3])
    unit = SPLIT_CITY.get(city, country)
    rows.append({
        "system": f[0],
        "city": city,
        "country": unit,
        "opened": int(f[i][:4]),
        "stations": int(re.match(r"\d+", f[i + 2]).group()),
        "length_km": float(km.group(1)) if km else None,
        "ridership_m": float(rid.group(1).replace(",", "")) if rid else None,
        "ridership_year": int(rid.group(2)) if rid else None,
        "category": classify(f[0]),
    })

df = pd.DataFrame(rows)
df["ridership_year"] = df["ridership_year"].astype("Int64")
df.to_csv(out_systems, index=False)

# Country summary: dominant naming among the three main categories,
# by number of systems (ties -> ridership) or by ridership (ties -> count).
# "other" wins only when a country has no system in the three main categories.
order = ["underground", "metro", "rapid", "other"]
summ = []
for c, g in df.groupby("country"):
    counts = g["category"].value_counts()
    rides = g.groupby("category")["ridership_m"].sum()
    main = [k for k in order[:3] if counts.get(k, 0)] or ["other"]
    top = max(main, key=lambda k: (counts.get(k, 0), rides.get(k, 0)))
    by_ride = max(main, key=lambda k: (rides.get(k, 0), counts.get(k, 0)))
    rec = {"country": c, "iso_n3": ISO_N3[c], "n_systems": len(g),
           "dominant_by_count": top, "dominant_by_ridership": by_ride}
    for k in order:
        rec[f"n_{k}"] = int(counts.get(k, 0))
    summ.append(rec)
pd.DataFrame(summ).to_csv(out_countries, index=False)

print(len(df), "systems,", len(summ), "countries")
print(df["category"].value_counts().to_string())
print(df[df.category == "other"][["system", "country"]].to_string())

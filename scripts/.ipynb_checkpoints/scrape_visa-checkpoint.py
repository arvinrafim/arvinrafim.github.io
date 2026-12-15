"""Build visa_indonesia.json from the Wikipedia page
"Visa requirements for Indonesian citizens".

Usage:
    pip install requests beautifulsoup4
    python scrape_visa.py                    # scrape Wikipedia directly
    python scrape_visa.py --text table.txt   # parse a table copied from Wikipedia

Categories follow the legend of the map on the Wikipedia page:
    F  Visa not required / free ETA / free VOA   C  Visa not required (conditional)
    V  Visa on arrival                           B  Visa on arrival or online
    E  eVisa                                     P  Visa not required with a substitute visa
    Q  Visa on arrival with a substitute visa    R  Visa required
The "sch" field is the status for holders of a Schengen visa (None = unchanged).
"""
import json
import re
import sys

URL = "https://en.wikipedia.org/wiki/Visa_requirements_for_Indonesian_citizens"

# ---------- category rules ----------

def kategori(req):
    t = req.lower()
    if "prior permission" in t:
        return "R"
    if "conditional" in t and "not required" in t:
        return "C"
    if "not required" in t:
        return "F"
    if "free eta" in t or "free visa on arrival" in t:
        return "F"
    if "electronic travel author" in t or "electronic border" in t or "entry permit on arrival" in t:
        return "F"
    on_arrival = "on arrival" in t or "e-voa" in t
    online = "evisa" in t or "online" in t or "easy visitor" in t
    if on_arrival and online:
        return "B"
    if on_arrival:
        return "V"
    if online:
        return "E"
    return "R"

# "Visa required" countries that accept another country's visa (read from the notes column)
PENGGANTI_BEBAS = ["Andorra", "Monaco", "San Marino", "Vatican City", "Argentina", "Belize",
                   "Bosnia and Herzegovina", "Canada", "Costa Rica", "Cyprus", "Dominican Republic",
                   "Ireland", "Mexico", "Montenegro", "North Macedonia", "Panama", "Kosovo", "Taiwan"]
PENGGANTI_VOA = ["Egypt", "Saudi Arabia"]

SCHENGEN = ["Austria", "Belgium", "Bulgaria", "Croatia", "Czech Republic", "Denmark", "Estonia",
            "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Italy", "Latvia",
            "Liechtenstein", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Norway", "Poland",
            "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland"]

PRANCIS = "If the Schengen visa was issued by France, is multiple-entry and valid 6 months to 5 years (since July 2026)."
# status for Schengen visa holders: (new category or None, note)
DENGAN_SCHENGEN = {
    **{n: ("S", "Schengen member: up to 90 days in any 180-day period.") for n in SCHENGEN},
    "Andorra": ("S", "Needs a multiple-entry Schengen visa to re-enter France or Spain."),
    "Monaco": ("S", "Needs a multiple-entry Schengen visa to re-enter France."),
    "San Marino": ("S", "Reached through Italy with a Schengen visa."),
    "Vatican City": ("S", "Reached through Italy with a Schengen visa."),
    "Albania": ("S", "Visa-free for 90 days with a multiple-entry Schengen visa."),
    "Belize": ("S", "Visa-free with a valid multiple-entry Schengen visa."),
    "Bosnia and Herzegovina": ("S", "Visa-free for up to 15 days with a multiple-entry Schengen visa."),
    "Cyprus": ("S", "Visa-free for 90 days in 180 with a double- or multiple-entry Schengen visa."),
    "Dominican Republic": ("S", "Visa-free with a Schengen visa."),
    "Egypt": ("S", "Visa on arrival for 30 days if the Schengen visa has been used before."),
    "Georgia": ("S", "Visa-free for 90 days in 180 with a valid Schengen visa."),
    "Mexico": ("S", "Visa-free with a valid Schengen visa."),
    "Montenegro": ("S", "Visa-free for up to 30 days (or until the visa expires)."),
    "North Macedonia": ("S", "Multiple-entry type C Schengen visa valid at least 5 days beyond the stay; up to 15 days per entry."),
    "Panama": ("S", "Visa-free with a multiple-entry Schengen visa."),
    "Saudi Arabia": ("S", "Visa on arrival for up to 90 days if a Schengen tourist/business visa has been used (entry stamp)."),
    "Kosovo": ("S", "Visa-free with a multiple-entry Schengen visa."),
    "Taiwan": ("S", "Online Travel Authorization Certificate; the Schengen visa may be valid or expired less than 10 years ago."),
    **{n: ("S", PRANCIS) for n in ["French Guiana", "French Polynesia", "French West Indies",
                                    "Mayotte", "New Caledonia", "Réunion", "Saint Pierre and Miquelon"]},
    # Not in the Wikipedia notes for Indonesians (they only mention Schengen *residence permits*).
    # Source: Netherlands Worldwide, "Do I need a visa for the Caribbean parts of the Kingdom?"
    # https://www.netherlandsworldwide.nl/travel/caribbean-visas/do-i-need-a-visa-for-the-caribbean-parts-of-the-kingdom
    **{n: ("S", "Visa-free with a valid multiple-entry Schengen visa (Dutch Caribbean visa rules, Netherlands Worldwide).")
       for n in ["Aruba", "Curaçao", "Sint Maarten", "Caribbean Netherlands"]},
    "Armenia": (None, "Visa on arrival is available to Schengen visa holders."),
    "Bahrain": (None, "Visa on arrival only for holders of a Schengen, UAE, UK, US or Saudi visa."),
    "Moldova": (None, "Can apply for an eVisa without an invitation letter."),
}

GANTI_NAMA = {"Taiwan (Republic of China)": "Taiwan", "China Hainan": "Hainan (China)",
              "Netherlands Caribbean Netherlands": "Caribbean Netherlands",
              "France French West Indies": "French West Indies",
              "Turks and Caicos": "Turks and Caicos Islands"}

REQ_POLA = re.compile(r"visa|evisa|e-voa|electronic|online|permit|permission|free", re.I)
STAY_POLA = re.compile(r"^\d+\s*(days?|months?)", re.I)


def bersih(s):
    return re.sub(r"\[(?:\d+|Note \d+)\]|\^", "", s).strip()


def rekam(nama, req, stay, notes, kelompok, induk):
    nama = GANTI_NAMA.get(nama, nama)
    if kelompok == "territory" and stay == "" and notes and STAY_POLA.match(notes[0]):  # territories: allowed stay is on the notes line
        stay, notes = notes[0].split(",")[0], notes[1:]
    cat = kategori(req)
    if cat == "R" and nama in PENGGANTI_BEBAS:
        cat = "P"
    if cat == "R" and nama in PENGGANTI_VOA:
        cat = "Q"
    s = DENGAN_SCHENGEN.get(nama)
    return {"name": nama, "group": kelompok, "parent": induk, "requirement": req, "stay": stay,
            "notes": notes, "cat": cat, "sch": {"cat": s[0], "note": s[1]} if s else None}


def dari_teks(path):
    """Parse a table copied from Wikipedia (one line per country, notes on the following lines)."""
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8")]
    out, cur, kelompok, induk = [], None, "main", None
    INDUK = {"United Kingdom", "China", "Denmark", "Netherlands", "France", "New Zealand", "United States"}

    def tutup():
        if cur:
            out.append(rekam(cur["n"], " ".join(cur["r"]).strip(), cur["s"], cur["t"], kelompok, induk))

    for raw in lines:
        if not raw.strip() or raw.startswith("Visa requirements") or raw.startswith("Country\t") or raw.startswith("Countries\t"):
            continue
        if raw.startswith("Unrecognized"):
            tutup(); cur = None; kelompok = "partial"; continue
        if raw.startswith("Dependent"):
            tutup(); cur = None; kelompok = "territory"; continue
        if kelompok == "territory" and raw.strip() in INDUK and "\t" not in raw:
            tutup(); cur = None; induk = raw.strip(); continue
        parts = raw.split("\t")
        if len(parts) >= 2 and (parts[1].strip() == "" or REQ_POLA.search(parts[1])) and (raw.startswith(" ") or kelompok == "territory"):
            tutup()
            cur = {"n": parts[0].strip(), "r": [bersih(parts[1])] if parts[1].strip() else [],
                   "s": bersih(parts[2]) if len(parts) > 2 and kelompok == "main" else "", "t": []}
            extra = [bersih(p) for p in parts[2 if kelompok != "main" else 3:] if p.strip()]
            cur["t"] += extra
            continue
        if cur is None:
            continue
        txt = bersih(raw)
        if not txt:
            continue
        # status split across lines (China)
        if not cur["t"] and re.fullmatch(r"visa (not )?required|\(conditional\)", txt, re.I):
            cur["r"].append(txt)
        else:
            cur["t"].append(txt)
    tutup()
    return out


def dari_wikipedia():
    import requests
    from bs4 import BeautifulSoup
    html = requests.get(URL, headers={"User-Agent": "peta-visa/1.0"}, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for i, tabel in enumerate(soup.select("table.wikitable")[:3]):
        kelompok = ["main", "partial", "territory"][i]
        induk = None
        for tr in tabel.select("tr"):
            sel = tr.find_all(["td", "th"])
            if len(sel) == 1:  # heading row with the sovereign country (territories)
                induk = sel[0].get_text(" ", strip=True)
                continue
            if len(sel) < 2 or tr.find("th", attrs={"scope": "col"}):
                continue
            nama = bersih(sel[0].get_text(" ", strip=True))
            req = bersih(sel[1].get_text(" ", strip=True))
            if kelompok == "main":
                stay = bersih(sel[2].get_text(" ", strip=True)) if len(sel) > 2 else ""
                sel_cat = sel[3] if len(sel) > 3 else None
            else:
                stay, sel_cat = "", sel[2] if len(sel) > 2 else None
            notes = []
            if sel_cat:
                li = sel_cat.find_all("li")
                notes = [bersih(x.get_text(" ", strip=True)) for x in li] if li else [bersih(sel_cat.get_text(" ", strip=True))]
                notes = [n for n in notes if n]
            if nama and req:
                out.append(rekam(nama, req, stay, notes, kelompok, induk))
    return out


if __name__ == "__main__":
    data = dari_teks(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--text" else dari_wikipedia()
    with open("visa_indonesia.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    hitung = {}
    for d in data:
        hitung[d["cat"]] = hitung.get(d["cat"], 0) + 1
    print(len(data), "countries & territories", hitung)

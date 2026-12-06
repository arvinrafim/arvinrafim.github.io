/* Visa map for Indonesian ordinary passport holders.
   Usage: <div id="peta-visa" data-src="visa_indonesia.json"></div> + peta-visa.css + this script.
   Data is built by scrape_visa.py from Wikipedia. */
(function () {
  const ECHARTS = "https://cdn.jsdelivr.net/npm/echarts@4.9.0/dist/echarts.min.js";
  const WORLD = "https://cdn.jsdelivr.net/npm/echarts@4.9.0/map/js/world.js";
  const WIKI = "https://en.wikipedia.org/wiki/Visa_requirements_for_Indonesian_citizens";

  const LAB = { H: "Indonesia", F: "Visa not required / free ETA / free VOA", C: "Visa not required (conditional)", V: "Visa on arrival",
    B: "Visa on arrival or online", E: "eVisa", P: "Visa not required with a substitute visa", Q: "Visa on arrival with a substitute visa",
    S: "Open with a Schengen visa", R: "Visa required" };
  const ORD = ["F", "C", "V", "B", "E", "P", "Q", "S", "R"];
  const OPEN = "FCVBS";          // counted as "visit without applying at an embassy"
  const LIGHT = "CVBEQR";        // light colours get dark badge text

  // alternative names used in the ECharts (Natural Earth) map data
  const AL = { "Bosnia and Herzegovina": ["Bosnia and Herz."], "Central African Republic": ["Central African Rep."], "Czech Republic": ["Czech Rep.", "Czechia"], "Democratic Republic of the Congo": ["Dem. Rep. Congo"], "Republic of the Congo": ["Congo"], "Dominican Republic": ["Dominican Rep."], "Equatorial Guinea": ["Eq. Guinea"], "Eswatini": ["Swaziland", "eSwatini"], "C\u00f4te d'Ivoire": ["Ivory Coast"], "Laos": ["Lao PDR"], "North Korea": ["Dem. Rep. Korea"], "South Korea": ["Korea", "Republic of Korea"], "North Macedonia": ["Macedonia"], "South Sudan": ["S. Sudan"], "Solomon Islands": ["Solomon Is."], "United States": ["United States of America"], "Russia": ["Russian Federation"], "Timor-Leste": ["East Timor"], "Northern Cyprus": ["N. Cyprus"], "Cape Verde": ["Cabo Verde"], "Tanzania": ["United Republic of Tanzania"], "Falkland Islands": ["Falkland Is."], "Brunei": ["Brunei Darussalam"], "Vietnam": ["Viet Nam"], "Gambia": ["The Gambia"], "Bahamas": ["The Bahamas"], "Marshall Islands": ["Marshall Is."], "Saint Kitts and Nevis": ["St. Kitts and Nevis"], "Saint Lucia": ["St. Lucia"], "Saint Vincent and the Grenadines": ["St. Vin. and Gren."], "Antigua and Barbuda": ["Antigua and Barb."], "S\u00e3o Tom\u00e9 and Pr\u00edncipe": ["Sao Tome and Principe"], "Vatican City": ["Vatican"], "Cayman Islands": ["Cayman Is."], "British Virgin Islands": ["British Virgin Is."], "Turks and Caicos Islands": ["Turks and Caicos Is."], "Faroe Islands": ["Faeroe Is."], "French Polynesia": ["Fr. Polynesia"], "Cook Islands": ["Cook Is."], "Northern Mariana Islands": ["N. Mariana Is."], "U.S. Virgin Islands": ["U.S. Virgin Is."], "Palestine": ["West Bank"] };

  // [lon, lat] dots for countries/territories without a polygon on the map
  const XY = { "Singapore": [103.82, 1.35], "Malta": [14.45, 35.9], "Andorra": [1.52, 42.51], "Monaco": [7.42, 43.74], "San Marino": [12.46, 43.94], "Vatican City": [12.45, 41.9], "Liechtenstein": [9.55, 47.16], "Luxembourg": [6.13, 49.8], "Bahrain": [50.56, 26.07], "Maldives": [73.5, 4.2], "Mauritius": [57.55, -20.3], "Seychelles": [55.45, -4.68], "Comoros": [43.87, -11.88], "S\u00e3o Tom\u00e9 and Pr\u00edncipe": [6.6, 0.25], "Cape Verde": [-23.6, 15.1], "Barbados": [-59.55, 13.15], "Antigua and Barbuda": [-61.8, 17.1], "Dominica": [-61.37, 15.42], "Grenada": [-61.68, 12.12], "Saint Kitts and Nevis": [-62.75, 17.3], "Saint Lucia": [-60.98, 13.9], "Saint Vincent and the Grenadines": [-61.2, 13.25], "Trinidad and Tobago": [-61.3, 10.45], "Bahamas": [-77.4, 25], "Jamaica": [-77.3, 18.1], "Kiribati": [173, 1.4], "Marshall Islands": [171.2, 7.1], "Micronesia": [158.2, 6.9], "Nauru": [166.93, -0.52], "Palau": [134.5, 7.5], "Samoa": [-172.1, -13.76], "Tonga": [-175.2, -21.2], "Tuvalu": [179.2, -8.5], "Vanuatu": [167.7, -16], "Fiji": [178, -17.8], "Solomon Islands": [160, -9.6], "Brunei": [114.7, 4.5], "Timor-Leste": [125.7, -8.8], "Qatar": [51.2, 25.3], "Lebanon": [35.9, 33.9], "Kuwait": [47.6, 29.3], "Cyprus": [33.2, 35], "Northern Cyprus": [33.6, 35.25], "Palestine": [35.2, 31.9], "Kosovo": [20.9, 42.6], "Montenegro": [19.3, 42.7], "Gambia": [-15.3, 13.45], "Djibouti": [42.6, 11.8], "Eswatini": [31.5, -26.5], "Taiwan": [121, 23.7], "Hong Kong": [114.17, 22.32], "Macau": [113.54, 22.2], "Hainan (China)": [109.8, 19.2], "Transnistria": [29.5, 47.2], "Abkhazia": [41, 43], "South Ossetia": [44, 42.3], "Anguilla": [-63.05, 18.22], "Ascension Island": [-14.35, -7.95], "Bermuda": [-64.78, 32.3], "British Virgin Islands": [-64.6, 18.43], "British Indian Ocean Territory": [72.4, -7.3], "Cayman Islands": [-81.25, 19.3], "Falkland Islands": [-59, -51.7], "Gibraltar": [-5.35, 36.14], "Guernsey": [-2.58, 49.45], "Isle of Man": [-4.55, 54.23], "Jersey": [-2.13, 49.21], "Montserrat": [-62.19, 16.74], "Saint Helena": [-5.7, -15.95], "Tristan da Cunha": [-12.28, -37.1], "Turks and Caicos Islands": [-71.8, 21.8], "Pitcairn Islands": [-130.1, -25.07], "Faroe Islands": [-6.9, 62], "Aruba": [-69.97, 12.52], "Cura\u00e7ao": [-68.99, 12.17], "Sint Maarten": [-63.05, 18.04], "Caribbean Netherlands": [-68.26, 12.15], "French Guiana": [-53.1, 3.9], "French Polynesia": [-149.4, -17.6], "French West Indies": [-61.3, 15.4], "Mayotte": [45.15, -12.8], "New Caledonia": [165.6, -21.3], "R\u00e9union": [55.5, -21.1], "Saint Pierre and Miquelon": [-56.2, 46.9], "Wallis and Futuna": [-176.2, -13.3], "Cook Islands": [-159.78, -21.24], "Niue": [-169.87, -19.05], "Tokelau": [-171.85, -9.2], "American Samoa": [-170.7, -14.3], "Guam": [144.79, 13.44], "Northern Mariana Islands": [145.7, 15.2], "Puerto Rico": [-66.5, 18.2], "U.S. Virgin Islands": [-64.9, 18.34], "Greenland": [-41, 72], "El Salvador": [-88.9, 13.8], "Belize": [-88.7, 17.2], "Equatorial Guinea": [10.3, 1.6], "Rwanda": [29.9, -2], "Burundi": [29.9, -3.4], "Lesotho": [28.2, -29.6], "Guinea-Bissau": [-15.2, 12], "Bhutan": [90.4, 27.4], "Israel": [34.9, 31.5], "Armenia": [44.9, 40.2], "Slovenia": [14.8, 46.1], "North Macedonia": [21.7, 41.6], "Albania": [20.1, 41.1], "Haiti": [-72.5, 19], "Dominican Republic": [-70.3, 18.9], "Belgium": [4.6, 50.6], "Netherlands": [5.5, 52.2], "Switzerland": [8.2, 46.8], "Denmark": [9.5, 56] };

  const norm = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z]/g, "");
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const load = src => new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); });

  async function start(root) {
    root.classList.add("pv");
    root.innerHTML = `
      <div class="pv-mapbox"><div class="pv-map" data-r="map"><div class="pv-msg">Loading world map\u2026</div></div><div class="pv-legend" data-r="leg"></div></div>
      <div class="pv-bar">
        <div class="pv-stats">
          <div class="pv-stat"><div class="pv-big" data-r="n0">\u2013</div><div class="pv-lbl" data-r="l0">Loading data\u2026</div></div>
          <div class="pv-stat pv-stat-s" data-r="s1" hidden><div class="pv-big" data-r="n1"></div><div class="pv-lbl" data-r="l1"></div></div>
        </div>
        <button class="pv-sw" data-r="sw" aria-pressed="false"><span class="pv-knob" aria-hidden="true"></span>
          <span><b>I have a Schengen visa</b><span>Show the extra destinations it opens</span></span></button>
      </div>
      <div class="pv-below">
        <div class="pv-card pv-det" data-r="det" aria-live="polite"><p class="pv-empty">Click a country on the map or in the list to see its visa requirements.</p></div>
        <div class="pv-card pv-list"><input type="search" data-r="q" placeholder="Search country\u2026" aria-label="Search country"><ul class="pv-rows" data-r="rows"></ul></div>
      </div>
      <p class="pv-src">Source: <a href="${WIKI}">Visa requirements for Indonesian citizens</a> (Wikipedia, CC BY-SA 4.0). Country notes are quoted from Wikipedia. Always check the official website of your destination before travelling.</p>`;
    const $ = k => root.querySelector(`[data-r="${k}"]`);
    // layout follows the component's own width (a Quarto column can be much narrower than the screen)
    const fit = () => { const w = root.getBoundingClientRect().width; root.classList.toggle("pv-narrow", w < 700); root.classList.toggle("pv-xs", w < 600); };
    const fitObs = new ResizeObserver(fit); fitObs.observe(root); fit();

    let rows;
    try { rows = await (await fetch(root.dataset.src || "visa_indonesia.json")).json(); }
    catch (e) { $("l0").textContent = "Could not load the data."; return; }
    const by = {}; rows.forEach(r => by[r.name] = r);

    let sch = false, sel = null, chart = null, idx = {}, back = {}; const hidden = new Set();
    const st = r => sch && r.sch && r.sch.cat ? r.sch.cat : r.cat;
    const probe = document.createElement("i"); probe.style.display = "none"; root.appendChild(probe);
    const col = v => { probe.style.color = `var(--${v})`; return getComputedStyle(probe).color; };

    function counts() {
      const n = f => rows.filter(f).length;
      const base = n(r => OPEN.includes(r.cat)), open = n(r => OPEN.includes(st(r)));
      const extra = (e, s) => ` ${e} more via eVisa and ${s} with another country's visa.`;
      $("n0").textContent = base;
      $("l0").textContent = "countries & territories Indonesians can visit without applying for a visa at an embassy (visa-free, ETA or visa on arrival)." + extra(n(r => r.cat === "E"), n(r => "PQ".includes(r.cat)));
      $("s1").hidden = !sch;
      $("n1").textContent = open;
      $("l1").textContent = "countries & territories open once you also hold a Schengen visa." + extra(n(r => st(r) === "E"), n(r => "PQ".includes(st(r))));
    }
    function legend() {
      const n = {}; rows.forEach(r => { const k = st(r); n[k] = (n[k] || 0) + 1; });
      $("leg").innerHTML = `<button disabled style="cursor:default"><i style="background:var(--H)"></i>${LAB.H}</button>` +
        ORD.filter(k => n[k]).map(k => `<button data-k="${k}" aria-pressed="${!hidden.has(k)}"><i style="background:var(--${k})"></i>${LAB[k]} <em>${n[k]}</em></button>`).join("") +
        `<button class="pv-reset" data-k="reset">Reset view</button>`;
    }
    function list() {
      const q = norm($("q").value);
      const L = rows.filter(r => !q || norm(r.name).includes(q)).sort((a, b) => ORD.indexOf(st(a)) - ORD.indexOf(st(b)) || a.name.localeCompare(b.name));
      $("rows").innerHTML = L.map(r => `<li><button data-n="${esc(r.name)}" class="${r.name === sel ? "on" : ""}"><i style="background:var(--${st(r)})"></i>${esc(r.name)}<small>${esc(r.stay)}</small></button></li>`).join("") || `<li class="pv-empty" style="padding:8px">No match.</li>`;
    }
    const badge = k => `<span class="pv-badge ${LIGHT.includes(k) ? "lt" : ""}" style="background:var(--${k})">${LAB[k]}</span>`;
    function detail(name) {
      const d = $("det");
      if (name === "Indonesia") { sel = null; d.innerHTML = `<h3>Indonesia</h3>${badge("H")}<p class="pv-empty">Home country of the passport holder.</p>`; return; }
      const r = by[name];
      if (!r) { d.innerHTML = `<h3>${esc(name)}</h3><p class="pv-empty">This area is not in the Wikipedia table.</p>`; return; }
      sel = r.name; const k = st(r);
      d.innerHTML = `<h3>${esc(r.name)}</h3>${badge(k)}
        <p class="pv-kv"><span>Requirement:</span> ${esc(r.requirement)}</p>
        ${r.stay ? `<p class="pv-kv"><span>Allowed stay:</span> ${esc(r.stay)}</p>` : ""}
        ${r.parent ? `<p class="pv-kv"><span>Territory of:</span> ${esc(r.parent)}</p>` : ""}
        ${r.notes.length ? `<ul class="pv-notes">${r.notes.map(t => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}
        ${r.sch ? `<div class="pv-sch"><b>With a Schengen visa:</b> ${esc(r.sch.note)}</div>` : ""}`;
      list();
    }
    function paint() {
      counts(); legend(); list();
      if (!chart) return;
      const N = col("N"), regs = [], pts = [];
      rows.forEach(r => {
        const k = st(r), c = hidden.has(k) ? N : col(k);
        if (idx[r.name]) regs.push({ name: idx[r.name], itemStyle: { areaColor: c }, emphasis: { itemStyle: { areaColor: c, borderColor: col("pv-ink"), borderWidth: 1.4 } } });
        else if (XY[r.name] && !hidden.has(k)) pts.push({ name: r.name, value: XY[r.name], itemStyle: { color: c } });
      });
      regs.push({ name: idx.Indonesia || "Indonesia", itemStyle: { areaColor: col("H") }, emphasis: { itemStyle: { areaColor: col("H") } } });
      chart.setOption({
        geo: { regions: regs, itemStyle: { areaColor: N, borderColor: col("pv-card"), borderWidth: .6 }, emphasis: { itemStyle: { areaColor: N }, label: { show: false } } },
        series: [{ data: pts, itemStyle: { borderColor: col("pv-card"), borderWidth: 1 } }]
      });
    }

    $("sw").addEventListener("click", e => { sch = !sch; e.currentTarget.setAttribute("aria-pressed", sch); paint(); if (sel) detail(sel); });
    $("q").addEventListener("input", list);
    $("rows").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; detail(b.dataset.n); if (chart && idx[b.dataset.n]) chart.dispatchAction({ type: "geoSelect", name: idx[b.dataset.n] }); });
    $("leg").addEventListener("click", e => {
      const b = e.target.closest("button[data-k]"); if (!b) return; const k = b.dataset.k;
      if (k === "reset") { if (chart) chart.setOption({ geo: { zoom: 1.05, center: null } }); return; }
      hidden.has(k) ? hidden.delete(k) : hidden.add(k); paint();
    });
    const themeObs = new MutationObserver(paint);
    themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "class"] });
    themeObs.observe(document.body, { attributes: true, attributeFilter: ["class"] });
    matchMedia("(prefers-color-scheme: dark)").addEventListener("change", paint);
    paint();

    try {
      if (!window.echarts) await load(ECHARTS);
      if (!echarts.getMap("world")) await load(WORLD);
    } catch (e) { $("map").innerHTML = `<div class="pv-msg">The map could not be loaded. The country list still works.</div>`; return; }

    // remove Antarctica so the inhabited world fills the map box
    if (!echarts.getMap("world-pv")) {
      const g = echarts.getMap("world").geoJson;
      echarts.registerMap("world-pv", Object.assign({}, g, { features: g.features.filter(f => !/antarc/i.test(f.properties.name)) }));
    }
    const nm = {}; echarts.getMap("world-pv").geoJson.features.forEach(f => nm[norm(f.properties.name)] = f.properties.name);
    [...rows.map(r => r.name), "Indonesia"].forEach(n => { for (const a of [n, ...(AL[n] || [])]) if (nm[norm(a)]) { idx[n] = nm[norm(a)]; back[idx[n]] = n; break; } });

    const el = $("map"); el.innerHTML = "";
    chart = echarts.init(el);
    chart.setOption({
      tooltip: { trigger: "item", formatter: p => { const r = by[back[p.name] || p.name]; return esc(back[p.name] || p.name) + (r ? "<br>" + LAB[st(r)] : ""); } },
      geo: { map: "world-pv", roam: true, scaleLimit: { min: 1, max: 14 }, zoom: 1.05, selectedMode: "single", label: { show: false }, tooltip: { show: true } },
      series: [{ type: "scatter", coordinateSystem: "geo", symbolSize: 8, data: [], zlevel: 1 }]
    });
    let last = "", lt = 0;
    const go = n => { const t = Date.now(); if (n === last && t - lt < 300) return; last = n; lt = t; detail(back[n] || n); $("det").scrollIntoView({ behavior: "smooth", block: "nearest" }); };
    chart.on("click", p => { if (p.name) go(p.name); });
    chart.on("geoselectchanged", p => { if (p.name) go(p.name); });
    const ro = new ResizeObserver(() => chart.resize()); ro.observe(el);
    setTimeout(() => chart.resize(), 300);
    paint();
  }

  const go = () => document.querySelectorAll("#peta-visa,[data-peta-visa]").forEach(start);
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", go) : go();
})();

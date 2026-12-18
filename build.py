"""Build index.html from data/trip.json, images/credits.json and map/route.js.  Run:  python3 build.py"""
import html, json, pathlib, re
here = pathlib.Path(__file__).parent
T = json.loads((here / "data/trip.json").read_text())
C = {c["name"]: c for c in json.loads((here / "images/credits.json").read_text())}
card = json.loads((here / "trip.json").read_text())
e = html.escape
used = ["dutchman", "tunnel"]

def stop(s):
    if s["photo"]:
        used.append(s["photo"])
        assert (here / "images" / (s["photo"] + ".jpg")).exists(), s["photo"]
    num = f'<span class="num {s["kind"]}">{s["n"]}</span>'
    text = f'<span class="where">{e(s["where"])}</span><h3>{e(s["name"])}</h3><p>{e(s["text"])}</p><p class="more"><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["link"])}</a></p>'
    cap = f'<figcaption>{e(s["cap"])}</figcaption>' if s.get("cap") else ""
    if s["photo"]:
        return (f'<article class="stop"><figure><img loading="lazy" src="images/{s["photo"]}.jpg" alt="{e(s.get("cap") or C[s["photo"]]["label"])}">{num}{cap}</figure>'
                f'<div class="tx">{text}</div></article>')
    return f'<article class="stop plain"><div class="tx">{num}<div>{text}</div></div></article>'

def grid(key): return '<div class="stops">' + "".join(map(stop, T[key])) + "</div>"
def glance(*rows): return '<div class="glance">' + "".join(f"<div><span>{a}</span><b>{b}</b><small>{c}</small></div>" for a, b, c in rows) + "</div>"
def head(id, kicker, title): return f'<section id="{id}"><div class="col"><div class="sh"><span class="kicker">{kicker}</span><h2>{title}</h2></div>'

# Public GPX files for Gaia GPS: same trimmed lines as the maps, no times, names, or home address.
R = json.loads((here / "map/route.js").read_text().split("=", 1)[1].rstrip().rstrip(";"))
legs = json.loads((here / "data/triangle-legs.json").read_text())
def gpx(fn, title, tracks, pins):
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<gpx version="1.1" creator="Slay Ride IV" xmlns="http://www.topografix.com/GPX/1/1">', f"<metadata><name>{e(title)}</name></metadata>"]
    for s in pins:
        nm = ("SEE: " if s["kind"] == "see" or s["where"] == "Ride by" else "STOP: ") + s["name"]
        tx = e(s["where"] + ". " + s["text"])
        o.append(f'<wpt lat="{s["at"][0]}" lon="{s["at"][1]}"><name>{e(nm)}</name><cmt>{tx}</cmt><desc>{tx}</desc></wpt>')
    for nm, pts in tracks:
        o.append(f"<trk><name>{e(nm)}</name><trkseg>" + "".join(f'<trkpt lat="{a}" lon="{b}"/>' for a, b in pts) + "</trkseg></trk>")
    (here / "gpx").mkdir(exist_ok=True)
    (here / "gpx" / fn).write_text("\n".join(o + ["</gpx>"]) + "\n")
gpx("slay-ride-friday.gpx", "Slay Ride IV - Friday", [("Friday 1 - Gilbert to Tortilla Flat", R["friday"][0]), ("Friday 2 - Tortilla Flat to Gilbert", R["friday"][1])], T["fridayStops"] + T["fridaySee"])
gpx("slay-ride-saturday.gpx", "Slay Ride IV - Saturday", [("Saturday 1 - Gilbert to Pinto Valley", R["saturday"][0]), ("Saturday 2 - Pinto Valley to Gilbert", R["saturday"][1])], T["saturdayStops"] + T["saturdaySee"])
gpx("slay-ride-saturday-triangle.gpx", "Slay Ride IV - Saturday Triangle", [("Triangle 1 - Gilbert to Superior", legs[0]), ("Triangle 2 - Superior, Winkelman, Globe", R["loop"]), ("Triangle 3 - Superior to Gilbert", legs[1])],
    [s for s in T["saturdayStops"] if "turnaround" not in s["name"] and s["name"] != "Superior"] + T["saturdaySee"] + T["loopStops"])

def dl(fn, label): return f'<p class="dl"><a href="gpx/{fn}" download>{label}<small>GPX for Gaia GPS</small></a></p>'

body = f'''<nav class="sitenav" aria-label="Page"><div class="in"><a class="brand" href="#top">Slay Ride IV</a><a class="pg" href="#friday">Friday</a><a class="pg" href="#saturday">Saturday</a><a class="pg" href="#triangle">Triangle</a><a class="pg" href="#gaia">Gaia</a><a class="pg" href="#tips">Tips</a></div></nav>
<header class="cover" id="top"><div class="col"><p class="kicker">December 18 and 19, 2026 · Arizona</p><h1>Slay Ride IV<span>Two days of desert, canyons, and copper towns</span></h1>
<p class="tagline">Saguaro Lake<b>·</b>Apache Trail<b>·</b>Queen Creek Tunnel<b>·</b>Superior</p></div><span class="credit-on">The Superstition Mountains</span></header>
{head("friday", "Day 1", "Friday: Lakes and the Apache Trail")}
<p class="lead">Out through Mesa to the Salt River and Saguaro Lake, over Usery Pass, then up the Apache Trail past Canyon Lake to Tortilla Flat and the end of the pavement.</p>
{glance(("Distance","About 107 miles","Out and back from Gilbert"),("Time","All day","With long stops"),("Road","Paved","No freeways"))}
<div class="lmap" id="m1" role="region" aria-label="Map of Friday's ride"></div>
<div class="mapnote"><span><i></i>Morning</span><span><i class="b"></i>Afternoon</span><span>Tap a pin for details.</span></div>
{dl("slay-ride-friday.gpx","Download Friday's route")}{grid("fridayStops")}<h3 class="sub">See along the way</h3>{grid("fridaySee")}</div></section>
{head("saturday", "Day 2", "Saturday: Through the Mountain")}
<p class="lead">East on US-60 to Superior, through the Queen Creek Tunnel, and up Devil's Canyon to the high country. Then turn around and ride it all again the other way.</p>
{glance(("Distance","About 127 miles","Out and back from Gilbert"),("Time","About half a day","With stops"),("High point","About 4,620 ft","Near the top of US-60"))}
<div class="lmap" id="m2" role="region" aria-label="Map of Saturday's ride and the triangle loop"></div>
<div class="mapnote"><span><i></i>Outbound</span><span><i class="b"></i>Return</span><span><i class="p"></i>Triangle loop (optional)</span></div>
{dl("slay-ride-saturday.gpx","Download Saturday's route")}{grid("saturdayStops")}<h3 class="sub">See along the way</h3>{grid("saturdaySee")}</div></section>
{head("triangle", "Saturday option", "The copper country triangle")}
<p class="lead">For a longer Saturday, leave the turnaround out and ride the triangle from Superior: south on AZ 177 to Winkelman, north on AZ 77 to Globe, and west on US-60 back through the tunnel.</p>
{glance(("The loop","92 miles","Superior to Superior"),("Whole day","About 194 miles","From Gilbert and back"),("High point","About 4,960 ft","El Capitan Pass"))}
{dl("slay-ride-saturday-triangle.gpx","Download the triangle route")}{grid("loopStops")}</div></section>
{head("gaia", "Follow along", "Load the route in Gaia GPS")}
{dl("slay-ride-friday.gpx","Friday")}{dl("slay-ride-saturday.gpx","Saturday")}{dl("slay-ride-saturday-triangle.gpx","Saturday with the triangle")}
<ol class="tips"><li>On your iPhone, tap a file above and choose <strong>Download</strong>.</li><li>Open the <strong>Files</strong> app, then Downloads. Press and hold the file, tap <strong>Share</strong>, and choose <strong>Gaia GPS</strong>.</li><li>While you have Wi-Fi, download the maps along the route for offline use.</li><li>Show one ride at a time, and follow the tracks in number order.</li></ol>
<p class="lead">Follow the line on the map. Turning it into a turn-by-turn route could send you onto the freeway. The tracks start and end at the edge of Gilbert, so you'll need your own way to the first point.</p></div></section>
{head("tips", "Good to know", "Tips")}
<ul class="tips"><li><strong>Fuel:</strong> there is no gas at Tortilla Flat. On the triangle, fill up in Winkelman.</li>
<li><strong>One-lane bridges:</strong> there are two on the Apache Trail at Canyon Lake. Ride single file.</li>
<li><strong>Layers:</strong> December mornings start cool, and the passes can be 15 degrees colder than the valley.</li>
<li><strong>Canyon Lake:</strong> the recreation sites are closed until February 28, 2027. The road stays open.</li>
<li><strong>Hours:</strong> small museums and cafes keep short hours, so call first.</li>
<li><strong>US-60 bridge work:</strong> crews are replacing the Queen Creek Bridge by the tunnel. No closures are planned through early January 2027, but check <a href="https://azdot.gov/projects/southeast-district-projects/queen-creek-and-waterfall-canyon-bridge-projects">the ADOT project page</a>.</li>
<li><strong>Roads:</strong> check <a href="https://az511.gov">az511.gov</a> the morning you ride.</li></ul></div></section>
<footer class="closing"><div class="col"><h2>Lights on, sunglasses up.</h2><p>The west end of the Queen Creek Tunnel on US-60, just above Superior.</p><div class="cta"><a href="https://andrewsouth.github.io/travel/">More trips</a></div></div></footer>
'''
credit = "; ".join(f'{e(C[n]["label"])}: <a href="{e(C[n]["page"])}">{e(C[n]["artist"])}</a>, {e(C[n]["license"])}' for n in dict.fromkeys(used))
body += f'<div class="col credits">Photos from Wikimedia Commons, resized or cropped. {credit}. Map tiles by Esri and its data providers; routes from OpenStreetMap contributors. Route lines start at the edge of Gilbert.</div>'
pins = json.dumps({k: [[s["n"], s["name"], s["text"], s["at"], s["kind"], s["url"], s["link"]] for s in v] for k, v in T.items()}, ensure_ascii=False).replace("<", "\\u003c")
js = '''
const PINS=%s;
function ride(id,lines,pins){
  const map=L.map(id,{scrollWheelZoom:false});
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',{maxZoom:17,attribution:'Tiles &copy; Esri and its data providers'}).addTo(map);
  const all=L.latLngBounds([]);
  lines.forEach(([pts,color,w])=>{L.polyline(pts,{color:'#fff',weight:w+3,opacity:.8}).addTo(map);all.extend(L.polyline(pts,{color,weight:w}).addTo(map).getBounds())});
  pins.forEach(([n,name,text,at,kind,url,link])=>{const h=document.createElement('div'),b=document.createElement('b');b.textContent=name;const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener';a.textContent=link;h.append(b,document.createElement('br'),text,document.createElement('br'),a);
    L.marker(at,{title:name,alt:name,zIndexOffset:kind==='stop'?500:0,icon:L.divIcon({className:'',iconSize:[26,26],html:'<div class="pin '+kind+'">'+n+'</div>'})}).addTo(map).bindPopup(h,{maxWidth:240});all.extend(at)});
  map.fitBounds(all,{padding:[22,22]});
}
ride('m1',[[ROUTE.friday[0],'#9b3b2e',6],[ROUTE.friday[1],'#1f5fa8',3]],[...PINS.fridaySee,...PINS.fridayStops]);
ride('m2',[[ROUTE.loop,'#6b3fa0',4],[ROUTE.saturday[0],'#9b3b2e',6],[ROUTE.saturday[1],'#1f5fa8',3]],[...PINS.loopStops,...PINS.saturdaySee,...PINS.saturdayStops]);
''' % pins

# Travel atlas card: every stop, plus the road routes thinned out (about 50 ft) so the atlas stays light.
def thin(pts, tol=0.00015):
    keep, todo = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while todo:
        a, b = todo.pop()
        (y0, x0), (y1, x1) = pts[a], pts[b]
        dy, dx = y1 - y0, (x1 - x0) * .835
        n = dy * dy + dx * dx
        far, at = 0, None
        for i in range(a + 1, b):
            py, px = pts[i][0] - y0, (pts[i][1] - x0) * .835
            u = max(0, min(1, (py * dy + px * dx) / n)) if n else 0
            q = ((py - u * dy) ** 2 + (px - u * dx) ** 2) ** .5
            if q > far: far, at = q, i
        if far > tol:
            keep.add(at); todo += [(a, at), (at, b)]
    return " ".join("%.5f,%.5f" % tuple(pts[i]) for i in sorted(keep))

main = [s for s in card["stops"] if not s.get("small")]
for m in main:      # descriptions and links for the atlas pins
    for s in (s for v in T.values() for s in v):
        if abs(s["at"][0] - m["lat"]) < .002 and abs(s["at"][1] - m["lng"]) < .002:
            m.update(info=s["text"], url=s["url"], link=s["link"])
    if m["name"].startswith("Gilbert"):
        m.update(info="Both rides start and finish here.", url="https://www.discovergilbert.com/", link="Discover Gilbert")
    assert m.get("url"), m["name"]
near = lambda s: any(abs(s["at"][0] - m["lat"]) < .002 and abs(s["at"][1] - m["lng"]) < .002 for m in main)
card["stops"] = main + [{"name": s["name"], "country": "United States", "lat": s["at"][0], "lng": s["at"][1], "small": True,
                         "info": s["text"], "url": s["url"], "link": s["link"]}
                        for v in T.values() for s in v if not near(s)]
card["paths"] = [{"name": n, "line": thin(p)} for n, p in (
    ("Friday, morning", R["friday"][0]), ("Friday, afternoon", R["friday"][1]),
    ("Saturday, outbound", R["saturday"][0]), ("Saturday, return", R["saturday"][1]),
    ("Saturday option, the triangle", R["loop"]))]
(here / "trip.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n")

d = e(card["summary"])
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Slay Ride IV</title><meta name="description" content="{d}"><meta property="og:title" content="Slay Ride IV"><meta property="og:description" content="{d}"><meta property="og:image" content="{card["site"]}images/dutchman.jpg"><meta property="og:url" content="{card["site"]}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="lib/leaflet.css"><link rel="stylesheet" href="style.css"></head>
<body>{body}<script src="lib/leaflet.js"></script><script src="map/route.js"></script><script>{js}</script></body></html>
'''
assert not re.search(r"\$\d", page), "no prices on this site"
(here / "index.html").write_text(page)
unused = set(C) - set(used)
print("index.html", len(page) // 1024, "KB; unused photos:", unused or "none")

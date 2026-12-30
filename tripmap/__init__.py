"""Compile public trip archives and Markdown scroll anchors."""

import json
import math
import re
from datetime import date
from pathlib import Path
from zipfile import ZipFile

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

DATA = Path(__file__).parent / "data"
ID = re.compile(r"[a-z0-9][a-z0-9_-]*")
FILES = ("manifest.json", "itinerary.json", "shapes.geojson")


def check(condition, message):
    if not condition:
        raise ValueError(f"tripmap: {message}")


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def fields(obj, required, optional=""):
    keys = set(required.split())
    check(keys <= obj.keys() <= keys.union(optional.split()),
          f"expected fields {required}, got {list(obj)}")


def point(p):
    return (isinstance(p, list) and len(p) == 2
            and all(type(v) in (int, float) and abs(v) <= limit
                    for v, limit in zip(p, (180, 90))))


def load_trip(trip, directory=DATA):
    check(ID.fullmatch(trip), f"invalid trip ID {trip}")
    with ZipFile(directory / f"{trip}.trip.zip") as archive:
        check(sorted(archive.namelist()) == sorted(FILES), "unexpected ZIP contents")
        manifest, itinerary, shapes = [
            json.loads(archive.read(name).decode(), object_pairs_hook=unique)
            for name in FILES
        ]
    fields(manifest, "format version id timezone language")
    fields(itinerary, "stops lines days")
    fields(shapes, "type features")
    check(manifest["format"] == "tripmap" and manifest["version"] == 2
          and manifest["id"] == trip, "wrong archive ID or version")
    check(shapes["type"] == "FeatureCollection", "expected GeoJSON FeatureCollection")
    features = {}
    for f in shapes["features"]:
        fields(f, "id type geometry properties")
        fields(f["geometry"], "type coordinates")
        fields(f["properties"], "source dataset reference attribution")
        key, geom = f["id"], f["geometry"]
        check(ID.fullmatch(key) and key not in features, f"invalid shape ID {key}")
        coords = geom["coordinates"]
        check(f["type"] == "Feature" and geom["type"] == "LineString"
              and all(map(point, coords)) and len(set(map(tuple, coords))) >= 2,
              f"invalid LineString {key}")
        props = f["properties"]
        check(props["source"] in ("recorded", "public-route"), key)
        if props["source"] == "public-route":
            check(all(props[k] for k in ("dataset", "reference", "attribution")),
                  f"missing provenance for {key}")
        features[key] = f

    stops, lines = itinerary["stops"], itinerary["lines"]
    # Reviewed station centres survive re-exports. Explicit archive points win.
    supplement = directory / f"{trip}.stops.json"
    if supplement.exists():
        points = json.loads(supplement.read_text(), object_pairs_hook=unique)
        for key, coords in points.items():
            check(key in stops and point(coords), f"invalid station supplement {key}")
            if stops[key]["point"] is None:
                stops[key]["point"] = coords
    modes = {"rail", "metro", "tram", "bus", "ferry", "air", "other"}
    for key, line in lines.items():
        fields(line, "operator name en mode")
        check(ID.fullmatch(key) and line["mode"] in modes, f"invalid line {key}")
    for key, stop in stops.items():
        fields(stop, "name en point")
        check(ID.fullmatch(key), f"invalid stop ID {key}")
        check(stop["point"] is None or point(stop["point"]), f"invalid stop {key}")
    index = {}
    used = set()
    previous = ""
    offset = 0
    for day in itinerary["days"]:
        fields(day, "date legs", "stats")
        stamp, legs = day["date"], day["legs"]
        check(date.fromisoformat(stamp).isoformat() == stamp and stamp > previous
              and legs, f"invalid day {stamp}")
        previous = stamp
        index[stamp] = (offset, offset + len(legs))
        for stat in day.get("stats", []):
            fields(stat, "mode metric value basis")
            check(stat["mode"] in modes | {"walk", "cycle", "car"}
                  and stat["basis"] in ("recorded", "estimated")
                  and stat["metric"] in ("distanceM", "movingSeconds"), stamp)
            check(math.isfinite(stat["value"]) and stat["value"] >= 0, stamp)
        for n, leg in enumerate(legs):
            fields(leg, "id journey confidence next shape " +
                   ("line via" if "line" in leg else "mode"))
            key, journey = leg["id"], leg["journey"]
            for name in (key, journey):
                check(ID.fullmatch(name) and name != "overview"
                      and not re.fullmatch(r"\d{4}-\d\d-\d\d", name), name)
            if n == 0 or legs[n-1]["journey"] != journey:
                check(journey not in index, f"duplicate journey {journey}")
                index[journey] = (offset, offset)
            check(key not in index, f"duplicate ID {key}")
            index[key] = (offset, offset + 1)
            offset += 1
            index[journey] = (index[journey][0], offset)
            continues = n+1 < len(legs) and legs[n+1]["journey"] == journey
            check(leg["next"] in (("through", "transfer") if continues else ("end",)),
                  f"invalid connection at {key}")
            check(leg["confidence"] in ("confirmed", "inferred", "unknown"), key)
            if "line" in leg:
                check(leg["line"] in lines and len(leg["via"]) >= 2
                      and all(s in stops for s in leg["via"]), f"invalid route {key}")
            else:
                check(leg["mode"] in ("walk", "cycle", "car", "other", "gap"), key)
            if leg["shape"] is not None:
                check(leg.get("mode") != "gap" and leg["shape"] in features,
                      f"invalid shape reference {key}")
                used.add(leg["shape"])
    check(used == features.keys(), "unreferenced geometry")
    return dict(**itinerary, shapes=features, language=manifest["language"]), index


def selection(expression, index):
    if expression == "overview":
        return []
    result = set()
    for token in expression.split(","):
        parts = [s.strip() for s in token.split("..")]
        check(len(parts) <= 2 and all(s in index for s in parts),
              f"unknown selection {token}")
        start, end = index[parts[0]][0], index[parts[-1]][1]
        check(start < end, f"reversed range {token}")
        result.update(range(start, end))
    return sorted(result)


class TripProcessor(Treeprocessor):
    def __init__(self, md, output):
        super().__init__(md)
        self.output = output

    def run(self, root):
        if "trip" not in self.md.Meta:
            return
        trip, = self.md.Meta["trip"]
        data, index = load_trip(trip)
        maps = 0
        for p in root.iter("p"):
            if len(p):
                continue
            text = (p.text or "").strip()
            if text == "[trip-map]":
                maps += 1
                p.tag = "aside"
                p.set("id", "trip-map")
                p.set("data-url", f"/trips/{trip}.json")
                p.text = "Interactive trip map requires JavaScript."
            elif match := re.fullmatch(r"\[trip:\s*(.*?)\]", text):
                ids = selection(match[1], index)
                p.tag = "div"
                p.set("data-trip-legs", json.dumps(ids))
                p.text = None
        check(maps == 1, f"{trip} requires one [trip-map]")
        self.output.mkdir(parents=True, exist_ok=True)
        (self.output / f"{trip}.json").write_text(
            json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")),
            encoding="utf-8")


class TripExtension(Extension):
    def __init__(self, output):
        super().__init__()
        self.output = Path(output) / "trips"

    def extendMarkdown(self, md):
        md.treeprocessors.register(TripProcessor(md, self.output), "tripmap", 15)

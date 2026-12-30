# Trip map public archive v2

Use this document as the export instructions for ChatGPT. Produce one
`<trip-id>.trip.zip` for a public blog repository. Treat every byte as public,
including filenames and ZIP metadata. The Markdown extension loads this format at build time.

## Publication boundary

Keep source recordings and the private reconstruction outside the checkout.
Create a fresh ZIP from the allowlist below. Never copy the source ZIP and
delete selected entries. Use neutral ZIP timestamps and no comments or extra
metadata. Keep the reviewed result in `tripmap/data/`.

Include local calendar dates, journey order, transport stops and lines,
route shapes and recorded GPS paths by default. Preserve full coordinate
precision and accommodation locations, including arrivals and departures.
Split tracks at recording gaps. Clip only locations the author specifically
asks to exclude. Report any omissions separately in chat.

Omit personal identifiers, device and activity IDs, raw GPX, point times,
elevation, health data, tickets, payment records, private URLs, free-form
notes and raw evidence. Use public IDs unrelated to account or recording IDs.

## Files and types

Use exactly three UTF-8 JSON files at the ZIP root. Reject duplicate keys,
unknown fields, duplicate members and non-finite numbers. All fields shown
are required unless marked optional. IDs match `[a-z0-9][a-z0-9_-]*`.
Reuse IDs from the preceding public export. Never renumber existing objects
when inserting a leg. Supply that export when regenerating a trip.

### manifest.json

```json
{
  "format": "tripmap",
  "version": 2,
  "id": "kansai-2026",
  "timezone": "Asia/Tokyo",
  "language": "ja"
}
```

Use an IANA time zone for grouping days and a BCP 47 language tag for
local names. Confirm ambiguous years with the author.

### itinerary.json

The ordered days and their ordered legs are the sole timeline. Each leg
represents one line traversal, continuous walk, other ride or unobserved
interval. A journey groups consecutive legs. This complete example records
one train continuing onto a second line.

```json
{
  "stops": {
    "kix-nankai": {"name":"関西空港","en":"Kansai Airport","point":null},
    "izumisano": {"name":"泉佐野","en":"Izumisano","point":null},
    "namba-nankai": {"name":"難波","en":"Namba","point":null}
  },
  "lines": {
    "nankai-airport": {"operator":"Nankai","name":"南海空港線","en":"Nankai Airport Line","mode":"rail"},
    "nankai-main": {"operator":"Nankai","name":"南海本線","en":"Nankai Main Line","mode":"rail"}
  },
  "days": [
    {
      "date":"2026-12-10",
      "legs":[
        {"id":"kix-airport","journey":"arrival","line":"nankai-airport","via":["kix-nankai","izumisano"],"confidence":"confirmed","next":"through","shape":null},
        {"id":"kix-main","journey":"arrival","line":"nankai-main","via":["izumisano","namba-nankai"],"confidence":"confirmed","next":"end","shape":null}
      ]
    }
  ]
}
```

- Stops and lines are dictionaries keyed by ID. Use operator-specific stops.
  Names and operators are nonempty strings. Use null for unknown English
  labels or unverified stop points. A point is [longitude, latitude] in WGS84.
- Line modes are rail, metro, tram, bus, ferry, air or other. A line leg
  references a line and at least two ordered stop IDs in via. Include known
  routing anchors without asserting every stop. For a leg without a line,
  replace line and via with mode (walk, cycle, car, other or gap).
- Dates are unique, increasing local YYYY-MM-DD values. Assign overnight
  journeys to their departure day. Journey IDs are author-friendly aliases
  such as arrival or rccs-outbound. Each occupies one contiguous run on one
  day. Leg IDs are unique across the trip. Keep leg and journey IDs disjoint.
  Reserve overview and date-shaped IDs for map controls.
- Confidence is confirmed, inferred or unknown and describes the itinerary.
  Next is through (same vehicle), transfer (change vehicle), or end (last
  leg of the journey). Use a separate gap journey for missing travel.
  A gap always has null shape. Never infer a walk solely from nearby stops.
- Optional day field stats is an array of objects with mode, metric
  (distanceM or movingSeconds), value (nonnegative number), and basis
  (recorded or estimated). Use the modes above except gap. Omit unknown
  values. Do not substitute simplified path length for recorded distance.

### shapes.geojson

```json
{"type":"FeatureCollection","features":[]}
```

Each non-null shape is the ID of one GeoJSON Feature. Use a unique string
id, a 2D LineString in travel order, and properties with exactly these keys:

| Key | Value |
| --- | --- |
| source | recorded or public-route |
| dataset | Public dataset name and version, or null for recorded |
| reference | Stable public route/source identifier, or null for recorded |
| attribution | Required public credit and licence information, or null for recorded |

Include only referenced features. Each line needs at least two distinct
positions. Longitude must be within ±180 and latitude within ±90.
Split discontinuous tracks into legs. Never bridge a gap.

## Geometry and export checks

Resolve public transit shapes only when you can access a verifiable,
redistributable source. Check operator, branch, direction, ordered anchors,
and endpoints. Trim the shape to the travelled section. Preserve attribution.
If evidence is insufficient, set shape to null. Never invent coordinates,
join stops with straight lines or export the whole network. A later offline
resolver can fill nulls using the same contract. Keep valid itinerary legs
even when their geometry is unavailable.

Before delivery, reopen the ZIP, check all rules above, resolve every
reference, and compare journey order against the source. In chat, list the
journey IDs by day, unresolved routes, privacy omissions and any uncertain
dates. Keep the report outside the ZIP.

## Article syntax

Set `Trip: kansai-2026` to select `tripmap/data/kansai-2026.trip.zip`.
Place each directive on a line of its own between blank lines.

```markdown
[trip-map]

### Arrival

[trip: arrival]

### R-CCS visit

[trip: namba-umeda, hankyu-kobe-outbound, portliner-outbound]

[trip: 2026-12-12]

[trip: overview]
```

Select a journey, leg, local date, or comma-separated union directly.
A range such as `[trip: namba-umeda..portliner-outbound]` includes both
endpoints and all intervening legs in timeline order. Use journey or leg
IDs as endpoints. Unknown IDs and reversed ranges are build errors.
A known selection without geometry should show its itinerary and leave
the map at overview. No separate scene file is needed.

The map loads Leaflet 1.9.4 from the theme and requests basemap tiles from
OpenStreetMap in the reader's browser. The build runs offline. Use the map
picker to inspect a day or journey independently of the prose. Scrolling
across the next anchor resumes section tracking. A stop with a point can
appear on its own even if the route shape is missing.

Run `python -m unittest tripmap.test_tripmap` from the repository root to
check archive loading and the draft's selections.

### Station supplements

An optional `data/<trip-id>.stops.json` maps existing stop IDs to longitude
and latitude pairs. Only missing archive coordinates are filled. The Kansai
supplement uses midpoints between station line endpoints from Japan's
[MLIT National Land Numerical Information railway dataset, 2024](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2024.html)
(N02-24 Station), matched by name, operator and line. These points determine
the viewport and markers, without implying any track alignment.

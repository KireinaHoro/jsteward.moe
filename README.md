# Source for jsteward.moe

Live here: https://jsteward.moe

The fastest way to build this is as a Nix flake.  Pushes to this repo will trigger the [flakes](https://github.com/KireinaHoro/flakes) repository to automatically bump and deploy.

## Development demo

Enable the git hook to automatically update `Modified` field of articles:

```shell
$ git config --local core.hooksPath .githooks/
```

Build the project:

```shell
$ nix build
$ python3 -m http.server --directory result --bind 127.0.0.1
```

The deployment root is located in `result/`.

## AVIF thumbnails

`nix build .#thumbnails --out-link result-thumbnails` builds the image cache
from `content/images/`, the thumbnail generator and its Python dependencies.
The site and development shell set `AVIF_CACHE` to that output. Pelican copies
only requested variants and generates missing ones on demand. Changes to
prose, templates and Tripmap reuse the cache.

## Travel maps

[Tripmap](https://github.com/KireinaHoro/tripmap) supplies the Markdown
extension, map UI and Leaflet. This site owns the article layout, credits
and public archives in `tripmap-data/`. See the
[article syntax](https://github.com/KireinaHoro/tripmap/blob/main/docs/articles.md)
and [ChatGPT export workflow](https://github.com/KireinaHoro/tripmap/blob/main/docs/chatgpt.md).

For local development, stage new files in each checkout, then run
`nix run --override-input tripmap ../tripmap`. After pushing Tripmap,
run `nix flake update tripmap` and commit the updated lock file here.

The site serves the [basemap renderer](https://github.com/KireinaHoro/jpn-oev-basemap)
and its licences at `/basemap/`. The browser fetches visible Shortbread v1
tiles from OpenStreetMap. Configure the endpoint with `data-tiles` in
`theme/templates/article.html`. Follow the [OSM vector tile policy](https://operations.osmfoundation.org/policies/vector/).
For local style work use `nix run --override-input basemap ../jpn-oev-basemap`.

The Kansai build uses a compressed OSM rail graph and reviewed relation IDs.
The original trip ZIP stays unchanged. Run `nix build .#kansai --out-link
result-kansai` to inspect the generated ZIP and station and route report.
All rail legs must resolve. Walks and bus paths remain in the source ZIP.

To refresh the graph, use a [Geofabrik Kansai extract](https://download.geofabrik.de/asia/japan/kansai.html)
and the sibling jpn-oev-basemap checkout with Python osmium 4.4.0.
The current snapshot is dated 2026-12-29 21:22:51 UTC.

```sh
python ../jpn-oev-basemap/comparison/extract.py kansai.osm.pbf > /tmp/rail.json
python ../jpn-oev-basemap/rail_index.py /tmp/rail.json tripmap-data/kansai-2026.osm.json > /tmp/kansai.osm.json.gz
cp /tmp/kansai.osm.json.gz tripmap-data/
```

Review changed relation IDs, branches and through connections before committing.
The site serves the graph under the [Open Database Licence](https://www.openstreetmap.org/copyright)
with credit to OpenStreetMap contributors.

The Kansai symbol lookup lives in `tripmap-data/kansai-2026.signs.json`.
Keep artwork and the [symbol credits](theme/static/trip-signs/credits.html)
together. The credits page links each asset to its Wikimedia Commons file
and records its author and licence.

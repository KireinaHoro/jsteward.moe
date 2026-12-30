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

The Kansai build resolves station centres and rail paths from Japan's
[MLIT N02-24 railway dataset](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2024.html)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The tracked ZIP
is the original export. Five interchange marker preferences are recorded as
MLIT station IDs in `tripmap-data/kansai-2026.mlit.json`. Use
`nix build .#kansai --out-link result-kansai` to inspect the generated ZIP
and `result-kansai/kansai-2026.report.json`. The site build requires every
rail leg to resolve. Bus routes are outside the railway dataset.

The Kansai symbol lookup lives in `tripmap-data/kansai-2026.signs.json`.
Keep artwork and the [symbol credits](theme/static/trip-signs/credits.html)
together. The credits page links each asset to its Wikimedia Commons file
and records its author and licence.

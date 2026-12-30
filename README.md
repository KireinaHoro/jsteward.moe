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

## Travel maps

[Tripmap](https://github.com/KireinaHoro/tripmap) supplies the Markdown
extension, map UI and Leaflet. This site owns the article layout, credits
and public archives in `tripmap-data/`. See the
[article syntax](https://github.com/KireinaHoro/tripmap/blob/main/docs/articles.md)
and [ChatGPT export workflow](https://github.com/KireinaHoro/tripmap/blob/main/docs/chatgpt.md).

For local development, stage new files in each checkout, then run
`nix run --override-input tripmap ../tripmap`. After pushing Tripmap,
run `nix flake update tripmap` and commit the updated lock file here.

The Kansai station supplement derives centres from the two endpoints of
each selected station segment in Japan's [MLIT N02-24 Station dataset](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2024.html)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Matches use
Japanese station name, operator and line. The archive takes precedence.

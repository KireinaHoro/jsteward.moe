{
  description = "jsteward.moe";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
    tripmap = {
      url = "github:KireinaHoro/tripmap";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    basemap = {
      url = "github:KireinaHoro/jpn-oev-basemap";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    resume = {
      url = "github:KireinaHoro/resume";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };
  outputs = inputs@{ self, nixpkgs, flake-utils, resume, tripmap, basemap }:
  with flake-utils.lib; eachSystem (defaultSystems ++ ["aarch64-darwin"]) (system: let
    pkgs = import nixpkgs { inherit system; };
    cv = "${resume.packages.${system}.default}/cv.pdf";
    myPython = pkgs.python3.withPackages (ps: with ps; [
      # FIXME: pelican 4.12.0 fails two WordPress importer tests, seemingly due to
      # pandoc; drop this override once fixed in nixpkgs
      (pelican.overridePythonAttrs (old: {
        disabledTests = (old.disabledTests or []) ++ [
          "test_preserve_verbatim_formatting"
          "test_code_in_list"
        ];
      }))
      markdown
      pillow
      tripmap.packages.${system}.default
    ]);
    kansai = tripmap.lib.mkTrip {
      inherit system;
      id = "kansai-2026";
      archive = ./tripmap-data/kansai-2026.trip.zip;
      index = ./tripmap-data/kansai.osm.json.gz;
      relations = ./tripmap-data/kansai-2026.osm.json;
      strict = true;
    };
    tripData = pkgs.runCommand "tripmap-data" {} ''
      mkdir "$out"
      cp ${./tripmap-data}/* "$out/"
      cp -f ${kansai}/*.trip.zip "$out/"
    '';
    thumbnails = pkgs.runCommand "blog-avif-thumbnails" {
      nativeBuildInputs = [ (pkgs.python3.withPackages (ps: [ ps.pillow ])) ];
    } ''
      ln -s ${./content/images} images
      python3 ${./imaging/thumbnailgen.py}
    '';
    website = pkgs.stdenvNoCC.mkDerivation {
      name = "jsteward.moe";
      src = pkgs.lib.cleanSource ./.;
      buildInputs = [ myPython ];
      buildPhase = ''
        mkdir -p $out
        python3 -m pelican
        cp -r ${basemap.packages.${system}.default} "$out/basemap"
        cp -r ${basemap.packages.${system}.maplibre} "$out/maplibre"
        cp ${./tripmap-data/kansai.osm.json.gz} $out/kansai.osm.json.gz
        cp ${cv} $out/images/
      '';
      AVIF_CACHE = thumbnails;
      TRIPMAP_DATA = tripData;
      TRIPMAP_VERSION = builtins.substring 0 12 (builtins.hashString "sha256" tripmap.narHash);
      BASEMAP_VERSION = builtins.substring 0 12 (builtins.hashString "sha256" basemap.narHash);
      COMMIT = if self ? rev then self.rev else "dirty";
    };
  in {
    checks = { inherit website; };
    apps.default = let
      serve = pkgs.writeShellApplication {
        # serve the built local tree on port 8080
        name = "serve";
        runtimeInputs = [ pkgs.caddy ];
        text = ''
          caddy file-server --listen localhost:8880 --root ${website} --access-log
        '';
      };
    in {
      type = "app";
      program = "${serve}/bin/serve";
    };
    devShells.default = pkgs.mkShell {
      AVIF_CACHE = thumbnails;
      TRIPMAP_DATA = tripData;
      buildInputs = [
        myPython
        pkgs.getopt    # getopt for imaging/collage/image-export.sh
        pkgs.exiftool
        pkgs.imagemagick
      ];
    };
    packages.default = website;
    packages.kansai = kansai;
    packages.thumbnails = thumbnails;
  });
}

#!/bin/bash
# Build the book's downloads from a finished build (tools/build_all.sh), all of
# them or those named.  Builds only: nothing here publishes.
#
#   bash tools/derivatives.sh [corpus tei epub kindle mdx]
#
#   corpus  data/derived/download/ (the HuggingFace dataset) and anthon-corpus.tar.gz
#   tei     every article validated against TEI P5, then anthon-tei.tar.gz (Zenodo)
#   epub    epub/anthon.epub, then EPUBCheck
#   kindle  epub/anthon-kindle.epub, for Kindle Previewer (open it there by hand)
#   mdx     mdx/complete/Anthon.zip, the dictionary for GoldenDict and its kind
#
# epub and mdx also fill epub/payhip/, the shop's files under the names a buyer
# sees, uploaded by hand.
set -euo pipefail
export PYTHONUTF8=1
CHECK=${EPUBCHECK:-../britannica-edition/tools/epubcheck/epubcheck.jar}
run() { uv run --no-sync python -m "$@"; }

shop() { mkdir -p epub/payhip; cp -p "$1" "epub/payhip/$2"; echo "  epub/payhip/$2"; }

uv run --no-sync python tools/site_pages.py    # the front matter is the site's
mkdir -p epub mdx
for name in ${*:-corpus tei epub kindle mdx}; do
  echo "=== $name"
  case $name in
    corpus) run wikikit.export.download ;;
    tei)    run wikikit.diagnostics.tei_validate; run wikikit.export.download tei ;;
    epub)   run wikikit.epub.build --all --out epub/anthon.epub
            java -Xmx3g -jar "$CHECK" epub/anthon.epub
            shop epub/anthon.epub Anthon-Classical-Dictionary.epub
            shop data/epub_cover.jpg cover.jpg ;;
    kindle) run wikikit.epub.build --all --target kindle --out epub/anthon-kindle.epub ;;
    mdx)    run wikikit.mdx.build --all --output mdx/complete
            shop mdx/complete/Anthon.zip Anthon-MDX.zip ;;
    *)      echo "unknown: $name" >&2; exit 2 ;;
  esac
done

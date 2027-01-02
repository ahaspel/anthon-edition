#!/bin/bash
# Put the Anthon at classicaldictionary.org.  From the repository root:
#
#   bash tools/host.sh site  [--apply | --password | --open | --shut]
#   bash tools/host.sh send  [--apply | --search]
#
# Without a flag, either only says what it would do.  `site` makes the hosting
# (wikikit.site.hosting), `send` the files and the search index
# (wikikit.site.publish).  A new site is shut to everyone until --password.
set -euo pipefail
export PYTHONIOENCODING=utf-8
# The Reference Room's own AWS account, whatever this machine's default is.
export AWS_PROFILE=personal
# The search server is the Britannica's; each book has its own index and key.
export SEARCH_HOST="${SEARCH_HOST:-search.referenceroom.org}"
export EC2_KEY="${EC2_KEY:-C:/Users/aaron/.ssh/britannica11.pem}"
case "${1:-}" in
  site) module=hosting ;;
  send) module=publish ;;
  *) sed -n '2,10p' "$0"; exit 1 ;;
esac
shift
exec uv run --no-sync --with boto3 python -m "wikikit.site.$module" "$@"

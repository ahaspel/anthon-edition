"""Print the key of this machine's own search engine (a development key, in the
engine's source; production's is never here)."""
from wikikit.site.serve import MEILI_LOCAL_KEY

print(MEILI_LOCAL_KEY)

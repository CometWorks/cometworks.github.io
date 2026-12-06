"""Downloads the public plugin statistics that Pulsar shows in game, for the plugin list pages.

Usage: python3 fetch_plugin_stats.py OUTPUT_JSON [CACHE_URL_OR_PATH]

Each stats server is asked the way Pulsar asks in anonymous mode: GET /Stats with no
player hash, so no player is identified, tracked or counted as a voter. Only the public
counts are kept. When a server cannot be reached or answers with something unexpected,
that hub keeps its last good statistics from CACHE (by default the copy published with
the live site, /plugins/stats.json), marked stale with the time they were fetched. A
hub with neither is left out and its pages show no statistics. The build never fails
because of the stats servers.
"""

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# The servers the Pulsar flavors use (Pulsar Legacy/Program.cs and Modern/Program.cs).
SERVERS = {
    "se1": "https://pluginstats.ferenczi.eu",
    "se2": "https://pluginstats2.ferenczi.eu",
}
DEFAULT_CACHE = "https://cometworks.github.io/plugins/stats.json"
USER_AGENT = "cometworks.github.io plugin catalogue (daily stats cache)"
TIMEOUT = 20
ATTEMPTS = 2


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    output = Path(sys.argv[1])
    cache = load_cache(sys.argv[2] if len(sys.argv) == 3 else DEFAULT_CACHE)
    hubs = {}
    for key, server in SERVERS.items():
        try:
            stats = fetch_stats(server)
            hubs[key] = {"server": server, "fetched": now(), "stale": False, "stats": stats}
            print(f"{key}: {len(stats)} entries from {server}")
        except Exception as e:  # noqa: BLE001 - any failure falls back to the cache
            cached = cache.get(key)
            if cached:
                hubs[key] = {**cached, "stale": True}
                print(f"{key}: {server} failed ({e}); using cached statistics from {cached['fetched']}")
            else:
                print(f"{key}: {server} failed ({e}); no cached statistics, leaving the hub out")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"hubs": hubs}, indent=1, sort_keys=True), encoding="utf-8")


def fetch_stats(server):
    error = None
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(5 * attempt)
        try:
            return parse_stats(get_json(f"{server}/Stats"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                raise  # the server asked us to back off: use the cache until the next run
            error = e
        except Exception as e:  # noqa: BLE001 - retried, then reported by the caller
            error = e
    raise error


def parse_stats(data):
    """Keeps the public counts. Tried and Vote are per-player and empty when anonymous."""
    raw = data.get("Stats") if isinstance(data, dict) else None
    if not isinstance(raw, dict) or not raw:
        raise ValueError("no Stats object in the response")
    stats = {}
    for plugin_id, s in raw.items():
        if not isinstance(s, dict):
            raise ValueError(f"bad entry for {plugin_id!r}")
        stats[plugin_id] = {
            "players": count(s, "Players"),
            "upvotes": count(s, "Upvotes"),
            "downvotes": count(s, "Downvotes"),
            # Half stars 1-10; 0 until a plugin has 50 votes (StatsServer PluginStat.Rating)
            "rating": min(count(s, "Rating"), 10),
        }
    return stats


def count(entry, name):
    value = entry.get(name, 0)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"bad {name}: {value!r}")
    return value


def load_cache(source):
    """The hubs of an earlier output of this script, or {} when it is unavailable."""
    try:
        if source.startswith(("https://", "http://")):
            data = get_json(source)
        else:
            data = json.loads(Path(source).read_text(encoding="utf-8"))
        hubs = data["hubs"]
        return {
            key: {"server": h["server"], "fetched": h["fetched"], "stats": parse_cached(h["stats"])}
            for key, h in hubs.items()
            if key in SERVERS
        }
    except Exception as e:  # noqa: BLE001 - a missing cache only matters if a server fails
        print(f"No usable statistics cache at {source} ({e})")
        return {}


def parse_cached(stats):
    return {
        plugin_id: {k: count(s, k) for k in ("players", "upvotes", "downvotes", "rating")}
        for plugin_id, s in stats.items()
    }


def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


if __name__ == "__main__":
    main()

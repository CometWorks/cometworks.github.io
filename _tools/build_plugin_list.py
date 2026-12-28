"""Writes the data of the plugin list pages from local checkouts of the plugin hubs.

Usage: python3 build_plugin_list.py HUBS_DIR OUTPUT_JSON [STATS_JSON]

HUBS_DIR has one checkout per hub, in a folder named after its key in HUBS.
Hidden entries are left out, as the loaders leave them out of their plugin lists.
STATS_JSON is the output of fetch_plugin_stats.py. Its statistics are matched to the
entries by Id, as Pulsar matches them, and hubs without statistics get none.
"""

import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

XSI_TYPE = "{http://www.w3.org/2001/XMLSchema-instance}type"

# Where each loader flavor runs, as (flavor, platform, runtime) named like the loader's
# Tools.Flavour, Tools.Platform and Tools.Runtime. Legacy runs on Mono under Proton.
HUBS = {
    "se1": {
        "title": "Space Engineers 1",
        "loader": "Pulsar",
        "repo": "CometWorks/se1-pulsar-hub",
        "environments": [
            ("Legacy", "Windows", "CLR"),
            ("Legacy", "Proton", "Mono"),
            ("Interim", "Windows", "CoreCLR"),
            ("Interim", "Linux", "CoreCLR"),
        ],
    },
    "se2": {
        "title": "Space Engineers 2",
        "loader": "Pulsar",
        "repo": "CometWorks/se2-pulsar-hub",
        "environments": [
            ("Modern", "Windows", "CoreCLR"),
            ("Modern", "Linux", "CoreCLR"),
        ],
    },
    "magnetar": {
        "title": "Magnetar",
        "loader": "Magnetar",
        "repo": "CometWorks/magnetar-hub",
        "environments": [
            ("Legacy", "Windows", "CLR"),
            ("Interim", "Windows", "CoreCLR"),
            ("Interim", "Linux", "CoreCLR"),
        ],
    },
    "quasar": {
        "title": "Quasar",
        "loader": "Quasar",
        "repo": "CometWorks/quasar-hub",
        "environments": [
            ("", "Windows", "CoreCLR"),
            ("", "Linux", "CoreCLR"),
        ],
    },
}


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    hubs_dir, output = Path(sys.argv[1]), Path(sys.argv[2])
    stats = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))["hubs"] if len(sys.argv) == 4 else {}
    data = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "hubs": [read_hub(key, hub, hubs_dir / key, stats.get(key)) for key, hub in HUBS.items()],
    }
    data["summary"] = summarize(data["hubs"])
    data["fingerprint"] = fingerprint(data["hubs"])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    for h in data["hubs"]:
        matched = sum("players" in e for e in h["plugins"] + h["mods"])
        print(f"{h['key']}: {len(h['plugins'])} plugins, {len(h['mods'])} mods, {matched} with statistics")


def read_hub(key, hub, folder, stats=None):
    entries = []
    for path in sorted((folder / "Plugins").rglob("*")):
        if path.suffix.lower() != ".xml":
            continue
        try:
            entry = read_entry(hub, path, path.relative_to(folder).as_posix())
        except ET.ParseError as e:
            sys.exit(f"{path}: {e}")
        if entry:
            entries.append(entry)
    entries.sort(key=lambda e: e["name"].casefold())
    commit = subprocess.check_output(["git", "-C", folder, "rev-parse", "HEAD"], text=True)
    envs = hub["environments"]
    if stats:
        add_stats(entries, stats["stats"])
    return {
        "key": key,
        "title": hub["title"],
        "loader": hub["loader"],
        "repo": hub["repo"],
        "commit": commit.strip(),
        "flavors": unique(f for f, _, _ in envs if f),
        "platforms": unique(p for _, p, _ in envs),
        "plugins": [e for e in entries if e["kind"] == "plugin"],
        "mods": [e for e in entries if e["kind"] == "mod"],
        "stats": {k: stats[k] for k in ("server", "fetched", "stale")} if stats else None,
    }


FLAVOR_NOTES = {"Legacy": ".NET Framework", "Interim": ".NET 10", "Modern": ".NET 10"}
PLAYER_BUCKETS = [(0, 0, "None"), (1, 9, "1–9"), (10, 49, "10–49"), (50, 99, "50–99"),
                  (100, 249, "100–249"), (250, 499, "250–499"), (500, None, "500+")]


def summarize(hubs):
    """Figures for the statistics pages. Bar widths are percentages of the largest value."""
    every = [e for h in hubs for e in h["plugins"] + h["mods"]]
    rated = [dict(e, hub=h["key"]) for h in hubs for e in h["plugins"] + h["mods"] if "players" in e]
    upvotes = sum(e["upvotes"] for e in rated)
    downvotes = sum(e["downvotes"] for e in rated)
    authors = {}
    for e in rated:
        for name in {a.strip() for a in re.split(r"[;,&]| and ", e["author"]) if a.strip()}:
            a = authors.setdefault(name, {"name": name, "players": 0, "entries": 0})
            a["players"] += e["players"]
            a["entries"] += 1
    stats_hubs = [h for h in hubs if h["stats"]]
    totals = {
        "entries": len(every),
        "plugins": sum(len(h["plugins"]) for h in hubs),
        "mods": sum(len(h["mods"]) for h in hubs),
        "authors": len({a.strip().casefold() for e in every
                        for a in re.split(r"[;,&]| and ", e["author"]) if a.strip()}),
        "installs": sum(e["players"] for e in rated),
        "votes": upvotes + downvotes,
        "approval": round(100 * upvotes / (upvotes + downvotes)) if upvotes + downvotes else 0,
        "rated": sum(e["rating"] > 0 for e in rated),
    }
    return {
        "has_stats": bool(rated),
        "updated": min((h["stats"]["fetched"] for h in stats_hubs), default=None),
        "stale": any(h["stats"]["stale"] for h in stats_hubs),
        "totals": totals,
        "display": {k: compact(v) for k, v in totals.items()},
        "hubs": scaled([{"key": h["key"], "title": h["title"], "value": len(h["plugins"]) + len(h["mods"]),
                         "plugins": len(h["plugins"]), "mods": len(h["mods"])} for h in hubs]),
        "top": {h["key"]: scaled(ranked([dict(e, value=e["players"]) for e in rated if e["hub"] == h["key"]],
                                        lambda e: (-e["players"], e["name"].casefold()))[:10])
                for h in stats_hubs},
        "best_rated": ranked([dict(e, stars=f"{e['rating'] / 2:.1f}", votes=e["upvotes"] + e["downvotes"],
                                   approval=round(100 * e["upvotes"] / (e["upvotes"] + e["downvotes"])))
                              for e in rated if e["rating"] > 0],
                             lambda e: (-e["rating"], -(e["upvotes"] - e["downvotes"]), e["name"].casefold()))[:8],
        "most_voted": scaled(ranked([dict(e, value=e["upvotes"] + e["downvotes"]) for e in rated],
                                    lambda e: (-e["value"], e["name"].casefold()))[:8]),
        "authors": scaled([dict(a, value=a["players"]) for a in
                           ranked(authors.values(), lambda a: (-a["players"], a["name"].casefold()))[:8]]),
        "distribution": {h["key"]: scaled(bucket([e["players"] for e in rated if e["hub"] == h["key"]]))
                         for h in stats_hubs},
        "compatibility": [compatibility(h) for h in hubs if h["plugins"]],
    }


def compatibility(hub):
    plugins = hub["plugins"]
    rows = [{"label": f"Runs on {p}", "count": sum(p in e["platforms"] for e in plugins)} for p in hub["platforms"]]
    if len(hub["flavors"]) > 1:
        rows += [{"label": f"{f} flavor ({FLAVOR_NOTES.get(f, f)})", "count": sum(f in e["flavors"] for e in plugins)}
                 for f in hub["flavors"]]
    for r in rows:
        r["pct"] = round(100 * r["count"] / len(plugins))
    return {"key": hub["key"], "title": hub["title"], "loader": hub["loader"], "total": len(plugins), "rows": rows}


def bucket(values):
    rows = [{"label": label, "value": sum(lo <= v and (hi is None or v <= hi) for v in values)}
            for lo, hi, label in PLAYER_BUCKETS]
    return [r for r in rows if r["value"] or r["label"] != "None"]


def ranked(items, key):
    return sorted(items, key=key)


def scaled(rows):
    """Adds pct, the bar length relative to the largest value in the chart."""
    top = max((r["value"] for r in rows), default=0)
    return [dict(r, pct=round(100 * r["value"] / top, 1) if top else 0, text=f"{r['value']:,}") for r in rows]


def compact(n):
    """Stat tile style: 1,284 / 12.9K / 1.2M."""
    if n < 10_000:
        return f"{n:,}"
    if n < 1_000_000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return f"{n / 1_000_000:.1f}M".replace(".0M", "M")


def fingerprint(hubs):
    """Hash of everything the pages show except the refresh times, so the workflow can
    skip deploying a refresh that changed nothing."""
    content = [{**h, "stats": h["stats"] and {**h["stats"], "fetched": None}} for h in hubs]
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def add_stats(entries, stats):
    """Adds players, votes and rating to each entry the stats server knows."""
    folded = {plugin_id.casefold(): s for plugin_id, s in stats.items()}
    for entry in entries:
        s = stats.get(entry["id"]) or folded.get(entry["id"].casefold())
        if s:
            entry.update(s)


def read_entry(hub, path, relpath):
    root = ET.parse(path).getroot()
    if text(root, "Hidden").lower() == "true":
        return None

    is_mod = root.get(XSI_TYPE) == "ModPlugin"
    id_ = text(root, "Id")
    if is_mod:
        source = f"https://steamcommunity.com/sharedfiles/filedetails/?id={id_}"
    else:
        # Older entries have no RepoId, the loader's GitHubPlugin.RepoId falls back to the Id
        source = f"https://github.com/{text(root, 'RepoId') or id_}"

    runtimes = split(text(root, "Runtimes"))
    platforms = split(text(root, "Platforms"))
    # Same check as the loader's Tools.IsSupportedEnvironment: empty means any
    envs = [
        (f, p)
        for f, p, r in hub["environments"]
        if (not runtimes or r.lower() in runtimes) and (not platforms or p.lower() in platforms)
    ]

    tooltip = text(root, "Tooltip")
    description = unindent(text(root, "Description"))
    entry = {
        "id": id_,
        "name": text(root, "FriendlyName") or id_,
        "author": text(root, "Author"),
        "tooltip": tooltip,
        "description": "" if description == tooltip else description,
        "kind": "mod" if is_mod else "plugin",
        "source": source,
        "hub_entry": f"https://github.com/{hub['repo']}/blob/main/{urllib.parse.quote(relpath)}",
        "environments": " ".join(f"{f}/{p}" for f, p in envs),
        "flavors": unique(f for f, _ in envs if f),
        "platforms": unique(p for _, p in envs),
    }
    if not envs:
        needs = [
            " or ".join(v)
            for v in (split(text(root, "Runtimes"), False), split(text(root, "Platforms"), False))
            if v
        ]
        entry["unavailable"] = f"Unavailable: no {hub['loader']} flavor has {' on '.join(needs)}"
    return entry


def text(root, tag):
    element = root.find(tag)
    return (element.text or "").strip() if element is not None else ""


def split(values, lower=True):
    items = [v.strip() for v in re.split("[;,]", values) if v.strip()]
    return [v.lower() for v in items] if lower else items


def unindent(description):
    return re.sub(r"\n{3,}", "\n\n", "\n".join(line.strip() for line in description.splitlines()))


def unique(values):
    return list(dict.fromkeys(values))


if __name__ == "__main__":
    main()

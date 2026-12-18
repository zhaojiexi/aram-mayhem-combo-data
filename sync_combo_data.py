"""Publish a compact, attributed snapshot of ARAMKit's published pair statistics."""

import argparse
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ARAMKIT = "https://data.aramkit.cn/"
SOURCE = "https://aramkit.cn/zh-CN"


def read_json(url):
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent": "Tide-combo-snapshot/1.0", "Accept": "application/json"})
            with urlopen(req, timeout=18) as response:
                return json.load(response)
        except HTTPError as exc:
            if exc.code < 500 and exc.code != 429:
                raise
            if attempt == 2:
                raise
            time.sleep(10 * (attempt + 1))
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(4 * (attempt + 1))


def hero_ids(resource_path):
    heroes = read_json(f"{ARAMKIT}{resource_path}/zh-CN/resources/champions.json")
    if not isinstance(heroes, dict) or not heroes or not all(re.fullmatch(r"[1-9][0-9]*", hid) for hid in heroes):
        raise ValueError("Unexpected ARAMKit champion roster")
    return sorted(map(int, heroes))


def hero_pairs(data_path, hid):
    try:
        data = read_json(f"{ARAMKIT}{data_path}/stats/all/champion-details/{hid}.json")
    finally:
        # Keep the two workers at a low request rate. A snapshot is normally fetched once per publication.
        time.sleep(1.2)
    if int(data["champion"]["id"]) != hid or not isinstance(data.get("augmentCombinations"), list):
        raise ValueError(f"Unexpected ARAMKit champion data for {hid}")
    pairs = {}
    for row in data["augmentCombinations"]:
        left, right = sorted(row["augmentIds"])
        win = row["winRate"]
        games = row["sampleCount"]
        if 0 < left < right and 0 <= win <= 1 and type(games) is int and games > 0:
            pair = (left, right)
            if pair not in pairs or games > pairs[pair][3]:
                pairs[pair] = [left, right, win, games]
    return str(hid), list(pairs.values())


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


def write_atomic(path, content):
    staged = path.with_suffix(path.suffix + ".new")
    staged.write_bytes(content)
    staged.replace(path)


def publish(output):
    index = read_json(ARAMKIT + "data/versions.json")
    upstream = next(row for row in index["versions"] if row["version"] == index["latest"])
    patch, date, revision = upstream["version"], upstream["dataDate"], upstream["dataPath"].split("/")[-1]
    output.mkdir(parents=True, exist_ok=True)
    latest = output / "latest.json"
    if latest.exists():
        current = json.loads(latest.read_bytes())
        if current["revision"] == revision:
            existing = output / current["file"]
            if existing.is_file() and hashlib.sha256(existing.read_bytes()).hexdigest() == current["sha256"]:
                print(f"Already published: {revision}", flush=True)
                return
    ids = hero_ids(upstream["resourcePath"])
    print(f"Reading {len(ids)} champion files for {revision}", flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        heroes = dict(pool.map(lambda hid: hero_pairs(upstream["dataPath"], hid), ids))
    count = sum(map(len, heroes.values()))
    if not count:
        raise ValueError("No pair statistics in this snapshot")
    header = {"schema": 1, "patch": patch, "date": date, "revision": revision,
              "build": upstream.get("buildTimeUnixMs", 0), "scope": "all", "source": SOURCE}
    package = encode({**header, "heroes": heroes})
    name = f"combos-{revision}.json"
    write_atomic(output / name, package)
    write_atomic(latest, encode({**header, "file": name, "sha256": hashlib.sha256(package).hexdigest()}))
    print(f"Published {count} pairs, {len(package):,} bytes: {name}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    publish(parser.parse_args().output)

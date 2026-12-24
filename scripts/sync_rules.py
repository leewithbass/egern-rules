#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Convert the public MetaCubeX text equivalents of MRS rule sets into Egern YAML."""
from __future__ import annotations
import argparse
import concurrent.futures
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/MetaCubeX/meta-rules-dat"
SETS = [
    "private", "private-ip", "category-ai-chat-!cn", "openai", "anthropic",
    "youtube", "google", "google-ip", "telegram", "telegram-ip", "github",
    "gitlab", "atlassian", "microsoft", "onedrive", "apple", "icloud",
    "geolocation-!cn", "cn", "cn-ip",
]
MAX_BYTES = 16 * 1024 * 1024
DOMAIN = re.compile(r"^[A-Za-z0-9_\-.*\u0080-\uffff]+(?:\.[A-Za-z0-9_\-\u0080-\uffff]+)*$")
SHA = re.compile(r"^[0-9a-f]{40}$")


def identify(key):
    return ("geoip", key[:-3]) if key.endswith("-ip") else ("geosite", key)


def fetch(key, revision, source_dir):
    family, name = identify(key)
    if source_dir:
        raw = (source_dir / f"{family}-{name}.list").read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/{revision}/geo/{family}/{name}.list"
        req = urllib.request.Request(url, headers={"User-Agent": "egern-rules-converter"})
        with urllib.request.urlopen(req, timeout=90) as response:
            raw = response.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError(f"invalid source size: {key}")
    return raw


def convert(key, raw):
    family, _ = identify(key)
    fields = {"no_resolve": True} if family == "geoip" else {}
    seen = set()
    for line in raw.decode("utf-8").splitlines():
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        if family == "geoip":
            ip = ipaddress.ip_network(value, strict=True)
            field = "ip_cidr_set" if ip.version == 4 else "ip_cidr6_set"
            value = str(ip)
        else:
            suffix = value.startswith("+.")
            value = value[2:] if suffix else value
            if not DOMAIN.fullmatch(value) or "*" in value or ".." in value or value.startswith(".") or value.endswith("."):
                raise ValueError(f"unsupported domain syntax in {key}: {value!r}")
            field = "domain_suffix_set" if suffix else "domain_set"
        if (field, value) not in seen:
            fields.setdefault(field, []).append(value)
            seen.add((field, value))
    if not seen:
        raise ValueError(f"empty rule set {key}")
    return fields, len(seen)


def render_yaml(fields):
    # JSON strings are valid YAML double-quoted scalars. This avoids third-party dependencies.
    lines = ["# Generated from MetaCubeX/meta-rules-dat (GPL-3.0). Do not edit."]
    for field, values in fields.items():
        if isinstance(values, bool):
            lines.append(f"{field}: {str(values).lower()}")
        else:
            lines.append(f"{field}:")
            lines.extend("  - " + json.dumps(v, ensure_ascii=False) for v in values)
    return ("\n".join(lines) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, help="offline input snapshots for testing only")
    parser.add_argument("--revision", help="explicit verified 40-character upstream revision")
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    if args.source_dir and not args.revision:
        parser.error("offline input requires an explicit revision")
    rev = args.revision or subprocess.check_output(
        ["git","ls-remote",UPSTREAM+".git","refs/heads/meta"], text=True, timeout=60
    ).split()[0]
    if not SHA.fullmatch(rev):
        raise ValueError("invalid upstream commit")
    old = {}
    manifest = args.output / "manifest.json"
    if manifest.exists():
        old = json.loads(manifest.read_text())["sets"]
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        jobs = {pool.submit(fetch, k, rev, args.source_dir): k for k in SETS}
        for job in concurrent.futures.as_completed(jobs):
            k = jobs[job]
            raw = job.result()
            fields, count = convert(k, raw)
            previous = old.get(k, {}).get("count", 0)
            if previous and count < previous * 0.5:
                raise ValueError(f"unexpected count decrease for {k}: {previous} -> {count}")
            yml = render_yaml(fields)
            results[k] = (yml, {"count": count, "sha256": hashlib.sha256(yml).hexdigest(),
                                "source_sha256": hashlib.sha256(raw).hexdigest()})
    if set(results) != set(SETS):
        raise ValueError("incomplete sync")
    args.output.mkdir(parents=True, exist_ok=True)
    rules = args.output / "rules"
    rules.mkdir(exist_ok=True)
    # All providers must download and validate successfully before any publication.
    data = {"upstream": UPSTREAM, "revision": rev, "sets": {k: results[k][1] for k in SETS}}
    with tempfile.TemporaryDirectory(dir=args.output) as temp:
        stage = Path(temp)
        for k in SETS:
            (stage / (k+".yaml")).write_bytes(results[k][0])
        (stage/"manifest.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
        for k in SETS:
            (stage / (k+".yaml")).replace(rules / (k+".yaml"))
        (stage/"manifest.json").replace(manifest)
    print("upstream:", rev, "sets:", len(SETS), "rules:", sum(v[1]["count"] for v in results.values()))


if __name__ == "__main__":
    main()

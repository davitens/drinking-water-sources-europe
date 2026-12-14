#!/usr/bin/env python3
"""Fetch a public web page to /tmp/opencode/pages/, working around the broken local resolver.

The machine's stub resolver fails for many .ch hosts ("could not resolve host"). This helper falls back to
DNS-over-HTTPS (https://1.1.1.1/dns-query) and then hands the address to curl with --resolve, so the page itself is
still fetched over normal HTTP(S) and nothing is read from a cache or a search engine.

    python getpage.py https://www.example.ch/path [more urls...]

Prints: status, byte count, saved path. Never writes inside the repository.
"""
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

OUT = Path("/tmp/opencode/pages")
OUT.mkdir(parents=True, exist_ok=True)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0.0.0 Safari/537.36")


def doh(host):
    url = f"https://1.1.1.1/dns-query?name={urllib.parse.quote(host)}&type=A"
    r = subprocess.run(["curl", "-s", "--max-time", "10", url, "-H", "accept: application/dns-json"],
                       capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return None
    for ans in d.get("Answer", []) or []:
        if ans.get("type") == 1:
            return ans["data"]
    return None


def name(url):
    p = urllib.parse.urlparse(url)
    path = re.sub(r"[^A-Za-z0-9]+", "_", (p.netloc + p.path))[:150]
    return OUT / f"{path}.html"


def fetch(url):
    p = urllib.parse.urlparse(url)
    host = p.hostname
    dest = name(url)
    r = subprocess.run(["curl", "-sL", "--max-time", "45", "-A", UA, "-o", str(dest),
                        "-w", "%{http_code}", url], capture_output=True, text=True)
    code = r.stdout.strip()
    if code in ("000", ""):
        ip = doh(host)
        if ip:
            port = p.port or (443 if p.scheme == "https" else 80)
            r = subprocess.run(["curl", "-sL", "--max-time", "45", "-A", UA,
                                "--resolve", f"{host}:{port}:{ip}", "-o", str(dest),
                                "-w", "%{http_code}", url], capture_output=True, text=True)
            code = r.stdout.strip() + (f" (via DoH {ip})" if r.stdout.strip() not in ("000", "") else " (DoH failed)")
    size = dest.stat().st_size if dest.exists() else 0
    return code, size, dest


if __name__ == "__main__":
    for u in sys.argv[1:]:
        code, size, dest = fetch(u)
        print(f"{code}\t{size}\t{dest}\t{u}")

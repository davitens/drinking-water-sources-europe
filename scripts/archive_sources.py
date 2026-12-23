"""Archive every source document behind the dataset's values, with a SHA-256 fingerprint for each.

    python scripts/archive_sources.py                      # download what is not archived yet, then Wayback snapshots
    python scripts/archive_sources.py --retry-failed       # also try again the URLs that failed last time
    python scripts/archive_sources.py --no-wayback         # documents only
    python scripts/archive_sources.py --pack               # zip the archive for the Zenodo deposit

Sources are the `source_url` fields of the search tables (data/municipality_source_search.csv and
data/search/<CC>[_<region>].csv, rows with status "found") and of the register, statistics and average tables
(data/places_*_communes.csv, data/places_*.gpkg, data/eurostat_national_average.csv). A field can hold several URLs
separated by "; " and a note in brackets after a URL, e.g. "(municipality 10001)" or "(UDI_PLV_2025.txt)"; the note
is dropped to get the address.

Each distinct URL is fetched once with a GET, one request per host at a time and at least DELAY seconds apart, with a
User-Agent that names the project. robots.txt is honoured unless --ignore-robots is given. A document that answers
2xx is stored as ARCHIVE/files/<sha256><ext>; identical documents share one file. URLs that fail are kept in the
manifest with their HTTP status or error, never dropped. A certificate the system cannot verify is retried without
verification and noted.

The Spanish values cite SINAC's search form, which answers POST requests only: the pages behind them were fetched by
`scripts/build_es.py fetch` into data/raw/es_sinac/cache (redes_<municipality>.html, red_<municipality>_<network>.html).
Those cached pages are archived as they are, one manifest row per page, dated by the file's modification time.

For each URL fetched by GET the Wayback Machine is asked for a snapshot: an existing capture (HTTP 200) newer than
--wayback-max-age days is used if there is one, else Save Page Now is requested (anonymously, or with the keys in
the environment variables SPN_ACCESS_KEY and SPN_SECRET, which allow more captures). Sites that exclude the Internet
Archive get a note instead. Anonymous Save Page Now takes about half a minute per page, so the snapshots take a day or
more; stop the script at any time (Ctrl-C) and run it again to go on. A host that stops answering (GIVE_UP connection
timeouts in a row; some block an address after a few hundred requests) is left pending for the next run.

Outputs: data/sources_manifest.csv (in the repository), ARCHIVE/ (default data/sources_archive/, git-ignored) with
files/, a copy of the manifest and README.txt; with --pack also ARCHIVE.zip. The script can be re-run: what is
already archived is kept.
"""
import argparse
import csv
import glob
import hashlib
import mimetypes
import os
import re
import shutil
import signal
import sys
import threading
import time
import urllib.robotparser
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

import geopandas as gpd
import pandas as pd
import requests
import urllib3

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "sources_manifest.csv"
ARCHIVE = ROOT / "data" / "sources_archive"
SINAC_CACHE = ROOT / "data" / "raw" / "es_sinac" / "cache"
SINAC = re.compile(r"^(https://sinac\.sanidad\.gob\.es/\S+) \(municipality (\d+)\)$")
UA = ("drinking-water-sources-europe source archiver/1.0 "
      "(+https://github.com/davitens/drinking-water-sources-europe)")
DELAY = 2.0          # seconds between two requests to the same host
TIMEOUT = (20, 90)   # connect, read
TRIES = 3
MAX_BYTES = 4 * 1024 ** 3
GIVE_UP = 5          # consecutive connection timeouts after which a host is left for the next run
FIELDS = ["url", "method", "retrieved_utc", "result", "http_status", "final_url", "content_type", "size_bytes",
          "sha256", "file", "note", "wayback_url", "wayback_note", "cited_in"]
EXT = {"text/html": ".html", "application/xhtml+xml": ".html", "application/pdf": ".pdf", "text/plain": ".txt",
       "text/csv": ".csv", "application/json": ".json", "application/xml": ".xml", "text/xml": ".xml",
       "application/zip": ".zip", "application/vnd.ms-excel": ".xls",
       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
       "application/msword": ".doc",
       "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
       "image/jpeg": ".jpg", "image/png": ".png"}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def cited_sources():
    """{source_url field value: set of data files citing it}."""
    tables = [ROOT / "data" / "municipality_source_search.csv",
              *sorted(Path(p) for p in glob.glob(str(ROOT / "data" / "search" / "[A-Z][A-Z]*.csv"))),
              *sorted((ROOT / "data").glob("places_*_communes.csv")), *sorted((ROOT / "data").glob("places_*.gpkg")),
              ROOT / "data" / "eurostat_national_average.csv"]
    cited = defaultdict(set)
    for path in tables:
        d = gpd.read_file(path, ignore_geometry=True) if path.suffix == ".gpkg" else pd.read_csv(path, dtype=str)
        if "source_url" not in d:
            continue
        if "status" in d:
            d = d[d["status"].eq("found")]
        for value in d["source_url"].dropna().str.strip():
            if value:
                cited[value].add(str(path.relative_to(ROOT)))
    return cited


def split_urls(value):
    """The addresses in one source_url field: "; "-separated, a bracketed note after an address dropped."""
    urls = []
    for part in value.split("; "):
        part = re.sub(r"\s+\([^()]*\)$", "", part.strip())
        if part.startswith(("http://", "https://")):
            urls.append(part)
    return urls


def ext_for(content_type, url):
    ext = EXT.get(content_type)
    if not ext:
        ext = Path(urlsplit(url).path).suffix.lower()
        ext = ext if re.fullmatch(r"\.[a-z0-9]{1,5}", ext) else (mimetypes.guess_extension(content_type or "") or "")
    return ext


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Host:
    """Serialises the requests to one host and keeps DELAY between them."""
    locks = defaultdict(threading.Lock)
    last = {}

    @classmethod
    def wait(cls, host, delay):
        with cls.locks[host]:
            pause = cls.last.get(host, 0) + delay - time.monotonic()
            if pause > 0:
                time.sleep(pause)
            cls.last[host] = time.monotonic()


class Archiver:
    def __init__(self, out, delay, ignore_robots):
        self.out, self.delay, self.ignore_robots = out, delay, ignore_robots
        self.files = out / "files"
        self.files.mkdir(parents=True, exist_ok=True)
        self.robots = {}
        self.local = threading.local()

    def session(self):
        if not hasattr(self.local, "s"):
            self.local.s = requests.Session()
            self.local.s.headers["User-Agent"] = UA
        return self.local.s

    def allowed(self, url):
        parts = urlsplit(url)
        base = f"{parts.scheme}://{parts.netloc}"
        if base not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                Host.wait(parts.netloc, self.delay)
                r = self.session().get(base + "/robots.txt", timeout=TIMEOUT, verify=False)
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except requests.RequestException:
                rp.parse([])
            self.robots[base] = rp
        return self.robots[base].can_fetch(UA, url)

    def fetch(self, url):
        """One manifest row for a GET of url."""
        row = {"url": url, "method": "GET", "retrieved_utc": now()}
        if not self.ignore_robots and not self.allowed(url):
            return {**row, "result": "robots_disallowed", "note": "robots.txt disallows this path"}
        host, verify, notes, error = urlsplit(url).netloc, True, [], ""
        for attempt in range(TRIES):
            Host.wait(host, self.delay)
            row["retrieved_utc"] = now()
            try:
                with self.session().get(url, timeout=TIMEOUT, stream=True, verify=verify) as r:
                    row.update(http_status=r.status_code, final_url=r.url if r.url != url else "",
                               content_type=r.headers.get("Content-Type", "").split(";")[0].strip().lower())
                    if r.status_code in (429, 500, 502, 503, 504) and attempt < TRIES - 1:
                        wait = r.headers.get("Retry-After", "")
                        time.sleep(min(int(wait), 120) if wait.isdigit() else 10 * (attempt + 1))
                        continue
                    if not 200 <= r.status_code < 300:
                        return {**row, "result": "http_error", "note": "; ".join(notes)}
                    return {**row, **self.store(r, url), "note": "; ".join(notes)}
            except requests.exceptions.SSLError as e:
                if verify:
                    verify, error = False, str(e)
                    notes.append("TLS certificate not verified")
                    continue
                error = str(e)
            except TooLarge:
                return {**row, "result": "too_large", "note": f"larger than {MAX_BYTES} bytes, not stored"}
            except requests.RequestException as e:
                error = f"{type(e).__name__}: {e}"
                time.sleep(5 * (attempt + 1))
        notes.append(re.sub(r"\s+", " ", error)[:300])
        return {**row, "result": "network_error", "note": "; ".join(notes)}

    def store(self, response, url):
        tmp = self.files / f".part-{threading.get_ident()}"
        sha, size = hashlib.sha256(), 0
        with open(tmp, "wb") as f:
            for chunk in response.iter_content(1 << 16):
                size += len(chunk)
                if size > MAX_BYTES:
                    f.close()
                    tmp.unlink()
                    raise TooLarge
                sha.update(chunk)
                f.write(chunk)
        return self.keep(tmp, sha.hexdigest(), size, ext_for(response.headers.get("Content-Type", "")
                                                             .split(";")[0].strip().lower(), url), move=True)

    def keep(self, path, digest, size, ext, move=False):
        name = f"{digest}{ext}"
        target = self.files / name
        if target.exists():
            if move:
                path.unlink()
        elif move:
            os.replace(path, target)
        else:
            shutil.copyfile(path, target)
        return {"result": "archived", "size_bytes": size, "sha256": digest, "file": f"files/{name}"}


class TooLarge(Exception):
    pass


class Wayback:
    """Snapshot URL for a page: a recent existing capture, else Save Page Now."""

    def __init__(self, max_age_days, delay):
        self.since = (datetime.now(timezone.utc) - timedelta(days=max_age_days)).strftime("%Y%m%d%H%M%S")
        self.delay = delay
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        key, secret = os.environ.get("SPN_ACCESS_KEY"), os.environ.get("SPN_SECRET")
        self.auth = {"Authorization": f"LOW {key}:{secret}"} if key and secret else {}

    def existing(self, url):
        for attempt in range(TRIES):
            Host.wait("web.archive.org/cdx", 1.0)
            try:
                r = self.s.get("https://web.archive.org/cdx/search/cdx", timeout=TIMEOUT,
                               params={"url": url, "output": "json", "fl": "timestamp,original",
                                       "filter": "statuscode:200", "from": self.since, "limit": "-1"})
                if r.status_code == 200:
                    rows = r.json() if r.text.strip() else []
                    return f"https://web.archive.org/web/{rows[-1][0]}/{rows[-1][1]}" if len(rows) > 1 else ""
                if r.status_code == 403:
                    return None
            except (requests.RequestException, ValueError):
                pass
            time.sleep(10 * (attempt + 1))
        return ""

    def save(self, url):
        """(snapshot url, note)."""
        note = ""
        for attempt in range(TRIES):
            Host.wait("web.archive.org/save", self.delay)
            try:
                if self.auth:
                    r = self.s.post("https://web.archive.org/save", data={"url": url}, timeout=(20, 180),
                                    headers={**self.auth, "Accept": "application/json"})
                    job = r.json().get("job_id") if r.status_code == 200 else None
                    if job:
                        return self.wait_job(job)
                    note = f"Save Page Now: HTTP {r.status_code} {r.text[:120]}"
                else:
                    r = self.s.get("https://web.archive.org/save/" + url, timeout=(20, 180), allow_redirects=False)
                    loc = r.headers.get("Location", "")
                    if r.status_code in (301, 302) and "/web/" in loc:
                        return loc, ""
                    note = f"Save Page Now: HTTP {r.status_code}"
                    if r.status_code in (403, 451) or "excluded" in r.text[:2000].lower():
                        return "", "Save Page Now refused (site excluded from the Wayback Machine)"
                if r.status_code == 429:
                    time.sleep(120)
            except requests.RequestException as e:
                note = f"Save Page Now: {type(e).__name__}"
            time.sleep(20 * (attempt + 1))
        return "", note

    def wait_job(self, job):
        for _ in range(40):
            time.sleep(6)
            try:
                st = self.s.get(f"https://web.archive.org/save/status/{job}", headers=self.auth, timeout=TIMEOUT).json()
            except (requests.RequestException, ValueError):
                continue
            if st.get("status") == "success":
                return f"https://web.archive.org/web/{st['timestamp']}/{st['original_url']}", ""
            if st.get("status") == "error":
                return "", f"Save Page Now: {st.get('status_ext', 'error')}"
        return "", "Save Page Now: no answer"

    def snapshot(self, url):
        found = self.existing(url)
        if found is None:
            return "", "site excluded from the Wayback Machine"
        if found:
            return found, ""
        return self.save(url)


def sinac_rows(value, cache, archiver):
    """Cached SINAC pages for one 'SINAC form (municipality N)' citation."""
    base, muni = SINAC.match(value).groups()
    pages = sorted(cache.glob(f"redes_{muni}.html")) + sorted(cache.glob(f"red_{muni}_*.html"))
    if not pages:
        return [{"url": value, "method": "POST (cache)", "result": "missing_cache",
                 "note": f"no redes_{muni}.html in {cache}"}]
    rows = []
    for page in pages:
        data = page.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        when = datetime.fromtimestamp(page.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows.append({"url": value, "method": "POST (cache)", "retrieved_utc": when, "http_status": 200,
                     "content_type": "text/html", **archiver.keep(page, digest, len(data), ".html"),
                     "note": f"{page.name}, fetched by scripts/build_es.py fetch from {base}"})
    return rows


def read_manifest():
    if not MANIFEST.exists():
        return []
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_manifest(rows, snaps, out):
    rows = sorted(({**r, **snaps.get(r["url"], {})} for r in rows), key=lambda r: (r["url"], r.get("file", "")))
    tmp = MANIFEST.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, MANIFEST)
    shutil.copyfile(MANIFEST, out / "sources_manifest.csv")


def readme(out):
    (out / "README.txt").write_text(
        "Source documents of 'Drinking Water Sources of Europe'\n"
        "https://github.com/davitens/drinking-water-sources-europe\n\n"
        "files/<sha256><ext> are the documents cited in the dataset's source_url fields, as retrieved by\n"
        "scripts/archive_sources.py. sources_manifest.csv lists, for every cited URL, the retrieval date (UTC), HTTP\n"
        "status, content type, size, SHA-256, archived file and Wayback Machine snapshot; URLs that could not be\n"
        "retrieved are listed with their status. Check a file with: sha256sum files/<name>.\n\n"
        "The documents are third-party publications, archived for verification of the dataset. Each remains under\n"
        "its publisher's terms (recorded in data/search/<CC>/reuse.csv of the repository where found); the CC BY 4.0\n"
        "licence of the dataset does not apply to them.\n", encoding="utf-8")


def pack(out):
    target = out.with_suffix(".zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for name in ("README.txt", "sources_manifest.csv"):
            z.write(out / name, f"{out.name}/{name}")
        for path in sorted((out / "files").iterdir()):
            if not path.name.startswith("."):
                z.write(path, f"{out.name}/files/{path.name}",
                        zipfile.ZIP_STORED if path.suffix in (".zip", ".xlsx", ".docx", ".jpg", ".png", ".gz")
                        else zipfile.ZIP_DEFLATED)
    print(f"{target} {target.stat().st_size / 1e9:.2f} GB")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=ARCHIVE, help="archive folder (default data/sources_archive)")
    ap.add_argument("--sinac-cache", type=Path, default=SINAC_CACHE)
    ap.add_argument("--retry-failed", action="store_true", help="fetch again the URLs that failed last time")
    ap.add_argument("--no-wayback", action="store_true")
    ap.add_argument("--ignore-robots", action="store_true")
    ap.add_argument("--delay", type=float, default=DELAY, help="seconds between requests to one host")
    ap.add_argument("--workers", type=int, default=24, help="hosts fetched in parallel")
    ap.add_argument("--wayback-workers", type=int, default=2)
    ap.add_argument("--wayback-delay", type=float, default=8.0, help="seconds between Save Page Now requests")
    ap.add_argument("--wayback-max-age", type=int, default=365, help="days an existing capture counts as recent")
    ap.add_argument("--pack", action="store_true", help="only zip the archive folder for the Zenodo deposit")
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.pack:
        return pack(out)

    cited = cited_sources()
    archiver = Archiver(out, args.delay, args.ignore_robots)
    sinac = sorted(v for v in cited if SINAC.match(v))
    urls = defaultdict(set)
    for value, tables in cited.items():
        for url in ([] if SINAC.match(value) else split_urls(value)) + \
                   ([SINAC.match(value).group(1)] if SINAC.match(value) else []):
            urls[url] |= tables
    for value in sinac:
        urls[SINAC.match(value).group(1)] |= cited[value]

    old = {}
    for r in read_manifest():
        old.setdefault(r["url"], []).append(r)
    rows = {}   # url -> list of rows
    for value in sinac:
        rows[value] = sinac_rows(value, args.sinac_cache, archiver)
        for r in rows[value]:
            r["cited_in"] = " ".join(sorted(cited[value]))
    todo, snaps = [], {}
    for url in sorted(urls):
        prev = old.get(url, [{"url": url, "result": "pending"}])
        rows[url] = prev
        if prev[0]["result"] == "pending" or (args.retry_failed and prev[0]["result"] != "archived"):
            todo.append(url)
        if prev[0].get("wayback_url") or prev[0].get("wayback_note"):
            snaps[url] = {"wayback_url": prev[0].get("wayback_url", ""), "wayback_note": prev[0].get("wayback_note", "")}
        for r in rows[url]:
            r["cited_in"] = " ".join(sorted(urls[url]))
    print(f"{len(urls)} URLs ({len(todo)} to fetch), {len(sinac)} SINAC citations from the cache", flush=True)

    lock, done = threading.RLock(), [0]

    def flush(force=False):
        with lock:
            done[0] += 1
            if force or done[0] % 100 == 0:
                write_manifest([r for rs in rows.values() for r in rs], snaps, out)

    def stop(signum, frame):   # Ctrl-C or kill: save what is done, the next run goes on from there
        with lock:
            write_manifest([r for rs in rows.values() for r in rs], snaps, out)
        print("stopped, manifest saved", flush=True)
        os._exit(1)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    by_host = defaultdict(list)
    for url in todo:
        by_host[urlsplit(url).netloc].append(url)

    def run_host(host):
        timeouts = 0
        for url in by_host[host]:
            row = archiver.fetch(url)
            row["cited_in"] = " ".join(sorted(urls[url]))
            timeouts = timeouts + 1 if "ConnectTimeout" in row.get("note", "") else 0
            if timeouts >= GIVE_UP:   # the host stopped answering (often a block on many requests): try later
                print(f"{host}: no answer {GIVE_UP} times in a row, the rest stays pending", flush=True)
                return
            with lock:
                rows[url] = [row]
            flush()

    wayback = None if args.no_wayback else Wayback(args.wayback_max_age, args.wayback_delay)

    def run_wayback(url):
        prev = snaps.get(url, {})
        if prev.get("wayback_url") or "excluded" in prev.get("wayback_note", ""):
            return
        snap, note = wayback.snapshot(url)
        with lock:
            snaps[url] = {"wayback_url": snap, "wayback_note": note}
        flush()

    with ThreadPoolExecutor(args.workers) as pool, ThreadPoolExecutor(max(args.wayback_workers, 1)) as wb:
        jobs = [pool.submit(run_host, h) for h in sorted(by_host, key=lambda h: -len(by_host[h]))]
        if wayback:
            jobs += [wb.submit(run_wayback, u) for u in sorted(urls)]
        while not all(j.done() for j in jobs):   # sleep, not join, so that Ctrl-C and kill reach stop()
            time.sleep(2)
        for j in jobs:
            j.result()
    flush(force=True)
    readme(out)

    flat = [r for rs in rows.values() for r in rs]
    web = [rs[0] for u, rs in rows.items() if u in urls]
    print(pd.Series([r["result"] for r in web]).value_counts().to_string())
    stored = {r["file"]: int(r["size_bytes"]) for r in flat if r.get("file")}
    print(f"{len(stored)} files, {sum(stored.values()) / 1e9:.2f} GB in {out / 'files'}")
    if wayback:
        print(f"Wayback snapshots: {sum(bool(snaps.get(u, {}).get('wayback_url')) for u in urls)} of {len(urls)}")


if __name__ == "__main__":
    sys.exit(main())

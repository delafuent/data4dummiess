"""Shared helpers: polite HTTP session, robots.txt cache, paths (MX/US extension of the Swiss pipeline)."""
import time, json, re, os, urllib.robotparser, threading
from urllib.parse import urlparse, urljoin
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
OUT = ROOT / "output"
DATA = ROOT / "data"
for p in (RAW, OUT, DATA):
    p.mkdir(exist_ok=True)

# Identifiable but generic: no personal details.
USER_AGENT = "SpecialtyCoffeePriceStudy/1.0 (academic price research; polite crawler, 3s delay, honours robots.txt)"
DELAY = 3.0  # seconds between requests to the same host (never lower)

HEADERS = {"User-Agent": USER_AGENT, "Accept-Language": "es-MX,es;q=0.9,en-US;q=0.8,en;q=0.7"}
_tls = threading.local()
_last = {}          # host -> time of last request (politeness is per host)
_lock = threading.Lock()
_robots = {}
_rlock = threading.Lock()


def _sess():
    if not hasattr(_tls, "s"):
        _tls.s = requests.Session()
        _tls.s.headers.update(HEADERS)
    return _tls.s


def robots_ok(url):
    p = urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    with _rlock:
        have = base in _robots
    if not have:
        rp = urllib.robotparser.RobotFileParser()
        try:
            _wait(p.netloc)
            r = _sess().get(base + "/robots.txt", timeout=20)
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
            else:
                rp.parse([])  # no robots.txt -> allowed
        except Exception:
            rp.parse([])
        with _rlock:
            _robots[base] = rp
    return _robots[base].can_fetch(USER_AGENT, url)


def _wait(host):
    host = host.replace("www.", "")
    while True:
        with _lock:
            dt = time.time() - _last.get(host, 0)
            if dt >= DELAY:
                _last[host] = time.time()
                return
        time.sleep(DELAY - dt + 0.05)


def get(url, check_robots=True, **kw):
    """Polite GET (>= DELAY s between requests to the same host). Returns (response or None, error or None)."""
    if check_robots and not robots_ok(url):
        return None, "robots_disallow"
    _wait(urlparse(url).netloc)
    try:
        r = _sess().get(url, timeout=30, **kw)
        # redirects to another host: respect its delay next time
        if r.url and urlparse(r.url).netloc != urlparse(url).netloc:
            with _lock:
                _last[urlparse(r.url).netloc.replace("www.", "")] = time.time()
    except Exception as e:
        return None, f"exception:{type(e).__name__}"
    if r.status_code in (403, 429):
        return r, f"blocked_{r.status_code}"
    return r, None


def base_url(url):
    p = urlparse(url if "://" in url else "https://" + url)
    return f"{p.scheme}://{p.netloc}"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:80]

#!/usr/bin/env python3
"""VNotes learning warmup: many distinct-consumer journeys for Noname learning.

POST /api/seed is not called: it adds 10 duplicate demo notes on every call.

Each consumer = new account + login + normal note usage, with its own
X-Forwarded-For IP, User-Agent and Bearer token.

Usage: python3 vnotes_warmup.py --base-url http://notes.cropseyit.com --consumers 100 --threads 8
Point it ONLY at your own lab instance.
"""
import argparse
import ipaddress
import collections
import random
import string
import threading
from concurrent.futures import ThreadPoolExecutor

import requests

UAS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/124.0",
    "VNotes-Mobile/1.4.0 (Android 14; Pixel 8)",
    "VNotes-Mobile/1.4.0 (iOS 17.4; iPhone15,3)",
    "PostmanRuntime/7.37.0",
    "okhttp/4.12.0",
]
WORDS = "meeting groceries ideas project travel recipe budget reading todo backlog".split()

stats = collections.defaultdict(collections.Counter)
lock = threading.Lock()


def bump(key, val):
    with lock:
        stats[key][val] += 1


def public_ip():
    """Random globally-routable IPv4 (no private/reserved ranges), so the sensor
    treats each consumer on unauthenticated endpoints as a distinct external client."""
    while True:
        ip = ipaddress.IPv4Address(random.randint(0x01000000, 0xDFFFFFFF))
        if ip.is_global:
            return str(ip)


def rnd(k=8):
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=k))


def journey(base, tout):
    s = requests.Session()
    s.headers.update({
        "User-Agent": random.choice(UAS),
        "X-Forwarded-For": public_ip(),
    })
    user, pw = f"warm_{rnd()}", "GoodPass" + str(random.randint(1000, 9999)) + "!"
    try:
        bump("health", s.get(f"{base}/health", timeout=tout).status_code)
        bump("stats", s.get(f"{base}/api/stats", timeout=tout).status_code)
        bump("public_recent_anon", s.get(f"{base}/api/notes/public/recent", timeout=tout).status_code)
        r = s.post(f"{base}/api/auth/register", json={"username": user, "email": f"{user}@mail.com", "password": pw}, timeout=tout)
        bump("register", r.status_code)
        r = s.post(f"{base}/api/auth/login", data={"username": user, "password": pw}, timeout=tout)
        tok = r.json().get("access_token") if r.ok else None
        bump("login", "ok" if tok else f"fail {r.status_code}")
        if not tok:
            return
        s.headers["Authorization"] = f"Bearer {tok}"
        bump("me", s.get(f"{base}/api/users/me", timeout=tout).status_code)
        bump("public_recent", s.get(f"{base}/api/notes/public/recent", timeout=tout).status_code)
        ids = []
        for _ in range(random.randint(1, 2)):
            r = s.post(f"{base}/api/notes", json={"title": f"{random.choice(WORDS)} {rnd(4)}",
                                                  "content": " ".join(random.choices(WORDS, k=6))}, timeout=tout)
            bump("note_create", r.status_code)
            if r.ok:
                ids.append(r.json().get("id"))
        bump("note_list", s.get(f"{base}/api/notes", timeout=tout).status_code)
        if ids:
            bump("note_get", s.get(f"{base}/api/notes/{ids[0]}", timeout=tout).status_code)
            if random.random() < 0.4:
                bump("note_update", s.put(f"{base}/api/notes/{ids[0]}", json={"content": "updated " + rnd(5)}, timeout=tout).status_code)
            if random.random() < 0.2:
                bump("note_delete", s.delete(f"{base}/api/notes/{ids[-1]}", timeout=tout).status_code)
    except requests.RequestException as e:
        bump("error", type(e).__name__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://notes.cropseyit.com")
    ap.add_argument("--consumers", type=int, default=100)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=15)
    a = ap.parse_args()
    base = a.base_url.rstrip("/")
    with ThreadPoolExecutor(a.threads) as ex:
        for _ in range(a.consumers):
            ex.submit(journey, base, a.timeout)
    for k in sorted(stats):
        print(f"warmup.{k}: {dict(stats[k])}")


if __name__ == "__main__":
    main()

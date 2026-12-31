"""Calls every catalogued DomainTrips endpoint once and prints the verification ledger rows."""
import json
import os
import time
import urllib.error
import urllib.request

BASE = "https://api.domaintrips.com"
KEY = os.environ["DT_KEY"]

# id, path, test request, catalog price in credits (per domain for the bulk check)
ROWS = [
    ("domaintrips.domains.whois.lookup", "/v1/tools/whois-lookup", {"domain": "github.com"}, 19),
    ("domaintrips.domains.dns.records", "/v1/tools/dns-lookup", {"domain": "github.com", "types": ["A"]}, 9),
    ("domaintrips.domains.mail.security", "/v1/tools/spf-dkim-dmarc-checker", {"domain": "github.com"}, 11),
    ("domaintrips.domains.availability.check", "/v1/tools/bulk-domain-checker", {"domains": ["github.com"]}, 6),
    ("domaintrips.domains.ssl.check", "/v1/tools/ssl-checker", {"host": "github.com"}, 11),
    ("domaintrips.domains.dns.propagation", "/v1/tools/dns-propagation", {"domain": "github.com", "type": "A"}, 20),
    ("domaintrips.domains.subdomains.list", "/v1/tools/subdomain-finder", {"domain": "github.com", "depth": "fast"}, 60),
    ("domaintrips.domains.blocklist.check", "/v1/tools/blacklist-checker", {"query": "8.8.8.8"}, 90),
    ("domaintrips.domains.ip.lookup", "/v1/tools/ip-lookup", {"query": "8.8.8.8"}, 2),
    ("domaintrips.web.headers.security", "/v1/tools/security-headers", {"url": "https://github.com"}, 9),
    ("domaintrips.web.redirects.trace", "/v1/tools/redirect-checker", {"url": "http://github.com"}, 4),
    ("domaintrips.web.url.phishing", "/v1/tools/phishing-detector", {"url": "https://github.com/login"}, 28),
    ("domaintrips.web.page.audit", "/v1/tools/meta-tag-checker", {"url": "https://github.com"}, 9),
    ("domaintrips.web.screenshot", "/v1/tools/website-screenshot", {"url": "https://github.com", "viewport": "desktop", "full_page": False, "format": "jpeg"}, 65),
    ("domaintrips.companies.tech_stack", "/v1/tools/tech-stack-detector", {"url": "https://github.com"}, 18),
]
NOWHERE = "zz9qk7-dt-nonexistent-20261231.com"
MISSES = [
    ("domaintrips.domains.whois.lookup", "/v1/tools/whois-lookup", {"domain": NOWHERE}),
    ("domaintrips.domains.subdomains.list", "/v1/tools/subdomain-finder", {"domain": NOWHERE, "depth": "fast"}),
]


def call(path, body):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"X-API-Key": KEY, "Content-Type": "application/json",
                                          "User-Agent": "treg-listing-check/1.0"})
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    try:
        data = json.loads(raw)
    except ValueError:
        data = {}
    return status, data, int((time.time() - start) * 1000)


def target(body):
    return ", ".join(",".join(v) if isinstance(v, list) else str(v) for v in body.values())


print(f"date {time.strftime('%Y-%m-%d')}")
print("| endpoint | http | test target | charge observed | catalog price | matches? | meter |")
print("|---|---|---|---|---|---|---|")
for eid, path, body, price in ROWS:
    status, data, _ = call(path, body)
    charged = (data.get("credits") or {}).get("charged")
    expected = price * len(body.get("domains", [None]))
    unit = "domain" if "domains" in body else "call"
    ok = "✅" if charged == expected else "❌"
    cached = " (cached)" if data.get("cached") else ""
    print(f"| {eid} | {status} | {target(body)} | {charged} credits{cached} | {price} credits / {unit} | {ok} | `credits.charged` field |")

print()
for eid, path, body in MISSES:
    status, data, ms = call(path, body)
    d = data.get("data") or {}
    shown = {k: d[k] for k in ("registered", "count", "subdomains", "errors") if k in d} or \
        {k: data.get(k) for k in ("success", "code", "error")}
    charged = (data.get("credits") or {}).get("charged", 0)
    print(f"Miss: {eid} on {body['domain']}: {status} {json.dumps(shown)[:300]}, {ms} ms, {charged} credits")

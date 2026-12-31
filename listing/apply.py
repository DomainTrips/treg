"""Adds the DomainTrips registry entry and credit rate to a treg checkout. Run from the repo root."""
import pathlib
import sys

ENTRY = '''DOMAINTRIPS = OAuthProvider(
    service="domaintrips",
    display_name="DomainTrips",
    auth_kind="key",
    token_label="API key",
    token_placeholder="your DomainTrips API key",
    # X-API-Key, as in every DomainTrips doc example. A bogus key answers 401
    # {"code": "invalid_api_key"} and a missing one 401 {"code": "missing_api_key"} on the probe.
    token_header="X-API-Key",
    token_format="{secret}",
    setup_url="https://domaintrips.com/dashboard/api-keys",
    setup_action_label="Get your DomainTrips API key",
    setup_steps=(
        "Sign up at DomainTrips, then open Dashboard and API Keys.",
        "Create a key and copy it.",
    ),
    setup_note=(
        "Tool calls spend DomainTrips credits (1 credit = $0.0001 on the Growth plan); only a "
        "successful call is charged. Connecting checks the free webhook list."
    ),
    auth_uri="", token_uri="",
    scopes={},
    client_id_setting="", client_secret_setting="",
    category="SEO",
    summary="WHOIS, DNS, mail security, SSL grades, security headers, redirects and phishing checks for any domain or URL.",
    base_url="https://api.domaintrips.com",
    docs_url="https://domaintrips.com/docs",
    probe_path="/v1/monitor/webhooks",  # free: lists the account's webhooks, spends nothing
)

'''

FX = '  domaintrips: {usd: 0.0001, basis: "Growth $9/mo for 90,000 credits", source: "https://domaintrips.com/pricing", checked: "2026-12-31"}\n'

root = pathlib.Path.cwd()
reg = root / "src/treg/oauth_providers.py"
text = reg.read_text(encoding="utf-8")
if "DOMAINTRIPS = OAuthProvider(" not in text:
    marker = "REGISTRY: dict[str, OAuthProvider] = {"
    at = text.index(marker)
    text = text[:at] + ENTRY + text[at:]
    at = text.index(marker)
    head, tail = text[:at], text[at:]
    if "CRAWL4AI, " not in tail:
        sys.exit("CRAWL4AI not found in the REGISTRY tuple")
    tail = tail.replace("CRAWL4AI, ", "CRAWL4AI, DOMAINTRIPS, ", 1)
    reg.write_text(head + tail, encoding="utf-8")
    print("registry: added")
else:
    print("registry: already there")

fx = root / "src/treg/catalog/fx.yaml"
lines = fx.read_text(encoding="utf-8").splitlines(keepends=True)
if not any(l.startswith("  domaintrips:") for l in lines):
    start = next(i for i, l in enumerate(lines) if l.startswith("credit_rates_usd:"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i][:1] not in (" ", "#", "\n", "\r"))
    at = next(i for i in range(start + 1, end) if lines[i].startswith("  crawl4ai:")) + 1
    while at < end and lines[at].startswith("    "):
        at += 1
    lines.insert(at, FX)
    fx.write_text("".join(lines), encoding="utf-8")
    print("fx: added")
else:
    print("fx: already there")

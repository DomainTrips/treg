#!/bin/sh
# Builds the DomainTrips listing in /root/treg and runs treg's checks. Needs DT_KEY (a DomainTrips API key).
set -e
[ -n "$DT_KEY" ] || { echo "DT_KEY is not set"; exit 1; }
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh

cd /root
[ -d treg ] || git clone -q https://github.com/DomainTrips/treg.git
cd treg
git remote get-url upstream >/dev/null 2>&1 || git remote add upstream https://github.com/superdesigndev/treg.git
git fetch -q upstream
git checkout -q -B add-domaintrips upstream/main
git reset -q --hard upstream/main

rm -rf /tmp/dt-listing
git clone -q --depth 1 -b listing-tools https://github.com/DomainTrips/treg.git /tmp/dt-listing
cp /tmp/dt-listing/listing/src/treg/catalog/domaintrips.yaml src/treg/catalog/
cp /tmp/dt-listing/listing/src/treg/web/logos/domaintrips.svg src/treg/web/logos/
python3 /tmp/dt-listing/listing/apply.py
set +e

echo "== probe, valid key: HTTP $(curl -s -o /dev/null -w '%{http_code}' -H "X-API-Key: $DT_KEY" https://api.domaintrips.com/v1/monitor/webhooks)"
echo "== probe, invalid key: $(curl -s -H 'X-API-Key: sk_invalid_000' https://api.domaintrips.com/v1/monitor/webhooks)"

echo "== catalog_added";    uv run --frozen python scripts/catalog_added.py
echo "== catalog_validate"; uv run --frozen python scripts/catalog_validate.py --base upstream/main 2>&1 | grep -E 'domaintrips|^(FAIL|OK|PASS)'
echo "== opt-out test";     uv run --frozen python -m pytest -q tests/test_suppression_catalog_coverage.py
echo "== live verify";      TREG_CATALOG_CRED="$DT_KEY" uv run --frozen python scripts/catalog_verify.py domaintrips
echo "== DONE"

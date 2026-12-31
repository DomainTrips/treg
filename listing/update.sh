#!/bin/sh
# Refreshes the DomainTrips listing files in /root/treg, validates, runs the full tests and pushes one
# clean commit to branch add-domaintrips of the DomainTrips/treg fork. Needs GH_TOKEN.
[ -n "$GH_TOKEN" ] || { echo "GH_TOKEN is not set"; exit 1; }
export PATH="$HOME/.local/bin:$PATH"
cd /root/treg || exit 1
rm -rf /tmp/dt-listing
git clone -q --depth 1 -b listing-tools https://github.com/DomainTrips/treg.git /tmp/dt-listing
cp /tmp/dt-listing/listing/src/treg/catalog/domaintrips.yaml src/treg/catalog/
cp /tmp/dt-listing/listing/src/treg/web/logos/domaintrips.svg src/treg/web/logos/
python3 /tmp/dt-listing/listing/apply.py

echo "== catalog_added";    uv run --frozen python scripts/catalog_added.py
echo "== catalog_validate"; uv run --frozen python scripts/catalog_validate.py --base upstream/main 2>&1 | grep -E 'domaintrips|^(FAIL|OK|PASS)'
echo "== opt-out test";     uv run --frozen python -m pytest -q tests/test_suppression_catalog_coverage.py 2>&1 | tail -n 1

echo "== full tests (several minutes)"
uv run --frozen --with pytest-xdist pytest -n auto -q > /tmp/dt-pytest.txt 2>&1
echo "exit $?"
grep -E "domaintrips|^FAILED|^ERROR" /tmp/dt-pytest.txt | head -n 20
tail -n 1 /tmp/dt-pytest.txt

echo "== push"
git reset -q --soft upstream/main
git add src/treg/oauth_providers.py src/treg/catalog/fx.yaml src/treg/catalog/domaintrips.yaml src/treg/web/logos/domaintrips.svg
git -c user.name="DomainTrips" -c user.email="partners@domaintrips.com" commit -q -m "Add DomainTrips (domain, DNS, SSL and website checks) as a key provider"
git push -q -f "https://x-access-token:${GH_TOKEN}@github.com/DomainTrips/treg.git" add-domaintrips 2>&1 | sed "s/${GH_TOKEN}/***/g"
git log --oneline -1
git status --short | head -n 5
echo "== DONE"

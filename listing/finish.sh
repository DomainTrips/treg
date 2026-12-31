#!/bin/sh
# Price ledger, miss tests and the full test run for the DomainTrips listing, then pushes branch
# add-domaintrips to the DomainTrips/treg fork. Run after check.sh. Needs DT_KEY and GH_TOKEN.
[ -n "$DT_KEY" ] && [ -n "$GH_TOKEN" ] || { echo "DT_KEY and GH_TOKEN must be set"; exit 1; }
export PATH="$HOME/.local/bin:$PATH"
cd /root/treg || exit 1
rm -rf /tmp/dt-listing
git clone -q --depth 1 -b listing-tools https://github.com/DomainTrips/treg.git /tmp/dt-listing

echo "== ledger"
uv run --frozen python /tmp/dt-listing/listing/ledger.py

echo "== full tests"
uv run --frozen --with pytest-xdist pytest -n auto -q > /tmp/dt-pytest.txt 2>&1
echo "exit $?"
tail -n 25 /tmp/dt-pytest.txt

echo "== push"
git add src/treg/oauth_providers.py src/treg/catalog/fx.yaml src/treg/catalog/domaintrips.yaml src/treg/web/logos/domaintrips.svg
git -c user.name="DomainTrips" -c user.email="partners@domaintrips.com" commit -q -m "Add DomainTrips (domain, DNS, SSL and website checks) as a key provider"
git push -q -f "https://x-access-token:${GH_TOKEN}@github.com/DomainTrips/treg.git" add-domaintrips 2>&1 | sed "s/${GH_TOKEN}/***/g"
git log --oneline -1
echo "== DONE"

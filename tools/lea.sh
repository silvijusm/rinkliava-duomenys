#!/bin/sh
# Dienos degalų kainos iš viešo LEA Excel failo. Nuoroda gali keistis, todėl pirma ieškoma LEA puslapyje.
UA="Mozilla/5.0 (X11; Linux x86_64) keliu-rinkliava-build/3.2"
OLD='https://ltenergagen.sharepoint.com/:x:/s/intra/doc/IQBfrNG1U7XYR5LAZBxiytLDARSs2Dah4n5ehD0IaSg0dUs'
: > /tmp/links
for P in https://www.ena.lt/dk-pr-pr-duomenys/ https://www.ena.lt/degalu-kainos-degalinese/ https://degalukainos.ena.lt/; do
  curl -sSL -m 60 -A "$UA" "$P" 2>/dev/null | grep -oE 'https://ltenergagen\.sharepoint\.com/:x:/[^"<> ?&]+' >> /tmp/links
done
echo "$OLD" >> /tmp/links
ok=
for T in 1 2 3; do
  for L in $(awk '!s[$0]++' /tmp/links); do
    rm -f /tmp/j
    I=$(curl -sSL -m 180 -c /tmp/j -b /tmp/j -A "$UA" -w '%{http_code} %{content_type} %{size_download}' -o /tmp/lea.xlsx "$L?download=1" 2>&1)
    if [ "$(head -c 2 /tmp/lea.xlsx 2>/dev/null)" = PK ]; then ok=1; break 2; fi
    echo "::warning::LEA $T: $I $(head -c 3000 /tmp/lea.xlsx | tr -d '\r\n' | sed 's/<[^>]*>/ /g' | tr -s ' ' | cut -c1-200)" >&2
  done
  sleep 45
done
[ -n "$ok" ] || { echo "::error::LEA failo gauti nepavyko ($(wc -l < /tmp/links) nuorodos)" >&2; exit 1; }
set -e
pip install -q openpyxl
python3 tools/fuel.py /tmp/lea.xlsx data/degalines-osm.json data/degaliniu-vietos.json degalai.json "$@"

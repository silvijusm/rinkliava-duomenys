#!/bin/sh
# Dienos degalų kainos iš viešo LEA Excel failo (ena.lt/dk-pr-pr-duomenys)
set -e
curl -sSL -m 120 -c /tmp/j -b /tmp/j -A "keliu-rinkliava-build/3.2" -o /tmp/lea.xlsx 'https://ltenergagen.sharepoint.com/:x:/s/intra/doc/IQBfrNG1U7XYR5LAZBxiytLDARSs2Dah4n5ehD0IaSg0dUs?download=1'
pip install -q openpyxl
python3 tools/fuel.py /tmp/lea.xlsx data/degalines-osm.json data/degaliniu-vietos.json degalai.json "$@"

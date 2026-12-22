# West Michigan trail finder

Static site: serve this folder as is. `tiles/` holds street-level map data, fetched as you zoom in, so it needs a web server
(`python3 -m http.server` will do), not a double-clicked file. Browser geolocation needs HTTPS or localhost.

## Refreshing the data
From `build/`, with `pip install osmium shapely pyproj` and the Michigan extract saved as `../data/mi.osm.pbf`
(https://download.openstreetmap.fr/extracts/north-america/us-midwest/michigan-latest.osm.pbf):

    for f in 1_extract 2_base 3_ownership 4_candidates 5_finalize 6_detail 7_tiles; do python3 $f.py; done
    rm -rf ../tiles && mv trails.js basemap.js tiles ..

`5_finalize.py` holds the hand-curated parts: drops, renames, ownership overrides, published mileages, use overrides.
Update `osmDate` there and the date in the page footer.

## Data
Trail lines and base map: (c) OpenStreetMap contributors, ODbL 1.0 (keep the attribution). Ownership: USGS PAD-US 4.1, Michigan CARL 2017, Ottawa County GIS.

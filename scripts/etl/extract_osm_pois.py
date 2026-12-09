"""Extract ambx POIs from a dated regional OpenStreetMap PBF."""
import argparse
import json
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import osmium
import yaml
from shapely import from_wkb
from shapely.geometry import Point
from shapely.prepared import prep

from ambx.pois import DEFAULT_CATEGORIES
from ambx.utils import utm_crs

parser = argparse.ArgumentParser()
parser.add_argument("pbf", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("configs", nargs="+", type=Path)
args = parser.parse_args()
areas = {}
for config in args.configs:
    cfg = yaml.safe_load(config.read_text())
    boundary = ox.geocode_to_gdf(cfg["location"]).geometry.iloc[0]
    projected = gpd.GeoSeries([boundary], crs=4326).to_crs(utm_crs(boundary))
    polygon = projected.buffer(cfg["poi_buffer"]).to_crs(4326).iloc[0]
    areas[cfg["city"]] = prep(polygon)

keys = sorted({key for tags in DEFAULT_CATEGORIES.values() for key in tags})
rows = {city: {} for city in areas}
factory = osmium.geom.WKBFactory()
reader = osmium.io.Reader(str(args.pbf))
header = reader.header()
timestamp = header.get("osmosis_replication_timestamp")
reader.close()
failures = 0
processor = osmium.FileProcessor(args.pbf).with_locations("flex_mem").with_areas()
processor.with_filter(osmium.filter.KeyFilter(*keys))
print("Lendo", args.pbf, timestamp, flush=True)
for obj in processor:
    tags = obj.tags
    categories = [
        category for category, filters in DEFAULT_CATEGORIES.items()
        if any(tags.get(key) in values for key, values in filters.items())
    ]
    if not categories:
        continue
    try:
        if obj.is_node():
            kind, oid = "node", obj.id
            geometry = Point(obj.location.lon, obj.location.lat)
        elif obj.is_way():
            kind, oid = "way", obj.id
            geometry = from_wkb(factory.create_linestring(obj))
        elif obj.is_area():
            kind, oid = ("way" if obj.from_way() else "relation"), obj.orig_id()
            geometry = from_wkb(factory.create_multipolygon(obj))
        else:
            continue
    except (RuntimeError, ValueError):
        failures += 1
        continue
    for city, area in areas.items():
        if not area.intersects(geometry):
            continue
        for category in categories:
            rows[city][category, kind, oid] = {
                "category": category, "osm_type": kind, "osm_id": oid,
                "geometry": geometry if geometry.geom_type == "Point" else geometry.centroid,
                **{key: tags.get(key) for key in [*keys, "name"]},
            }

args.output.mkdir(parents=True, exist_ok=True)
for city, data in rows.items():
    pois = gpd.GeoDataFrame(list(data.values()), geometry="geometry", crs=4326)
    counts = pois.category.value_counts().to_dict()
    if set(counts) != set(DEFAULT_CATEGORIES):
        raise RuntimeError(f"{city}: incomplete POI categories: {counts}")
    pois.to_parquet(args.output / f"{city}.parquet")
    print(city, counts, flush=True)
(args.output / "source.json").write_text(json.dumps({
    "pbf": args.pbf.name, "osm_timestamp": timestamp,
    "filters": DEFAULT_CATEGORIES,
    "geometry_failures_in_regional_extract": failures,
}, indent=2) + "\n")

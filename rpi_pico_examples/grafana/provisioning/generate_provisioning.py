#!/usr/bin/env python3
"""
Generates Grafana provisioning files (datasources + dashboards) for every CSV
found in data/in/. Run once at container startup via the entrypoint.
"""

import json
import os
import hashlib
import glob

CSV_DIR = "/data/in"
DS_OUT = "/etc/grafana/provisioning/datasources"
DB_CFG_OUT = "/etc/grafana/provisioning/dashboards"
DB_JSON_OUT = "/var/lib/grafana/dashboards"
CSV_SERVER_BASE = "http://csv-server:8080/in"

os.makedirs(DS_OUT, exist_ok=True)
os.makedirs(DB_CFG_OUT, exist_ok=True)
os.makedirs(DB_JSON_OUT, exist_ok=True)

# ── stable UID from name (8 chars, alphanumeric) ─────────────────────────────
def make_uid(name: str) -> str:
    return hashlib.md5(name.encode()).hexdigest()[:10]

# ── dashboard template (your original, panels kept intact) ───────────────────
PANEL_TEMPLATE = [
    {
        "title": "Battery Voltage",
        "type": "timeseries",
        "id": 2,
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
        "fieldConfig": {
            "defaults": {
                "color": {"fixedColor": "blue", "mode": "fixed"},
                "custom": {
                    "drawStyle": "line", "lineInterpolation": "smooth",
                    "lineWidth": 4, "pointSize": 5, "showPoints": "auto",
                    "spanNulls": False, "fillOpacity": 0,
                    "gradientMode": "none", "insertNulls": False,
                    "axisBorderShow": False, "axisCenteredZero": False,
                    "axisColorMode": "text", "axisLabel": "",
                    "axisPlacement": "auto", "barAlignment": 0,
                    "barWidthFactor": 0.6, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                    "lineStyle": {"fill": "solid"},
                    "scaleDistribution": {"type": "linear"},
                    "stacking": {"group": "A", "mode": "none"},
                    "thresholdsStyle": {"mode": "off"}
                },
                "mappings": [],
                "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": 80}]}
            },
            "overrides": []
        },
        "options": {"legend": {"calcs": [], "displayMode": "list", "placement": "bottom", "showLegend": True}, "tooltip": {"mode": "single", "sort": "none"}},
        "selector": "V", "col_text": "Battery Voltage"
    },
    {
        "title": "Battery Current",
        "type": "timeseries",
        "id": 3,
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0},
        "fieldConfig": {
            "defaults": {
                "color": {"fixedColor": "green", "mode": "fixed"},
                "custom": {
                    "drawStyle": "line", "lineInterpolation": "smooth",
                    "lineWidth": 4, "pointSize": 8, "showPoints": "auto",
                    "spanNulls": False, "fillOpacity": 0,
                    "gradientMode": "opacity", "insertNulls": False,
                    "axisBorderShow": False, "axisCenteredZero": False,
                    "axisColorMode": "text", "axisLabel": "",
                    "axisPlacement": "auto", "barAlignment": 0,
                    "barWidthFactor": 0.6, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                    "lineStyle": {"fill": "solid"},
                    "scaleDistribution": {"type": "linear"},
                    "stacking": {"group": "A", "mode": "none"},
                    "thresholdsStyle": {"mode": "off"}
                },
                "mappings": [],
                "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": 80}]}
            },
            "overrides": []
        },
        "options": {"legend": {"calcs": [], "displayMode": "list", "placement": "bottom", "showLegend": True}, "tooltip": {"mode": "single", "sort": "none"}},
        "selector": "I", "col_text": "Battery Current"
    },
    {
        "title": "Battery Voltage",
        "type": "gauge",
        "id": 7,
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8},
        "fieldConfig": {
            "defaults": {
                "mappings": [],
                "thresholds": {"mode": "percentage", "steps": [{"color": "green", "value": None}, {"color": "orange", "value": 70}, {"color": "red", "value": 85}]}
            },
            "overrides": []
        },
        "options": {"minVizHeight": 75, "minVizWidth": 75, "orientation": "auto", "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False}, "showThresholdLabels": False, "showThresholdMarkers": True, "sizing": "auto"},
        "selector": "V", "col_text": "Battery Voltage"
    },
    {
        "title": "Battery Current",
        "type": "gauge",
        "id": 6,
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8},
        "fieldConfig": {
            "defaults": {
                "mappings": [],
                "thresholds": {"mode": "percentage", "steps": [{"color": "green", "value": None}, {"color": "orange", "value": 70}, {"color": "red", "value": 85}]}
            },
            "overrides": []
        },
        "options": {"minVizHeight": 75, "minVizWidth": 75, "orientation": "auto", "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False}, "showThresholdLabels": False, "showThresholdMarkers": False, "sizing": "auto"},
        "selector": "I", "col_text": "Battery Current"
    },
    {
        "title": "Charging State",
        "type": "timeseries",
        "id": 5,
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16},
        "fieldConfig": {
            "defaults": {
                "color": {"fixedColor": "orange", "mode": "fixed"},
                "custom": {
                    "drawStyle": "line", "lineInterpolation": "linear",
                    "lineWidth": 3, "pointSize": 5, "showPoints": "auto",
                    "spanNulls": False, "fillOpacity": 0,
                    "gradientMode": "none", "insertNulls": False,
                    "axisBorderShow": False, "axisCenteredZero": False,
                    "axisColorMode": "text", "axisLabel": "",
                    "axisPlacement": "auto", "barAlignment": 0,
                    "barWidthFactor": 0.6, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                    "lineStyle": {"fill": "solid"},
                    "scaleDistribution": {"type": "linear"},
                    "stacking": {"group": "A", "mode": "none"},
                    "thresholdsStyle": {"mode": "off"}
                },
                "mappings": [],
                "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": 80}]}
            },
            "overrides": []
        },
        "options": {"legend": {"calcs": [], "displayMode": "list", "placement": "bottom", "showLegend": True}, "tooltip": {"mode": "single", "sort": "none"}},
        "selector": "CS", "col_text": "Charging State"
    },
    {
        "title": "Solar Power (W)",
        "type": "timeseries",
        "id": 4,
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16},
        "fieldConfig": {
            "defaults": {
                "color": {"fixedColor": "dark-purple", "mode": "fixed"},
                "custom": {
                    "drawStyle": "line", "lineInterpolation": "linear",
                    "lineWidth": 5, "pointSize": 5, "showPoints": "auto",
                    "spanNulls": False, "fillOpacity": 0,
                    "gradientMode": "none", "insertNulls": False,
                    "axisBorderShow": False, "axisCenteredZero": False,
                    "axisColorMode": "text", "axisLabel": "",
                    "axisPlacement": "auto", "barAlignment": 0,
                    "barWidthFactor": 0.6, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                    "lineStyle": {"fill": "solid"},
                    "scaleDistribution": {"type": "linear"},
                    "stacking": {"group": "A", "mode": "none"},
                    "thresholdsStyle": {"mode": "off"}
                },
                "mappings": [],
                "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": 80}]}
            },
            "overrides": []
        },
        "options": {"legend": {"calcs": [], "displayMode": "list", "placement": "bottom", "showLegend": True}, "tooltip": {"mode": "single", "sort": "none"}},
        "selector": "PPV", "col_text": "Solar Power (W)"
    },
    {
        "title": "Raw Data",
        "type": "table",
        "id": 1,
        "gridPos": {"h": 8, "w": 24, "x": 0, "y": 24},
        "fieldConfig": {
            "defaults": {
                "custom": {"align": "auto", "cellOptions": {"type": "auto"}, "inspect": False},
                "mappings": [],
                "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": 80}]}
            },
            "overrides": []
        },
        "options": {"cellHeight": "sm", "footer": {"countRows": False, "fields": "", "reducer": ["sum"], "show": False}, "showHeader": True},
        "selector": None, "col_text": None  # table gets all columns
    },
]


def make_target(ds_uid: str, csv_url: str, selector: str, col_text: str):
    columns = []
    if selector is not None:
        columns = [
            {"selector": "time", "text": "Time", "timestampFormat": "", "type": "timestamp"},
            {"selector": selector, "text": col_text, "type": "number"},
        ]
    return {
        "columns": columns,
        "datasource": {"type": "yesoreyeram-infinity-datasource", "uid": ds_uid},
        "filters": [],
        "format": "table",
        "global_query_id": "",
        "parser": "backend",
        "refId": "A",
        "root_selector": "",
        "source": "url",
        "type": "csv",
        "url": csv_url,
        "url_options": {"data": "", "method": "GET"},
        "pluginVersion": "11.2.2+security-01",
    }


def make_dashboard(csv_filename: str, ds_uid: str) -> dict:
    base = os.path.splitext(csv_filename)[0]
    csv_url = f"{CSV_SERVER_BASE}/{csv_filename}"
    db_uid = make_uid(f"db_{base}")

    panels = []
    for tpl in PANEL_TEMPLATE:
        panel = {k: v for k, v in tpl.items() if k not in ("selector", "col_text")}
        panel["datasource"] = {"default": True, "type": "yesoreyeram-infinity-datasource", "uid": ds_uid}
        panel["targets"] = [make_target(ds_uid, csv_url, tpl["selector"], tpl["col_text"])]
        panels.append(panel)

    return {
        "annotations": {"list": [{"builtIn": 1, "datasource": {"type": "grafana", "uid": "-- Grafana --"}, "enable": True, "hide": True, "iconColor": "rgba(0, 211, 255, 1)", "name": "Annotations & Alerts", "type": "dashboard"}]},
        "editable": True,
        "fiscalYearStartMonth": 0,
        "graphTooltip": 0,
        "id": None,
        "links": [],
        "panels": panels,
        "refresh": "5s",
        "schemaVersion": 39,
        "tags": ["auto-provisioned"],
        "templating": {"list": []},
        "time": {"from": "now-1h", "to": "now"},
        "timepicker": {},
        "timezone": "browser",
        "title": f"CORRIDA – {base}",
        "uid": db_uid,
        "version": 1,
        "weekStart": "",
    }


# ── discover CSVs ─────────────────────────────────────────────────────────────
csv_files = sorted(
    os.path.basename(f) for f in glob.glob(os.path.join(CSV_DIR, "*.csv"))
)

if not csv_files:
    print("No CSV files found in", CSV_DIR)
    exit(0)

print(f"Found {len(csv_files)} CSV(s): {csv_files}")

# ── write one datasource YAML per CSV ────────────────────────────────────────
ds_entries = []
for csv_file in csv_files:
    base = os.path.splitext(csv_file)[0]
    ds_uid = make_uid(f"ds_{base}")
    ds_entries.append(
        f"  - name: Infinity-{base}\n"
        f"    type: yesoreyeram-infinity-datasource\n"
        f"    uid: {ds_uid}\n"
        f"    access: proxy\n"
        f"    isDefault: false\n"
        f"    version: 1\n"
        f"    editable: false\n"
    )

ds_yaml = "apiVersion: 1\ndatasources:\n" + "".join(ds_entries)
ds_path = os.path.join(DS_OUT, "auto_infinity.yaml")
with open(ds_path, "w") as f:
    f.write(ds_yaml)
print(f"Wrote datasources → {ds_path}")

# ── write dashboard provider config (once) ───────────────────────────────────
provider_yaml = f"""apiVersion: 1
providers:
  - name: auto-csv-dashboards
    orgId: 1
    folder: CSV Dashboards
    type: file
    disableDeletion: false
    updateIntervalSeconds: 30
    allowUiUpdates: false
    options:
      path: {DB_JSON_OUT}
"""
provider_path = os.path.join(DB_CFG_OUT, "auto_provider.yaml")
with open(provider_path, "w") as f:
    f.write(provider_yaml)
print(f"Wrote dashboard provider → {provider_path}")

# ── write one dashboard JSON per CSV ─────────────────────────────────────────
for csv_file in csv_files:
    base = os.path.splitext(csv_file)[0]
    ds_uid = make_uid(f"ds_{base}")
    db = make_dashboard(csv_file, ds_uid)
    out_path = os.path.join(DB_JSON_OUT, f"dashboard_{base}.json")
    with open(out_path, "w") as f:
        json.dump(db, f, indent=2)
    print(f"Wrote dashboard → {out_path}  (uid={db['uid']})")

print("Done.")

#!/bin/sh
set -e

echo "==> Generating Grafana provisioning from CSVs in /data/in/ ..."
python /provisioning/generate_provisioning.py

echo "==> Starting Grafana ..."
exec /run.sh

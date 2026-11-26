#!/usr/bin/env bash
DIR="$(cd "$(dirname "$0")" && pwd)"
KEYS="${1:-thermal_pressure,smc.cpu_die}"
INTERVAL="${2:-5}"

[ "$EUID" -ne 0 ] && exec sudo "$0" "$KEYS" "$INTERVAL"

trap 'pkill -INT -P $$; exit 0' SIGINT SIGTERM

while true; do
    python3 "$DIR/log_metrics.py" "$KEYS" "$INTERVAL"
    echo "Polling exited. Restarting in 2seconds"
    sleep 2
done

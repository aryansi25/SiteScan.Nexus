#!/usr/bin/env python3
import json
import os
import sys

def fetch_alert_data():
    # Resolve the data directory relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    alert_path = os.path.join(workspace_dir, "data", "active_alert.json")
    
    if not os.path.exists(alert_path):
        raise FileNotFoundError(f"active_alert.json not found at {alert_path}")
        
    with open(alert_path, "r") as f:
        return json.load(f)

def main():
    try:
        alert_data = fetch_alert_data()
        print(json.dumps(alert_data, indent=2))
    except Exception as e:
        print(f"Error reading alert file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

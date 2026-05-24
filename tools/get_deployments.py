#!/usr/bin/env python3
import argparse
import json
import os
import sys

def get_deployments_data():
    # Resolve the data directory relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    deployments_path = os.path.join(workspace_dir, "data", "deployments.json")
    
    if not os.path.exists(deployments_path):
        raise FileNotFoundError(f"deployments.json not found at {deployments_path}")
        
    with open(deployments_path, "r") as f:
        return json.load(f)

def parse_args():
    parser = argparse.ArgumentParser(description="Get git commit history and deployment logs.")
    parser.add_argument("--json", action="store_true", help="Output raw JSON data")
    return parser.parse_args()

def main():
    args = parse_args()
    try:
        deployments = get_deployments_data()
            
        if args.json:
            print(json.dumps(deployments, indent=2))
        else:
            print("=== DEPLOYMENT AND GIT HISTORY ===")
            print(f"{'Commit':<10} | {'Service':<18} | {'Deploy Date':<24} | {'Author':<12} | {'Message'}")
            print("-" * 100)
            for d in deployments:
                print(f"{d['commit_hash']:<10} | {d['service']:<18} | {d['timestamp']:<24} | {d['author']:<12} | {d['message']}")
    except Exception as e:
        print(f"Error reading deployments file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import os
import sys
from datetime import datetime

def normalize_service_name(service):
    service = service.lower().replace("-", "_")
    if not service.endswith("_service") and service in ["checkout", "auth", "payment"]:
        service = f"{service}_service"
    return service

def parse_log_timestamp(line):
    # Log line format: 2026-05-23T10:30:15.120Z [INFO] ...
    try:
        parts = line.split(" ", 1)
        if len(parts) > 0:
            ts_str = parts[0].replace("Z", "")
            return datetime.fromisoformat(ts_str)
    except Exception:
        pass
    return None

def query_logs_data(service, window_str=None):
    # Sanitize and validate service name to prevent path traversal
    if not service:
        raise ValueError("Service name must be provided.")
        
    # Check for path traversal characters
    if ".." in service or "/" in service or "\\" in service:
        raise ValueError("Invalid service name: Path traversal detected.")
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    
    service_normalized = normalize_service_name(service)
    log_filename = f"{service_normalized}.log"
    log_path = os.path.join(workspace_dir, "data", log_filename)
    
    if not os.path.exists(log_path):
        raise FileNotFoundError(f"Log file not found for service '{service}' at {log_path}")
        
    window_dt = None
    if window_str:
        try:
            window_cleaned = window_str.replace("Z", "")
            window_dt = datetime.fromisoformat(window_cleaned)
        except ValueError:
            # Invalid format, window_dt remains None
            pass
            
    output_lines = []
    # If no window is specified, we print everything.
    # Otherwise, we wait until we see a timestamp within the window.
    print_current = True if not window_dt else False
    
    with open(log_path, "r") as f:
        for line in f:
            line_dt = parse_log_timestamp(line)
            if line_dt:
                if not window_dt or line_dt >= window_dt:
                    print_current = True
                else:
                    print_current = False
            
            if print_current:
                output_lines.append(line)
                
    return "".join(output_lines)

def parse_args():
    parser = argparse.ArgumentParser(description="Query service logs from the data store.")
    parser.add_argument("--service", required=True, help="Name of the service (e.g., checkout-service, auth-service, payment-service)")
    parser.add_argument("--window", help="Filter logs after this ISO-8601 timestamp (e.g., 2026-05-23T10:20:00.000Z)")
    return parser.parse_args()

def main():
    args = parse_args()
    try:
        logs = query_logs_data(args.service, args.window)
        print(f"=== Querying logs for service: {args.service} ===")
        if args.window:
            print(f"=== Filter window: >= {args.window} ===")
        print(logs, end="")
    except ValueError as e:
        print(f"Security/Validation Error: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"Error reading logs: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

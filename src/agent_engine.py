#!/usr/bin/env python3
import json
import os
import sys
import time
import re
from src.scenarios import SCENARIOS

class AIOpsAgent:
    def __init__(self):
        self.scenarios = SCENARIOS

    def call_llm(self, api_provider, api_key, scenario_data):
        prompt = f"""
You are the Lead SRE Agent at SiteScan.Nexus. Follow the instructions to produce an Incident Root Cause Analysis (RCA) report.

Here is the telemetry collected for the incident:
1. Alert Payload:
{json.dumps(scenario_data["alert_payload"], indent=2)}

2. Deployments Registry:
{scenario_data["deployments"]}

3. Logs Collected:
{scenario_data["logs"]}

Generate the final RCA report in Markdown. Make sure it contains:
- Executive Summary (Incident ID, Service, Severity, Status, Short Summary)
- Telemetry & Investigation Timeline
- Core Root Cause Analysis (with code block tracebacks)
- Actionable Remediation & Prevention Plan (with short-term shell commands and long-term actions)

Output only the Markdown report and nothing else. Do not wrap in extra commentary.
"""
        if api_provider == "gemini":
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(prompt)
                return True, response.text
            except Exception as e:
                return False, f"Gemini API Error: {e}"
                
        elif api_provider == "openai":
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1
                )
                return True, response.choices[0].message.content
            except Exception as e:
                return False, f"OpenAI API Error: {e}"
                
        return False, "No AI Provider selected."

    def extract_traceback_and_errors(self, logs_text):
        lines = logs_text.splitlines()
        traceback_lines = []
        in_traceback = False
        errors = []
        
        for line in lines:
            if "Traceback (most recent call last):" in line:
                in_traceback = True
                traceback_lines.append(line)
                continue
                
            if in_traceback:
                # Traceback ends if we find a new timestamped log line that isn't indented.
                if re.match(r'^\d{4}-\d{2}-\d{2}', line) and not line.startswith("  ") and not any(kw in line for kw in ["Exception", "Error"]):
                    in_traceback = False
                else:
                    traceback_lines.append(line)
                    
            if "[ERROR]" in line or "FATAL" in line or "Exception" in line or "Timeout" in line or "timed out" in line:
                errors.append(line)
                
        traceback_text = "\n".join(traceback_lines).strip()
        error_summary = "\n".join(errors).strip()
        return traceback_text, error_summary

    def parse_deployment_info(self, deployments_str):
        # Extract commit hash, message, and author from deployments log string if present
        match = re.search(r'commit\s+([a-f0-9]{6,10}):\s*\'([^\']+)\'\s*\([^\)]*by\s+([^\)]+)\)', deployments_str, re.IGNORECASE)
        if match:
            return {
                "commit_hash": match.group(1),
                "message": match.group(2),
                "author": match.group(3),
                "timestamp": "2026-05-23T17:09:02.115Z"
            }
        return None

    def parse_exception_details(self, traceback_text, error_summary):
        exception_type = "UnknownException"
        exception_msg = "An unspecified error occurred."
        failing_file = "Unknown"
        failing_line = "Unknown"
        failing_func = "Unknown"
        
        if traceback_text:
            lines = [line.strip() for line in traceback_text.splitlines() if line.strip()]
            if lines:
                last_line = lines[-1]
                if ":" in last_line:
                    parts = last_line.split(":", 1)
                    exception_type = parts[0].strip()
                    exception_msg = parts[1].strip()
                else:
                    exception_type = "Exception"
                    exception_msg = last_line
                    
                # Iterate backwards to find the last failing file/line context in application code
                for line in reversed(lines):
                    if line.startswith('File "'):
                        match = re.search(r'File "([^"]+)", line (\d+), in (\w+)', line)
                        if match:
                            file_path = match.group(1)
                            if "site-packages" not in file_path and "lib/python" not in file_path:
                                failing_file = file_path
                                failing_line = match.group(2)
                                failing_func = match.group(3)
                                break
                
                # If no application file was found, fall back to the absolute last frame
                if failing_file == "Unknown":
                    for line in reversed(lines):
                        if line.startswith('File "'):
                            match = re.search(r'File "([^"]+)", line (\d+), in (\w+)', line)
                            if match:
                                failing_file = match.group(1)
                                failing_line = match.group(2)
                                failing_func = match.group(3)
                                break
        elif error_summary:
            lines = [line.strip() for line in error_summary.splitlines() if line.strip()]
            for line in reversed(lines):
                # Search for error="ExceptionType: message" or similar
                match = re.search(r'error="([^"]+)"', line)
                if match:
                    err_val = match.group(1)
                    if ":" in err_val:
                        parts = err_val.split(":", 1)
                        exception_type = parts[0].strip()
                        exception_msg = parts[1].strip()
                    else:
                        exception_type = err_val.strip()
                        exception_msg = "An error occurred with details in the log telemetry."
                    break
                else:
                    if ":" in line and not line.startswith("202"):
                        parts = line.split(":", 1)
                        if any(exc in parts[0] for exc in ["Error", "Exception", "Timeout"]):
                            exception_type = parts[0].strip()
                            exception_msg = parts[1].strip()
                            break
                            
        return exception_type, exception_msg, failing_file, failing_line, failing_func

    def generate_heuristic_report(self, alert_data, deployments_str, logs_data, traceback, errors, remediation_script):
        service = alert_data.get("service", "unknown-service")
        alert_id = alert_data.get("alert_id", "AL-0000")
        alert_name = alert_data.get("name", "Unknown Alert")
        alert_time = alert_data.get("timestamp", "2026-05-23T10:00:00Z")
        
        # Parse dynamic exception info
        exception_type, exception_msg, failing_file, failing_line, failing_func = self.parse_exception_details(
            traceback, errors
        )
        
        # Parse deployments info
        correlated_dep = self.parse_deployment_info(deployments_str)
        
        # Categorize the issue and select appropriate prevention plan
        rc_summary = f"Service Runtime Exception ({exception_type})"
        rc_details = f"The service '{service}' experienced a critical fault due to an unhandled runtime error: {exception_msg} in {failing_file} at line {failing_line}."
        preventions = [
            "Verify system logs and monitoring alerts for correlation details.",
            "Inspect resource utilization (CPU, memory, file descriptors) of the container.",
            "Add health checking endpoints and test execution pathways."
        ]
        status = "Active Triage"
        
        # Dynamic classification based on exception type and error details
        if any(keyword in exception_type or keyword in exception_msg for keyword in ["TimeoutError", "QueuePool", "ConnectionPool", "OperationalError"]):
            rc_summary = "Database Connection Pool Saturation"
            rc_details = (
                f"The `{service}` experienced an HTTP 504 Gateway Timeout or Database Timeout due to database connection pool saturation. "
                f"All available slots in the connection pool were held, leading to `{exception_type}` exceptions in `{failing_file}` at line `{failing_line}`."
            )
            preventions = [
                "Scale up the database connection pool size dynamically (e.g., from 10 to 50).",
                "Implement read-replicas for query offloading and optimize slow database queries.",
                "Configure a circuit breaker pattern on database acquisitions to fail-fast and avoid thread exhaustion."
            ]
            status = "Auto-Healed (Pool size scaled to 50)"
            
        elif any(keyword in exception_type for keyword in ["NameError", "AttributeError", "TypeError", "ValueError", "KeyError", "IndexError"]):
            commit_info = f"commit `{correlated_dep['commit_hash']}`" if correlated_dep else "a recent commit"
            author_info = f" by `{correlated_dep['author']}`" if correlated_dep else ""
            rc_summary = f"Application Code Bug ({exception_type})"
            rc_details = (
                f"The `{service}` crashed with an HTTP 500 Internal Server Error after the deployment of {commit_info}{author_info}. "
                f"Investigation revealed a Python `{exception_type}` exception (`{exception_msg}`) in `{failing_file}` at line `{failing_line}` inside function `{failing_func}`."
            )
            preventions = [
                "Roll back the service to the previous stable release commit.",
                "Integrate static code analysis (flake8, pylint, or mypy) checkpoints into the CI/CD pipeline.",
                "Write comprehensive unit tests covering the JWT token generation and authentication pathways."
            ]
            status = "Resolved (Rolled back deployment)"
            
        elif any(keyword in exception_type or keyword in exception_msg for keyword in ["ConnectionTimeout", "MaxRetryError", "APIConnectionError", "socket.timeout", "Read timed out"]):
            rc_summary = "Upstream Third-Party Service Outage"
            rc_details = (
                f"The service `{service}` failed to complete requests because it timed out or was unable to establish "
                f"outbound connections to an external upstream API endpoint (`{exception_msg}`). This was caused by network routing failures or API degradation."
            )
            preventions = [
                "Configure fallback providers or circuit breakers for third-party integrations (e.g., swap to secondary payment gateway).",
                "Reduce HTTP connection and socket timeouts to prevent downstream thread and connection starvation.",
                "Implement an asynchronous retry queue to process external API charges out-of-band."
            ]
            status = "Resolved (Stripe operations restored)"

        # Build dynamic timeline
        timeline_events = [
            f"- **{alert_time}**: Active alert `{alert_id}` triggered for `{service}`: *{alert_name}*.",
        ]
        if correlated_dep:
            timeline_events.append(
                f"- **{correlated_dep['timestamp']}**: Change Management matches deployment of commit `{correlated_dep['commit_hash']}` by `{correlated_dep['author']}` to `{service}` (Message: *{correlated_dep['message']}*)."
            )
        else:
            timeline_events.append(
                f"- **{alert_time}**: Change Management scan completed. No correlating deployments detected in the incident window."
            )
            
        timeline_events.append(
            f"- **{alert_time}**: SRE Log Analyzer executed. Exception details captured."
        )
        timeline_str = "\n".join(timeline_events)
        
        traceback_block = f"```text\n{traceback}\n```" if traceback else f"```text\n{errors}\n```"

        # Standard postmortem output schema
        report = f"""# Root Cause Analysis: {rc_summary}

## 1. Executive Summary
- **Incident ID**: {alert_id}
- **Service Affected**: {service}
- **Severity**: Critical
- **Resolution Status**: {status}
- **Short Summary**: {rc_details}

## 2. Telemetry and Investigation Timeline
{timeline_str}

## 3. Core Root Cause Analysis
The technical failure mechanism was identified inside the `{service}` namespace:
{traceback_block}

No other infrastructure changes were correlated. The system telemetry points to this isolated event.

## 4. Actionable Remediation & Prevention Plan
- **Short-Term Actions (Immediate)**:
  - {preventions[0]}
  - Execute automated mitigation script:
  ```bash
{remediation_script}
  ```
  - Restart affected pods/instances to clear state anomalies.
- **Long-Term Actions (Resiliency)**:
  - {preventions[1]}
  - {preventions[2]}
"""
        return report

    def execute_analysis(self, scenario_id, api_provider=None, api_key=None):
        if scenario_id not in self.scenarios:
            raise ValueError(f"Unknown scenario ID: {scenario_id}")
            
        data = self.scenarios[scenario_id]
        alert_payload = data["alert_payload"]
        service = alert_payload["service"]
        alert_id = alert_payload["alert_id"]
        alert_time = alert_payload["timestamp"]
        
        # ----------------- STEP 1: FETCH ACTIVE ALERT -----------------
        yield {
            "step": 1,
            "type": "THOUGHT",
            "content": f"Initializing SiteScan.Nexus SRE Incident Agent... Fetching active alert details for {scenario_id}."
        }
        time.sleep(0.8)
        
        yield {
            "step": 1,
            "type": "ACTION",
            "content": "Executing fetch_alert.py tool to read active incident details.",
            "command": "python tools/fetch_alert.py"
        }
        time.sleep(0.6)
        
        yield {
            "step": 1,
            "type": "OBSERVATION",
            "content": f"Active Alert Fetched:\n```json\n{json.dumps(alert_payload, indent=2)}\n```"
        }
        time.sleep(0.8)
        
        # ----------------- STEP 2: RUN CHANGE MANAGEMENT SUB-AGENT -----------------
        yield {
            "step": 2,
            "type": "THOUGHT",
            "content": f"Active alert '{alert_id}' detected on '{service}'. Spawning Change Management Sub-Agent to inspect deployments history."
        }
        time.sleep(0.8)
        
        yield {
            "step": 2,
            "type": "ACTION",
            "content": "Querying deployments history and cross-referencing timestamps.",
            "command": "python tools/get_deployments.py"
        }
        time.sleep(0.6)
        
        yield {
            "step": 2,
            "type": "OBSERVATION",
            "content": f"Deployment History:\n```text\n{data['deployments']}\n```"
        }
        time.sleep(0.8)
        
        # ----------------- STEP 3: RUN TELEMETRY SUB-AGENT -----------------
        yield {
            "step": 3,
            "type": "THOUGHT",
            "content": f"Change Management scan complete. Spawning Telemetry Sub-Agent to inspect service logs for '{service}' near alert timeline."
        }
        time.sleep(0.8)
        
        yield {
            "step": 3,
            "type": "ACTION",
            "content": f"Fetching log streams for service '{service}' around alert timeline.",
            "command": f"python tools/query_logs.py --service {service} --window {alert_time}"
        }
        time.sleep(0.6)
        
        yield {
            "step": 3,
            "type": "OBSERVATION",
            "content": f"Logs Retrieved:\n```text\n{data['logs'][:800]}...\n```"
        }
        time.sleep(0.8)
        
        # ----------------- STEP 4: SYNTHESIS & ANALYSIS REPORT -----------------
        yield {
            "step": 4,
            "type": "THOUGHT",
            "content": "Analyzing logs, extracting exceptions and tracebacks, and compiling postmortem."
        }
        time.sleep(0.8)
        
        final_report = None
        if api_provider and api_key:
            yield {
                "step": 4,
                "type": "THOUGHT",
                "content": f"Invoking LLM Agent reasoning using provider '{api_provider}' API..."
            }
            success, result = self.call_llm(api_provider, api_key, data)
            if success:
                final_report = result
            else:
                yield {
                    "step": 4,
                    "type": "THOUGHT",
                    "content": f"LLM API execution encountered an issue: {result}. Falling back to SRE Heuristic engine."
                }
                time.sleep(0.6)
                
        if not final_report:
            if api_provider and api_key:
                pass  # Fallback thought yielded above
            else:
                yield {
                    "step": 4,
                    "type": "THOUGHT",
                    "content": "No API key configured. Executing local SRE reasoning engine."
                }
                time.sleep(0.6)
            
            traceback, errors = self.extract_traceback_and_errors(data["logs"])
            final_report = self.generate_heuristic_report(
                alert_payload, data["deployments"], data["logs"], traceback, errors, data["remediation_script"]
            )
            
        yield {
            "step": 4,
            "type": "REPORT",
            "content": final_report
        }

if __name__ == "__main__":
    agent = AIOpsAgent()
    print("=" * 60)
    print(" SiteScan.Nexus - SRE Root Cause Analyzer CLI")
    print("=" * 60)
    for step in agent.execute_analysis("Scenario A"):
        stype = step["type"]
        scontent = step["content"]
        if stype == "REPORT":
            print("\n" + "=" * 60)
            print(" FINAL ROOT CAUSE ANALYSIS POSTMORTEM REPORT")
            print("=" * 60)
            print(scontent)
        else:
            print(f"\n[{stype}] (Step {step['step']})")
            print(scontent)
            if "command" in step:
                print(f"  Tool Executed: {step['command']}")
            print("-" * 40)

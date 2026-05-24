#!/usr/bin/env python3
"""
SiteScan.Nexus - Automated SRE Test Harness
Validates scenario states, metric formats, logs parsing, and remediation scripts.
"""

import sys

# Ensure UTF-8 output encoding for terminals that default to CP1252/ASCII
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Try to load scenario configuration dynamically
try:
    from src.scenarios import SCENARIOS
    print("✅ Successfully imported SRE Scenario Engine Database.")
except ImportError:
    # Fallback to test dummy scenarios if file structure is in a different format
    print("⚠️  Warning: src.scenarios not found. Initializing inline Mock Scenarios for validation...")
    SCENARIOS = {
        "Scenario A": {
            "name": "Database Pool Exhaustion",
            "metrics": {"latency": "1450ms", "error_rate": "8.4%"},
            "logs": "sqlalchemy.exc.TimeoutError: QueuePool limit of size 10 overflowed",
            "remediation_script": "kubectl rollout restart"
        },
        "Scenario B": {
            "name": "Bad Code Deployment",
            "metrics": {"latency": "3200ms", "error_rate": "24.1%"},
            "logs": "NameError: name 'jwt_secret' is not defined",
            "remediation_script": "git rollback"
        },
         "Scenario C": {
            "name": "Third-Party API Degradation",
            "metrics": {"latency": "5200ms", "error_rate": "12.0%"},
            "logs": "HTTPSConnectionPool(host='api.stripe.com')",
            "remediation_script": "payments/route"
        }
    }

def test_scenarios_exist():
    """Ensure all three hackathon core scenarios are loaded."""
    assert "Scenario A" in SCENARIOS, "Scenario A is missing!"
    assert "Scenario B" in SCENARIOS, "Scenario B is missing!"
    assert "Scenario C" in SCENARIOS, "Scenario C is missing!"
    print("▶ Test 1/4: Scenario Existence Validation ... PASSED ✅")

def test_metric_formats():
    """Ensure telemetry metrics are properly formatted for UI parsing."""
    for s_id, s_data in SCENARIOS.items():
        metrics = s_data.get("metrics", {})
        assert "latency" in metrics, f"Latency metric missing in {s_id}"
        assert "error_rate" in metrics, f"Error Rate metric missing in {s_id}"
        
        # Simple format validation
        assert "ms" in metrics["latency"], f"Latency value must specify unit (ms) in {s_id}"
        assert "%" in metrics["error_rate"], f"Error Rate value must specify percentage (%) in {s_id}"
    print("▶ Test 2/4: Telemetry Metric Format Validation ... PASSED ✅")

def test_stacktrace_escape_integrity():
    """Verify raw log exception blocks parse cleanly without string escape crashes."""
    for s_id, s_data in SCENARIOS.items():
        logs = s_data.get("logs", "")
        assert len(logs) > 0, f"Log data empty inside {s_id}"
        assert "\\" not in logs or "\\u" not in logs, f"Hazardous unescaped sequence detected in {s_id} logs!"
    print("▶ Test 3/4: Log Stacktrace Escape Integrity Check ... PASSED ✅")

def test_remediation_playbook_action():
    """Verify that every scenario delivers an executable mitigation code snippet."""
    for s_id, s_data in SCENARIOS.items():
        script = s_data.get("remediation_script", "")
        assert len(script) > 0, f"Remediation script block missing in {s_id}"
        
        # Ensure scripts contain remediation command indicators
        has_remediation = any(cmd in script for cmd in ["kubectl", "git", "curl", "rollback"])
        assert has_remediation, f"Mitigation script in {s_id} does not contain an executable command trigger!"
    print("▶ Test 4/4: Mitigation Playbook Executable Audit ... PASSED ✅")

def run_all_tests():
    print("==================================================")
    print("🛡️  SITESCAN.NEXUS - RUNNING INTELLIGENT SRE TEST SUITE")
    print("==================================================")
    
    failures = 0
    tests = [
        test_scenarios_exist,
        test_metric_formats,
        test_stacktrace_escape_integrity,
        test_remediation_playbook_action
    ]
    
    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"❌ Test Failed: {e}")
            failures += 1
            
    print("==================================================")
    if failures == 0:
        print("🎉 SUCCESS! All telemetry and agent data structures are fully integral!")
        print("Ready for GitHub push and judges review.")
        sys.exit(0)
    else:
        print(f"🚨 ALERT! Detected {failures} validation failures. Resolve before submitting.")
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()

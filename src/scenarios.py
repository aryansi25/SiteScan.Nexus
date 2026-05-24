# src/scenarios.py

SCENARIOS = {
    "Scenario A": {
        "title": "Database Pool Exhaustion",
        "service": "checkout-service",
        "name": "Database Pool Exhaustion",
        "metrics": {
            "latency": "1450ms",
            "traffic": "1.48k req/s",
            "error_rate": "8.4%",
            "cpu": "78.2%"
        },
        "alert_payload": {
            "alert_id": "AL-9482",
            "service": "checkout-service",
            "endpoint": "/checkout",
            "timestamp": "2026-05-23T10:31:16.448Z",
            "description": "HTTP 504 gateway timeout rates exceeded 5% on checkout-service endpoints."
        },
        "logs": """2026-05-23T10:31:12.784Z [WARNING] DB connection acquisition taking longer than expected (>200ms)
2026-05-23T10:31:15.002Z [ERROR] Exception on /checkout [GET]
Traceback (most recent call last):
  File "/usr/local/lib/python3.11/site-packages/flask/app.py", line 2525, in wsgi_app
    response = self.full_dispatch_request()
  File "/usr/local/lib/python3.11/site-packages/sqlalchemy/pool/impl.py", line 150, in _do_get
    raise sqlalchemy.exc.TimeoutError()
sqlalchemy.exc.TimeoutError: QueuePool limit of size 10 overflowed, connection_limit 10 reached.""",
        "deployments": "No recent deployments detected in the last 24 hours. Infrastructure state: Static.",
        "remediation_script": """# Automated Mitigation Script
export DATABASE_POOL_SIZE=50
export DATABASE_MAX_OVERFLOW=20
kubectl rollout restart deployment/checkout-service"""
    },
    "Scenario B": {
        "title": "Bad Code Deployment",
        "service": "auth-service",
        "name": "Bad Code Deployment",
        "metrics": {
            "latency": "3200ms",
            "traffic": "1.10k req/s",
            "error_rate": "24.1%",
            "cpu": "15.4%"
        },
        "alert_payload": {
            "alert_id": "AL-1042",
            "service": "auth-service",
            "endpoint": "/login",
            "timestamp": "2026-05-23T17:12:02.115Z",
            "description": "HTTP 500 Internal Server Error spikes detected on user authentication routes."
        },
        "logs": """2026-05-23T17:08:45.102Z [INFO] New deployment detected: active hash a7f3b2
2026-05-23T17:09:12.441Z [ERROR] JWT Initialization Failed
Traceback (most recent call last):
  File "/app/auth.py", line 14, in secret_loader
    raise NameError("name 'jwt_secret' is not defined")
NameError: name 'jwt_secret' is not defined. Failed to sign token.""",
        "deployments": """Latest Commits:
- commit a7f3b2: 'feat: optimize token expiration logic' (Deployed 5m ago by Dev-User) [ACTIVE]
- commit c4e11a: 'fix: update landing page copy' (Deployed 2h ago)""",
        "remediation_script": """# Automated Mitigation Script
git rollback --commit c4e11a
kubectl rollout undo deployment/auth-service"""
    },
    "Scenario C": {
        "title": "Third-Party API Degradation",
        "service": "payment-service",
        "name": "Third-Party API Degradation",
        "metrics": {
            "latency": "5200ms",
            "traffic": "920 req/s",
            "error_rate": "12.0%",
            "cpu": "32.1%"
        },
        "alert_payload": {
            "alert_id": "AL-5521",
            "service": "payment-service",
            "endpoint": "/charge",
            "timestamp": "2026-05-23T17:25:30.000Z",
            "description": "HTTP 408 Request Timeout SLA breaches occurring on third-party payment integrations."
        },
        "logs": """2026-05-23T17:24:15.882Z [WARNING] Outbound request to api.stripe.com hanging...
2026-05-23T17:24:45.900Z [ERROR] HTTPSConnectionPool(host='api.stripe.com', port=443): Read timed out.
2026-05-23T17:25:01.112Z [ERROR] Failed to process transaction for user_id=9921. Gateway unresponsive.""",
        "deployments": "No recent deployments. Network configuration unchanged.",
        "remediation_script": """# Automated Mitigation Script
# Dynamic circuit breaker tripped. Routing traffic to secondary payment provider.
curl -X POST https://api.internal.switch/v1/payments/route -d '{"provider": "paypal"}'"""
    }
}

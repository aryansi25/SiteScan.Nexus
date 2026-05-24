import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
from src.agent_engine import AIOpsAgent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="SiteScan.Nexus | AIOps Backend")

class TriggerRequest(BaseModel):
    scenario_id: str
    api_provider: Optional[str] = None
    api_key: Optional[str] = None

# Telemetry metrics and chart enrichment mapping
ENRICHED_METADATA = {
    "Scenario A": {
        "metrics_extra": {
            "latencyTrend": "↑ Out of Bounds",
            "latencyStatus": "critical",
            "trafficTrend": "• Nominal Load",
            "trafficStatus": "nominal",
            "errorTrend": "↑ Trigger Breached",
            "errorStatus": "critical",
            "cpuTrend": "↑ High Load",
            "cpuStatus": "warning"
        },
        "chart_data": {
            "latency": [200, 210, 195, 220, 310, 850, 1450],
            "traffic": [1400, 1420, 1390, 1440, 1470, 1460, 1480],
            "error_rate": [0.01, 0.02, 0.01, 0.05, 1.2, 4.3, 8.4],
            "cpu": [45, 52, 49, 55, 62, 70, 78.2]
        }
    },
    "Scenario B": {
        "metrics_extra": {
            "latencyTrend": "↑ Out of Bounds",
            "latencyStatus": "critical",
            "trafficTrend": "• Nominal Load",
            "trafficStatus": "nominal",
            "errorTrend": "↑ Trigger Breached",
            "errorStatus": "critical",
            "cpuTrend": "• Nominal Load",
            "cpuStatus": "nominal"
        },
        "chart_data": {
            "latency": [45, 48, 50, 47, 1200, 2400, 3200],
            "traffic": [1080, 1090, 1110, 1050, 1120, 1090, 1100],
            "error_rate": [0.0, 0.0, 0.0, 0.0, 8.5, 17.1, 24.1],
            "cpu": [12, 14, 15, 13, 16, 15, 15.4]
        }
    },
    "Scenario C": {
        "metrics_extra": {
            "latencyTrend": "↑ Out of Bounds",
            "latencyStatus": "critical",
            "trafficTrend": "• Nominal Load",
            "trafficStatus": "nominal",
            "errorTrend": "↑ Trigger Breached",
            "errorStatus": "critical",
            "cpuTrend": "• Nominal Load",
            "cpuStatus": "nominal"
        },
        "chart_data": {
            "latency": [120, 130, 125, 140, 2200, 4100, 5200],
            "traffic": [900, 910, 920, 890, 930, 910, 920],
            "error_rate": [0.0, 0.1, 0.0, 0.2, 4.1, 9.8, 12.0],
            "cpu": [28, 30, 31, 29, 33, 31, 32.1]
        }
    }
}

@app.get("/", response_class=HTMLResponse)
def read_index():
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="index.html not found")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/scenarios")
def get_scenarios():
    agent = AIOpsAgent()
    raw_scenarios = agent.scenarios
    
    enriched = {}
    for scenario_id, sc in raw_scenarios.items():
        extra = ENRICHED_METADATA.get(scenario_id, {})
        metrics_extra = extra.get("metrics_extra", {})
        chart_data = extra.get("chart_data", {})
        
        # Merge metrics and add trends/statuses
        metrics = {
            "latency": sc["metrics"]["latency"],
            "latencyTrend": metrics_extra.get("latencyTrend", ""),
            "latencyStatus": metrics_extra.get("latencyStatus", "nominal"),
            
            "traffic": sc["metrics"]["traffic"],
            "trafficTrend": metrics_extra.get("trafficTrend", ""),
            "trafficStatus": metrics_extra.get("trafficStatus", "nominal"),
            
            "error_rate": sc["metrics"]["error_rate"],
            "errorTrend": metrics_extra.get("errorTrend", ""),
            "errorStatus": metrics_extra.get("errorStatus", "nominal"),
            
            "cpu": sc["metrics"]["cpu"],
            "cpuTrend": metrics_extra.get("cpuTrend", ""),
            "cpuStatus": metrics_extra.get("cpuStatus", "nominal")
        }
        
        enriched[scenario_id] = {
            "title": sc["title"],
            "service": sc["service"],
            "alert_payload": sc["alert_payload"],
            "metrics": metrics,
            "chart_data": chart_data,
            "logs": sc["logs"],
            "deployments": sc["deployments"]
        }
        
    return enriched

@app.get("/api/deployments")
def get_deployments():
    deployments_path = os.path.join(os.path.dirname(__file__), "data", "deployments.json")
    if not os.path.exists(deployments_path):
        return []
    with open(deployments_path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/logs")
def get_logs(service: str, query: Optional[str] = None):
    # Sanitize service name
    service = service.lower().replace("-", "_")
    if not service.endswith("_service") and service in ["checkout", "auth", "payment"]:
        service = f"{service}_service"
    
    log_filename = f"{service}.log"
    log_path = os.path.join(os.path.dirname(__file__), "data", log_filename)
    
    if not os.path.exists(log_path):
        raise HTTPException(status_code=404, detail=f"Log file not found for service '{service}'")
        
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        if query:
            query_lower = query.lower()
            lines = [line for line in lines if query_lower in line.lower()]
            
        return "".join(lines)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def step_stream_generator(scenario_id: str, api_provider: Optional[str], api_key: Optional[str]):
    agent = AIOpsAgent()
    try:
        for step in agent.execute_analysis(scenario_id, api_provider=api_provider, api_key=api_key):
            yield json.dumps(step) + "\n"
    except Exception as e:
        yield json.dumps({
            "step": 4,
            "type": "REPORT",
            "content": f"### Execution Error\nAn unexpected error occurred during execution: {str(e)}"
        }) + "\n"

@app.post("/api/trigger")
def trigger_analysis(req: TriggerRequest):
    agent = AIOpsAgent()
    if req.scenario_id not in agent.scenarios:
        raise HTTPException(status_code=400, detail=f"Unknown scenario ID: {req.scenario_id}")
    
    return StreamingResponse(
        step_stream_generator(req.scenario_id, req.api_provider, req.api_key),
        media_type="text/plain"
    )

if __name__ == "__main__":
    import uvicorn
    # Streamlit runs on 8501 by default, let's run FastAPI on 8501 as well so the user gets the same port!
    uvicorn.run("app:app", host="127.0.0.1", port=8501, reload=True)

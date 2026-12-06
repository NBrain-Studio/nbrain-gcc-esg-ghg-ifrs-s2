"""JSON-RPC 2.0 stdio MCP server for nbrain-gcc-esg-ghg-ifrs-s2."""
from __future__ import annotations

import json
import sys
from .core import compute_ifrs_s2_inventory

TOOLS = [
    {
        "name": "calculate_mena_ifrs_s2_ghg",
        "description": "Compute exact Decimal GHG Scope 1/2/3 tCO2e and IFRS S2 carbon intensity across 8 MENA national grids",
        "inputSchema": {
            "type": "object",
            "properties": {
                "country_code": {"type": "string"},
                "electricity_kwh": {"type": "string"},
                "renewable_irec_kwh": {"type": "string", "default": "0"},
                "fuels": {"type": "object"},
                "scope3_tco2e": {"type": "string", "default": "0"},
                "revenue_millions": {"type": "string"},
            },
            "required": ["country_code", "electricity_kwh"],
        },
    }
]


def handle_request(req: dict) -> dict | None:
    method = req.get("method")
    req_id = req.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "nbrain-gcc-esg-ghg-ifrs-s2", "version": "1.0.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        args = req.get("params", {}).get("arguments", {})
        out = compute_ifrs_s2_inventory(
            country_code=args["country_code"],
            electricity_kwh=args["electricity_kwh"],
            renewable_irec_kwh=args.get("renewable_irec_kwh", "0"),
            fuels=args.get("fuels"),
            scope3_tco2e=args.get("scope3_tco2e", "0"),
            revenue_millions=args.get("revenue_millions"),
        )
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(out)}]}}
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unsupported {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_request(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()

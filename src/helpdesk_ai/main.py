from __future__ import annotations
import json
from helpdesk_ai.graph.build_graph import build_graph

def main():
    app = build_graph()
    state = {
        "RawDescription": "VPN down since this morning; timeout errors; impacts trading access.",
        # "TicketId": "T-2025-12-26-0001",  # uncomment to also write testmetrics.db rows
        "audit": [],
        "errors": [],
    }
    out = app.invoke(state)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()

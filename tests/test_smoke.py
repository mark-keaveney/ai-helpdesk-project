from helpdesk_ai.graph.build_graph import build_graph

def test_graph_smoke():
    app = build_graph()
    out = app.invoke({"RawDescription": "Password reset + MFA issue", "audit": [], "errors": []})
    assert "IssueId" in out
    assert "Triage" in out

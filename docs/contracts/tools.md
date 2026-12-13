# Agent tools (v0.1)

| Tool | Input | Output |
|---|---|---|
| vector_search | query: str, k: int | list of {chunk, doc_id, page, score} |
| graph_query | cypher: str | list of rows |
| get_sensor_window | machine_id, minutes | list of readings |
| get_recent_alerts | machine_id, days | list of alerts |
| fetch_document | doc_id | full text |

Rule: ALL STRUCTURED TOOLS RETURN JSON ,NOT FREE TEXT
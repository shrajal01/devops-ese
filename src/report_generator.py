import html
import json
from datetime import datetime, timezone
from pathlib import Path


def generate_reports(before, after, actions):
    project_root = Path(__file__).resolve().parents[1]
    reports_dir = project_root / "reports"
    reports_dir.mkdir(exist_ok=True)

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "before_remediation": before,
        "remediation_actions": actions,
        "after_remediation": after,
        "summary": {
            "before_pass": sum(x["status"] == "PASS" for x in before),
            "before_fail": sum(x["status"] == "FAIL" for x in before),
            "after_pass": sum(x["status"] == "PASS" for x in after),
            "after_fail": sum(x["status"] == "FAIL" for x in after),
        },
    }

    json_path = reports_dir / "compliance-report.json"
    html_path = reports_dir / "compliance-report.html"
    json_path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

    def table_rows(items):
        rows = []
        for item in items:
            rows.append(
                "<tr>"
                f"<td>{html.escape(str(item.get('check', '')))}</td>"
                f"<td>{html.escape(str(item.get('resource', '')))}</td>"
                f"<td>{html.escape(str(item.get('expected', '')))}</td>"
                f"<td>{html.escape(str(item.get('actual', '')))}</td>"
                f"<td class='{html.escape(item.get('status', ''))}'>{html.escape(item.get('status', ''))}</td>"
                "</tr>"
            )
        return "\n".join(rows)

    action_rows = "\n".join(
        "<tr>"
        f"<td>{html.escape(a.get('check', ''))}</td>"
        f"<td>{html.escape(a.get('action', ''))}</td>"
        f"<td>{html.escape(a.get('status', ''))}</td>"
        f"<td>{html.escape(a.get('error', ''))}</td>"
        "</tr>"
        for a in actions
    )

    html_doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AWS Drift & Compliance Report</title>
<style>
body{{font:15px Arial,sans-serif;max-width:1100px;margin:40px auto;padding:0 18px;color:#202733}}
h1,h2{{color:#172b4d}} table{{border-collapse:collapse;width:100%;margin:16px 0 30px}}
th,td{{border:1px solid #d9e0e8;padding:10px;text-align:left;overflow-wrap:anywhere}}
th{{background:#eef2f7}} .PASS{{color:#087443;font-weight:bold}} .FAIL{{color:#b42318;font-weight:bold}}
</style></head><body>
<h1>AWS Drift Detection & Compliance Report</h1>
<p>Generated: {html.escape(report['generated_at_utc'])}</p>
<h2>Summary</h2>
<ul>
<li>Before: {report['summary']['before_pass']} PASS / {report['summary']['before_fail']} FAIL</li>
<li>After: {report['summary']['after_pass']} PASS / {report['summary']['after_fail']} FAIL</li>
</ul>
<h2>Before remediation</h2>
<table><tr><th>Check</th><th>Resource</th><th>Expected</th><th>Actual</th><th>Status</th></tr>
{table_rows(before)}</table>
<h2>Remediation actions</h2>
<table><tr><th>Check</th><th>Action</th><th>Status</th><th>Error</th></tr>
{action_rows}</table>
<h2>After remediation</h2>
<table><tr><th>Check</th><th>Resource</th><th>Expected</th><th>Actual</th><th>Status</th></tr>
{table_rows(after)}</table>
</body></html>"""
    html_path.write_text(html_doc, encoding="utf-8")
    return json_path, html_path

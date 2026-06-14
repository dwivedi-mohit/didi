from datetime import datetime
from pathlib import Path
from typing import Dict, List

from loguru import logger

from src.quality.checks import QualityResult


class QualityReporter:
    def __init__(self, output_dir: str = "data/warehouse/reports") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_html(self, results: Dict[str, QualityResult]) -> str:
        total = len(results)
        passed = sum(1 for r in results.values() if r.passed)
        failed = total - passed

        rows_html = ""
        for name, result in results.items():
            status = "PASS" if result.passed else "FAIL"
            color = "green" if result.passed else "red"
            errors = "<br>".join(result.errors) if result.errors else "None"
            rows_html += f"""
            <tr>
                <td>{name}</td>
                <td>{result.row_count}</td>
                <td style="color:{color};font-weight:bold">{status}</td>
                <td>{errors}</td>
            </tr>"""

        html = f"""
        <!DOCTYPE html>
        <html>
        <head><title>Data Quality Report</title>
        <style>
            body {{ font-family: Arial; margin: 20px; }}
            h1 {{ color: #333; }}
            .summary {{ margin: 10px 0; padding: 10px; background: #f5f5f5; border-radius: 5px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
            .pass {{ color: green; }}
            .fail {{ color: red; }}
        </style></head>
        <body>
            <h1>Data Quality Report</h1>
            <div class="summary">
                <strong>Run:</strong> {datetime.now().isoformat()}<br>
                <strong>Tables:</strong> {total} | <span class="pass">Passed: {passed}</span> | <span class="fail">Failed: {failed}</span>
            </div>
            <table>
                <tr><th>Table</th><th>Rows</th><th>Status</th><th>Issues</th></tr>
                {rows_html}
            </table>
        </body></html>"""

        file_path = self.output_dir / f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        file_path.write_text(html)
        logger.info(f"Quality report generated: {file_path}")
        return str(file_path)

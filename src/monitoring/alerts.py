import json
import os
from typing import Optional

from loguru import logger


class AlertManager:
    def __init__(self, slack_webhook: Optional[str] = None) -> None:
        self.slack_webhook = slack_webhook or os.getenv("SLACK_WEBHOOK")

    def send_slack(self, message: str, level: str = "info") -> bool:
        if not self.slack_webhook:
            logger.warning("No Slack webhook configured")
            return False

        try:
            import urllib.request

            color = {"info": "#36a64f", "warning": "#ffcc00", "error": "#ff0000"}.get(level, "#36a64f")
            payload = {
                "attachments": [
                    {
                        "color": color,
                        "title": f"Pipeline {level.upper()}",
                        "text": message,
                        "footer": "SIOP Pipeline",
                    }
                ]
            }
            data = json.dumps(payload).encode()
            req = urllib.request.Request(
                self.slack_webhook, data=data,
                headers={"Content-Type": "application/json"}
            )
            urllib.request.urlopen(req, timeout=5)
            logger.info(f"Slack alert sent ({level})")
            return True
        except Exception as e:
            logger.warning(f"Failed to send Slack alert: {e}")
            return False

    def notify_pipeline_complete(self, success: bool, duration: float, row_count: int) -> None:
        if success:
            self.send_slack(
                f"Pipeline completed successfully in {duration:.1f}s. {row_count:,} rows processed.",
                level="info",
            )
        else:
            self.send_slack(
                f"Pipeline FAILED after {duration:.1f}s. Check logs for details.",
                level="error",
            )

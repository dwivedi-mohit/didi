# Daily ETL at 06:00 UTC
# Add to crontab: crontab -e

0 6 * * 1-5 cd /app && python -m pipeline.run --all --env prod >> /app/logs/scheduled_run.log 2>&1

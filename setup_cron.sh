#!/bin/bash
# Daily OTC Markets Scraper - Cron Setup Script

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PYTHON_PATH=$(which python3)
CRON_TIME="0 18 * * *"  # 6 PM daily - adjust as needed

echo "OTC Markets Scraper - Cron Job Setup"
echo "====================================="
echo ""
echo "Script directory: $SCRIPT_DIR"
echo "Python path: $PYTHON_PATH"
echo "Schedule: Daily at 6 PM (18:00)"
echo ""

# Create log directory
mkdir -p "$SCRIPT_DIR/logs"

# Cron job command
CRON_CMD="$CRON_TIME cd $SCRIPT_DIR && $PYTHON_PATH $SCRIPT_DIR/otc_advanced_scraper.py >> $SCRIPT_DIR/logs/scraper_\$(date +\%Y\%m\%d).log 2>&1"

echo "Proposed cron job:"
echo "$CRON_CMD"
echo ""

read -p "Do you want to add this cron job? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]
then
    # Add to crontab
    (crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -
    echo "✓ Cron job added successfully!"
    echo ""
    echo "To view your cron jobs: crontab -l"
    echo "To edit your cron jobs: crontab -e"
    echo "To remove this job: crontab -e (then delete the line)"
    echo ""
    echo "Logs will be saved to: $SCRIPT_DIR/logs/"
else
    echo "Cron job not added."
    echo ""
    echo "To add manually, run: crontab -e"
    echo "Then add this line:"
    echo "$CRON_CMD"
fi

echo ""
echo "Note: The scraper is ready to use!"
echo "Test it first: python3 otc_advanced_scraper.py"

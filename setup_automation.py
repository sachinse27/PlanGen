#!/usr/bin/env python3
"""
Set up automation for continuous project monitoring
"""

import os

def create_github_action():
    """Create GitHub Action for automated progress tracking"""

    action_yaml = """name: Project Progress Tracker

on:
  issues:
    types: [opened, closed, reopened, assigned]
  pull_request:
    types: [opened, closed, merged]
  schedule:
    # Run daily at 9 AM UTC
    - cron: '0 9 * * *'

jobs:
  track-progress:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install PyGithub

      - name: Generate Progress Report
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          python project_tracker.py

      - name: Update Project Board
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          # Add logic to update GitHub Projects board
          echo "Progress tracking completed"
"""

    # Create .github/workflows directory
    os.makedirs('.github/workflows', exist_ok=True)

    with open('.github/workflows/project-tracker.yml', 'w') as f:
        f.write(action_yaml)

    print("✅ Created GitHub Action for automated tracking")

def create_weekly_report_script():
    """Create script for weekly status reports"""

    script = """#!/usr/bin/env python3
'''
Weekly project report generator
Run this every Friday to get comprehensive project status
'''

from project_tracker import ProjectTracker
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_weekly_report():
    tracker = ProjectTracker()
    report = tracker.generate_status_report()

    # Add weekly insights
    sprint_status = tracker.get_sprint_status()
    current_sprint = sprint_status[0] if sprint_status else None

    if current_sprint:
        if current_sprint['progress_percentage'] < 50:
            report += "\\n## ⚠️ Sprint Risk Alert\\n"
            report += f"Current sprint is {current_sprint['progress_percentage']}% complete with {current_sprint['days_remaining']} days remaining.\\n"
            report += "Consider: scope reduction, resource reallocation, or deadline adjustment.\\n"

        if current_sprint['progress_percentage'] > 90:
            report += "\\n## 🎉 Sprint Success\\n"
            report += "Current sprint is ahead of schedule! Consider pulling in next sprint items.\\n"

    # Save to file
    filename = f"weekly_report_{datetime.now().strftime('%Y_%m_%d')}.md"
    with open(filename, 'w') as f:
        f.write(report)

    print(f"📧 Weekly report saved: {filename}")
    return report

if __name__ == "__main__":
    send_weekly_report()
"""

    with open('weekly_report.py', 'w') as f:
        f.write(script)

    print("✅ Created weekly report automation")

def main():
    print("🔧 Setting up project automation...")

    create_github_action()
    create_weekly_report_script()

    print("""
🎉 Automation setup complete!

📋 What's been created:
1. GitHub Action for daily progress tracking
2. Weekly report generator
3. Automated issue status monitoring

🚀 Next steps:
1. Commit these files to your repository
2. GitHub Actions will automatically start tracking
3. Run weekly_report.py every Friday for status updates
4. Use project_tracker.py anytime for current status

💬 For live updates, just ask me:
"Claude, what's our current sprint status?"
"Claude, John completed issue #5, what's next?"
"Claude, generate this week's progress report"
""")

if __name__ == "__main__":
    main()
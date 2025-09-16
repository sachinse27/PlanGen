#!/usr/bin/env python3
"""
Project Progress Tracker - Monitor and update project status
"""

from github import Github
import os
from datetime import datetime, timedelta
import json

REPO_OWNER = "sachinse27"
REPO_NAME = "PlanGen"

class ProjectTracker:
    def __init__(self):
        token = os.environ.get('GITHUB_TOKEN')
        try:
            from github import Auth
            auth = Auth.Token(token)
            self.g = Github(auth=auth)
        except ImportError:
            self.g = Github(token)

        self.repo = self.g.get_repo(f"{REPO_OWNER}/{REPO_NAME}")

    def get_sprint_status(self):
        """Get current sprint progress and status"""
        milestones = list(self.repo.get_milestones(state="open"))

        sprint_data = []
        for milestone in milestones:
            issues = list(self.repo.get_issues(milestone=milestone, state="all"))

            total_issues = len(issues)
            closed_issues = len([i for i in issues if i.state == "closed"])
            open_issues = total_issues - closed_issues

            # Calculate story points if available
            story_points_total = 0
            story_points_done = 0

            for issue in issues:
                # Extract story points from issue body
                points = self._extract_story_points(issue.body)
                story_points_total += points
                if issue.state == "closed":
                    story_points_done += points

            progress_percentage = (closed_issues / total_issues * 100) if total_issues > 0 else 0

            sprint_data.append({
                'milestone': milestone.title,
                'due_date': milestone.due_on,
                'total_issues': total_issues,
                'completed_issues': closed_issues,
                'open_issues': open_issues,
                'progress_percentage': round(progress_percentage, 1),
                'story_points_total': story_points_total,
                'story_points_done': story_points_done,
                'days_remaining': (milestone.due_on - datetime.now()).days if milestone.due_on else None
            })

        return sprint_data

    def _extract_story_points(self, body):
        """Extract story points from issue body"""
        if not body:
            return 0

        # Look for "Story Points: X" pattern
        import re
        match = re.search(r'Story Points:\*\*\s*(\d+)', body)
        return int(match.group(1)) if match else 0

    def get_team_workload(self):
        """Get current workload by team member"""
        issues = list(self.repo.get_issues(state="open"))

        team_workload = {}
        unassigned = []

        for issue in issues:
            if issue.assignees:
                for assignee in issue.assignees:
                    if assignee.login not in team_workload:
                        team_workload[assignee.login] = []
                    team_workload[assignee.login].append({
                        'number': issue.number,
                        'title': issue.title,
                        'labels': [l.name for l in issue.labels],
                        'story_points': self._extract_story_points(issue.body)
                    })
            else:
                unassigned.append({
                    'number': issue.number,
                    'title': issue.title,
                    'labels': [l.name for l in issue.labels],
                    'story_points': self._extract_story_points(issue.body)
                })

        return team_workload, unassigned

    def get_velocity_data(self):
        """Calculate team velocity over time"""
        # Get closed issues from last 4 weeks
        four_weeks_ago = datetime.now() - timedelta(weeks=4)
        closed_issues = list(self.repo.get_issues(state="closed", since=four_weeks_ago))

        # Group by week
        weekly_velocity = {}
        for issue in closed_issues:
            week = issue.closed_at.strftime("%Y-W%U")
            if week not in weekly_velocity:
                weekly_velocity[week] = {'issues': 0, 'story_points': 0}

            weekly_velocity[week]['issues'] += 1
            weekly_velocity[week]['story_points'] += self._extract_story_points(issue.body)

        return weekly_velocity

    def generate_status_report(self):
        """Generate comprehensive status report"""
        sprint_status = self.get_sprint_status()
        team_workload, unassigned = self.get_team_workload()
        velocity = self.get_velocity_data()

        report = f"""# 🚀 PlanGen Project Status Report
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

## 📊 Sprint Progress

"""

        for sprint in sprint_status:
            status_emoji = "🟢" if sprint['progress_percentage'] > 75 else "🟡" if sprint['progress_percentage'] > 50 else "🔴"

            report += f"""### {sprint['milestone']} {status_emoji}
- **Progress:** {sprint['progress_percentage']}% ({sprint['completed_issues']}/{sprint['total_issues']} issues)
- **Story Points:** {sprint['story_points_done']}/{sprint['story_points_total']}
- **Days Remaining:** {sprint['days_remaining']} days
- **Status:** {'On Track' if sprint['progress_percentage'] > 80 else 'Needs Attention' if sprint['progress_percentage'] < 50 else 'Progressing'}

"""

        report += f"""## 👥 Team Workload

"""

        for member, issues in team_workload.items():
            total_points = sum(issue['story_points'] for issue in issues)
            report += f"""### {member}
- **Active Issues:** {len(issues)}
- **Story Points:** {total_points}
- **Current Work:** {', '.join([f"#{i['number']}" for i in issues[:3]])}{"..." if len(issues) > 3 else ""}

"""

        if unassigned:
            report += f"""### 🚨 Unassigned Issues ({len(unassigned)})
{chr(10).join([f"- #{issue['number']}: {issue['title'][:50]}..." for issue in unassigned[:5]])}

"""

        report += f"""## 📈 Velocity Metrics

"""
        for week, data in sorted(velocity.items()):
            report += f"- **{week}:** {data['issues']} issues, {data['story_points']} story points\n"

        return report

def main():
    tracker = ProjectTracker()

    print("📊 Generating project status report...")
    report = tracker.generate_status_report()

    # Save report
    with open('project_status_report.md', 'w') as f:
        f.write(report)

    print("✅ Report saved to project_status_report.md")
    print("\n" + report)

if __name__ == "__main__":
    main()
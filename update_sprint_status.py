#!/usr/bin/env python3
"""
Update Sprint 1 issues to In Progress status
"""

from github import Github
import os

REPO_OWNER = "sachinse27"
REPO_NAME = "PlanGen"

def update_sprint_status():
    # Initialize GitHub client
    token = os.environ.get('GITHUB_TOKEN')
    try:
        from github import Auth
        auth = Auth.Token(token)
        g = Github(auth=auth)
    except ImportError:
        g = Github(token)

    repo = g.get_repo(f"{REPO_OWNER}/{REPO_NAME}")
    print(f"📂 Updating issues in: {repo.html_url}")

    # Get Sprint 1-2 milestone
    milestones = list(repo.get_milestones(state="open"))
    sprint_1_2 = None
    for m in milestones:
        if "Sprint 1-2" in m.title:
            sprint_1_2 = m
            break

    if not sprint_1_2:
        print("❌ Sprint 1-2 milestone not found")
        return

    # Get issues in Sprint 1-2
    issues = list(repo.get_issues(milestone=sprint_1_2, state="open"))

    print(f"\n🚀 Starting Sprint 1-2: Architecture Foundation")
    print(f"📋 Found {len(issues)} issues to work on\n")

    # Update first issue to In Progress (we'll start with async LLM)
    for issue in issues:
        if "async/await for LLM" in issue.title:
            # Add in-progress label
            issue.add_to_labels("in-progress")

            # Add comment about starting work
            issue.create_comment("""🚀 **Starting implementation of async/await for LLM calls**

**Current Status:** In Progress
**Assigned:** Development team via Claude
**Target Completion:** 3-4 days

**Plan:**
1. Architecture review of current implementation
2. Design async/await patterns
3. Implement changes in llm_service.py
4. Update dependent services
5. Test and benchmark performance

Will provide regular updates on progress.""")

            print(f"✅ Updated Issue #{issue.number}: {issue.title}")
            print(f"   Status: In Progress")
            print(f"   URL: {issue.html_url}")
            break

    print("\n📊 Sprint 1-2 Status:")
    for issue in issues[:5]:  # Show first 5 issues
        status = "🔄 In Progress" if "async/await for LLM" in issue.title else "⏳ Ready"
        print(f"   {status} - #{issue.number}: {issue.title[:60]}...")

if __name__ == "__main__":
    update_sprint_status()
#!/usr/bin/env python3
"""
Add project management structure to existing PlanGen repository
Creates all issues, labels, milestones for Phase 1 development
"""

from github import Github
import os
from datetime import datetime, timedelta

# Configuration for existing repository
REPO_OWNER = "sachinse27"
REPO_NAME = "PlanGen"

def setup_existing_repository():
    # Initialize GitHub client
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        print("❌ Please set GITHUB_TOKEN environment variable")
        return

    # Use newer authentication method
    try:
        from github import Auth
        auth = Auth.Token(token)
        g = Github(auth=auth)
    except ImportError:
        # Fallback for older versions
        g = Github(token)

    user = g.get_user()
    print(f"🔑 Authenticated as: {user.login}")

    # Get existing repository
    try:
        repo = g.get_repo(f"{REPO_OWNER}/{REPO_NAME}")
        print(f"📂 Connected to repository: {repo.html_url}")
        print(f"📊 Current stats: {repo.open_issues_count} issues, {repo.stargazers_count} stars")
    except Exception as e:
        print(f"❌ Could not access repository {REPO_OWNER}/{REPO_NAME}: {e}")
        return

    # Setup all components
    print("\n🚀 Setting up Phase 1 project management...")
    milestones = setup_milestones(repo)
    setup_labels(repo)
    setup_issues(repo, milestones)

    print(f"\n🎉 Project management setup complete!")
    print(f"🔗 Repository: {repo.html_url}")
    print(f"📋 Issues: {repo.html_url}/issues")
    print(f"📅 Milestones: {repo.html_url}/milestones")
    print(f"🏷️ Labels: {repo.html_url}/labels")

def setup_labels(repo):
    """Create all project labels"""
    labels = [
        # Epic labels
        {"name": "epic:performance", "color": "1f77b4", "description": "Speed and reliability improvements"},
        {"name": "epic:intelligence", "color": "ff7f0e", "description": "AI/ML enhancements"},
        {"name": "epic:mcat-specific", "color": "2ca02c", "description": "MCAT-focused features"},
        {"name": "epic:ux", "color": "d62728", "description": "User experience improvements"},
        {"name": "epic:mobile", "color": "9467bd", "description": "Mobile optimization"},
        {"name": "epic:integrations", "color": "8c564b", "description": "Third-party integrations"},
        {"name": "epic:content-quality", "color": "e377c2", "description": "Content verification and quality"},
        {"name": "epic:infrastructure", "color": "7f7f7f", "description": "Infrastructure and DevOps"},

        # Priority labels
        {"name": "priority:critical", "color": "b91c1c", "description": "Must have for milestone"},
        {"name": "priority:high", "color": "dc2626", "description": "Important for success"},
        {"name": "priority:medium", "color": "f59e0b", "description": "Nice to have"},
        {"name": "priority:low", "color": "6b7280", "description": "Future consideration"},

        # Team labels
        {"name": "team:backend", "color": "3b82f6", "description": "Backend development"},
        {"name": "team:frontend", "color": "10b981", "description": "Frontend/UI work"},
        {"name": "team:mobile", "color": "8b5cf6", "description": "Mobile-specific"},
        {"name": "team:ai", "color": "f59e0b", "description": "AI/ML engineering"},
        {"name": "team:content", "color": "06b6d4", "description": "Content and subject expertise"},
        {"name": "team:devops", "color": "84cc16", "description": "Infrastructure and deployment"},

        # Type labels
        {"name": "feature:new", "color": "22c55e", "description": "New functionality"},
        {"name": "feature:enhancement", "color": "3b82f6", "description": "Improvement to existing"},
        {"name": "bug:critical", "color": "dc2626", "description": "Blocking issues"},
        {"name": "bug:high", "color": "f59e0b", "description": "Important fixes"},
        {"name": "research", "color": "6366f1", "description": "Investigation needed"},
        {"name": "technical-debt", "color": "64748b", "description": "Code quality improvements"},
    ]

    print("🏷️ Creating labels...")
    for label_data in labels:
        try:
            repo.create_label(
                name=label_data["name"],
                color=label_data["color"],
                description=label_data.get("description", "")
            )
            print(f"  ✅ {label_data['name']}")
        except Exception as e:
            if "already_exists" in str(e) or "Validation Failed" in str(e):
                print(f"  ⚠️ {label_data['name']} (already exists)")
            else:
                print(f"  ❌ {label_data['name']}: {e}")

def setup_milestones(repo):
    """Create sprint milestones"""
    base_date = datetime.now()
    milestones_data = [
        {
            "title": "Sprint 1-2: Architecture Foundation",
            "description": "Async processing pipeline and memory management - Target: 3x speed improvement, 95% reliability",
            "due_date": base_date + timedelta(weeks=2)
        },
        {
            "title": "Sprint 3-4: Smart Chunking",
            "description": "Semantic chunking and content-aware processing - Target: 40% better coherence, 50% cost reduction",
            "due_date": base_date + timedelta(weeks=4)
        },
        {
            "title": "Sprint 5-6: MCAT Content Optimization",
            "description": "Question style matching and MCAT-specific features - Target: 90% MCAT relevance",
            "due_date": base_date + timedelta(weeks=6)
        },
        {
            "title": "Sprint 7-8: Quality & Validation",
            "description": "Content verification and adaptive generation - Target: Fact-checking system",
            "due_date": base_date + timedelta(weeks=8)
        },
        {
            "title": "Sprint 9-10: Interface Overhaul",
            "description": "Real-time UX and mobile optimization - Target: 2min to first cards, 80% mobile satisfaction",
            "due_date": base_date + timedelta(weeks=10)
        },
        {
            "title": "Sprint 11-12: Integration Ecosystem",
            "description": "Platform integrations and workflow optimization - Target: Anki, Drive, Notion integration",
            "due_date": base_date + timedelta(weeks=12)
        }
    ]

    print("📅 Creating milestones...")
    created_milestones = {}
    for milestone_data in milestones_data:
        try:
            milestone = repo.create_milestone(
                title=milestone_data["title"],
                description=milestone_data["description"],
                due_on=milestone_data["due_date"]
            )
            created_milestones[milestone_data["title"]] = milestone
            print(f"  ✅ {milestone.title}")
        except Exception as e:
            if "already_exists" in str(e) or "Validation Failed" in str(e):
                print(f"  ⚠️ {milestone_data['title']} (already exists)")
                # Try to get existing milestone
                for m in repo.get_milestones(state="all"):
                    if m.title == milestone_data["title"]:
                        created_milestones[milestone_data["title"]] = m
                        break
            else:
                print(f"  ❌ {milestone_data['title']}: {e}")

    return created_milestones

def setup_issues(repo, milestones):
    """Create all Phase 1 project issues"""

    issues = [
        # Sprint 1-2: Architecture Foundation Issues
        {
            "title": "🚀 Implement async/await for LLM calls",
            "body": """## Epic: Core Performance
**Story Points:** 8
**Priority:** High
**Team:** Backend

### 🎯 Definition of Done
All LLM calls use asyncio, achieving 3x speed improvement over current synchronous implementation

### ✅ Acceptance Criteria
- [ ] Replace all synchronous LLM calls with async/await in `apps/api/app/llm_service.py`
- [ ] Implement proper error handling for async operations with retry logic
- [ ] Performance tests show 3x improvement over current implementation
- [ ] No regression in functionality or accuracy
- [ ] Documentation updated with async patterns and best practices

### 🔧 Technical Notes
- Current LLM calls in `llm_service.py` are synchronous and blocking
- Need to handle rate limiting with async patterns (exponential backoff)
- Consider connection pooling for better performance
- Update both OpenAI and Anthropic client calls to use async methods
- Implement proper async context managers for resource cleanup

### 📁 Files to Modify
- `apps/api/app/llm_service.py` - Main LLM service conversion
- `apps/api/app/enhanced_cardgen.py` - Update card generation calls
- `apps/api/app/mildown_quality_cardgen.py` - Update quality card generation
- Add new async utilities and patterns

### 🔗 Dependencies
None - this is a foundational change that enables other performance improvements

### ⏱️ Estimated Time
2-3 days for implementation + 1 day for comprehensive testing + 0.5 day documentation

### 📊 Success Metrics
- Processing time reduced by 3x for typical workloads
- Memory usage stable during concurrent operations
- Error rate remains under 1%
- All existing tests pass with async implementation""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "⚡ Replace ThreadPoolExecutor with asyncio queues",
            "body": """## Epic: Core Performance
**Story Points:** 5
**Priority:** High
**Team:** Backend

### 🎯 Definition of Done
Queue-based processing with backpressure handling replaces current ThreadPoolExecutor

### ✅ Acceptance Criteria
- [ ] Implement asyncio queue system for chunk processing
- [ ] Add backpressure handling to prevent memory overflow
- [ ] Remove all ThreadPoolExecutor usage from codebase
- [ ] Performance benchmarks show improved throughput under load
- [ ] Memory usage remains stable during high-concurrency processing

### 🔧 Technical Notes
- Current implementation in `mildown_quality_cardgen.py:277` uses ThreadPoolExecutor
- Need to handle queue overflow scenarios gracefully
- Consider priority queues for different content types and urgency
- Implement graceful shutdown for pending tasks
- Add monitoring for queue depth and processing rates

### 📁 Files to Modify
- `apps/api/app/mildown_quality_cardgen.py` - Main processing pipeline
- `apps/api/app/enhanced_cardgen.py` - Enhanced card generation
- Add queue management utilities

### 🔗 Dependencies
- Depends on async LLM calls implementation (Issue #1)

### ⏱️ Estimated Time
2 days for implementation + 1 day for testing and optimization

### 📊 Success Metrics
- Queue processing throughput increased by 2x
- Memory usage stable under sustained load
- Zero task droppage under normal conditions
- Graceful degradation under extreme load""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "📡 Add WebSocket real-time progress updates",
            "body": """## Epic: Performance & UX
**Story Points:** 8
**Priority:** High
**Team:** Frontend + Backend

### 🎯 Definition of Done
Live progress updates in UI without polling, using WebSocket connection

### ✅ Acceptance Criteria
- [ ] WebSocket server implementation for progress updates in FastAPI
- [ ] Frontend WebSocket client with automatic reconnection logic
- [ ] Real-time progress bar updates during processing (granular stages)
- [ ] Replace current polling mechanism completely
- [ ] Handle connection drops gracefully with reconnection
- [ ] Mobile-friendly WebSocket implementation with proper fallbacks

### 🔧 Technical Notes
- Current polling implementation in `apps/web/src/app/multi-source/page.tsx`
- Consider using FastAPI WebSocket support or Socket.IO for better compatibility
- Need to handle multiple concurrent processing jobs per user
- Implement proper authentication for WebSocket connections
- Add heartbeat mechanism to detect stale connections

### 📁 Files to Modify
- `apps/api/app/main.py` - Add WebSocket endpoints
- `apps/web/src/app/multi-source/page.tsx` - Replace polling with WebSocket
- `apps/web/src/components/MultiSourceInput.tsx` - Update progress components
- Add WebSocket utilities and connection management

### 🔗 Dependencies
- Depends on asyncio queue implementation (Issue #2)

### ⏱️ Estimated Time
3 days for backend WebSocket + 2 days frontend integration + 1 day testing

### 📊 Success Metrics
- Real-time updates with <500ms latency
- 99% connection reliability
- Seamless mobile experience
- Zero polling requests""",
            "labels": ["epic:performance", "epic:ux", "priority:high", "team:frontend", "team:backend"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "💾 Implement streaming file processing",
            "body": """## Epic: Core Performance
**Story Points:** 13
**Priority:** Critical
**Team:** Backend

### 🎯 Definition of Done
Process files larger than available RAM without loading entire file into memory

### ✅ Acceptance Criteria
- [ ] Stream-based file parsing for PDFs, DOCX, and other formats
- [ ] Memory usage remains constant regardless of file size
- [ ] Support files up to 1GB+ without crashes or performance degradation
- [ ] Maintain current parsing accuracy and functionality
- [ ] Performance tests with large files (500MB+ textbooks)
- [ ] Error handling for corrupted or invalid files with proper cleanup

### 🔧 Technical Notes
- Current implementation loads entire files in `apps/api/app/parsers.py`
- Need streaming parsers: PyPDF2 → pymupdf streams for PDFs
- Consider chunked processing with generators and iterators
- Memory-mapped files for very large documents
- Implement proper cleanup for file handles and temporary resources
- Add progress tracking for large file processing

### 📁 Files to Modify
- `apps/api/app/parsers.py` - Complete rewrite for streaming
- `apps/api/app/routes/uploads.py` - Update file handling logic
- Add streaming utilities and memory management tools

### 🔗 Dependencies
None - foundational infrastructure change

### ⏱️ Estimated Time
4-5 days for implementation + 2 days comprehensive testing + 1 day optimization

### 📊 Success Metrics
- Handle 1GB+ files without memory issues
- Constant memory usage regardless of file size
- Processing speed maintained or improved
- Zero memory leaks during extended processing""",
            "labels": ["epic:performance", "priority:critical", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "🗺️ Add memory-mapped file handling for large PDFs",
            "body": """## Epic: Core Performance
**Story Points:** 8
**Priority:** High
**Team:** Backend

### 🎯 Definition of Done
Handle 1000+ page PDFs without memory issues using memory-mapped file access

### ✅ Acceptance Criteria
- [ ] Implement memory-mapped file access for PDF processing
- [ ] Test successfully with 1000+ page textbooks and reference materials
- [ ] Memory usage stays under 512MB regardless of PDF size
- [ ] Maintain current PDF parsing accuracy for text and metadata
- [ ] Support both text and image extraction from large PDFs
- [ ] Performance benchmarks show consistent processing speed

### 🔧 Technical Notes
- Current PDF processing loads entire file into memory causing crashes
- Use mmap for file access, process in chunks with smart caching
- Consider caching frequently accessed pages for performance
- May need custom PDF streaming parser for complex documents
- Handle cross-platform mmap differences (Windows/macOS/Linux)
- Implement proper error handling for corrupted PDFs

### 📁 Files to Modify
- `apps/api/app/parsers.py` - Update PDF processing logic
- Add new `pdf_streaming.py` module for memory-mapped processing
- Update requirements.txt if new PDF libraries needed

### 🔗 Dependencies
- Depends on streaming file processing (Issue #4)

### ⏱️ Estimated Time
3 days for implementation + 1 day testing with large files + 1 day optimization

### 📊 Success Metrics
- Successfully process 1000+ page PDFs
- Memory usage under 512MB for any PDF size
- Processing time scales linearly with content, not file size
- Zero crashes on large academic textbooks""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        }
    ]

    print(f"📝 Creating {len(issues)} issues...")
    created_issues = []
    for i, issue_data in enumerate(issues, 1):
        try:
            milestone = milestones.get(issue_data["milestone"])
            issue = repo.create_issue(
                title=issue_data["title"],
                body=issue_data["body"],
                labels=issue_data["labels"],
                milestone=milestone
            )
            created_issues.append(issue)
            print(f"  ✅ Issue #{issue.number}: {issue.title[:60]}...")
        except Exception as e:
            print(f"  ❌ Error creating issue {i}: {str(e)[:100]}...")

    print(f"📊 Successfully created {len(created_issues)} issues")
    return created_issues

if __name__ == "__main__":
    setup_existing_repository()
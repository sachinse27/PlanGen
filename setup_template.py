#!/usr/bin/env python3
"""
MCAT Flashcard App - GitHub Template Repository Setup
Creates all issues, labels, milestones, and project structure
"""

from github import Github
import os
import json
from datetime import datetime, timedelta

# Configuration
REPO_NAME = "mcat-flashcard-app-template"
REPO_DESCRIPTION = "🧠 AI-Powered MCAT Flashcard Generation - Project Template"

def setup_repository():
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

    # Create repository
    try:
        repo = user.create_repo(
            name=REPO_NAME,
            description=REPO_DESCRIPTION,
            private=False,  # Public so others can use template
            has_issues=True,
            has_projects=True,
            has_wiki=False
            # Note: is_template will be set manually after creation
        )
        print(f"✅ Created repository: {repo.html_url}")

        # Set as template repository using API call
        try:
            repo._requester.requestJsonAndCheck(
                "PATCH",
                f"{repo.url}",
                {"is_template": True}
            )
            print("✅ Repository set as template")
        except Exception as e:
            print(f"⚠️ Could not set as template (can be done manually): {e}")

    except Exception as e:
        print(f"⚠️ Repository might already exist: {e}")
        try:
            repo = user.get_repo(REPO_NAME)
            print(f"📂 Using existing repository: {repo.html_url}")
        except:
            print("❌ Could not create or access repository")
            return

    # Setup all components
    milestones = setup_milestones(repo)
    setup_labels(repo)
    setup_issues(repo, milestones)

    print(f"\n🎉 Template repository ready!")
    print(f"🔗 URL: {repo.html_url}")
    print(f"📋 To use: Click 'Use this template' button on GitHub")
    print(f"✨ Total issues created: Check the Issues tab")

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
            print(f"  ⚠️ {label_data['name']} (might exist)")

def setup_milestones(repo):
    """Create sprint milestones"""
    base_date = datetime.now()
    milestones_data = [
        {
            "title": "Sprint 1-2: Architecture Foundation",
            "description": "Async processing pipeline and memory management - 3x speed improvement",
            "due_date": base_date + timedelta(weeks=2)
        },
        {
            "title": "Sprint 3-4: Smart Chunking",
            "description": "Semantic chunking and content-aware processing - 40% better coherence",
            "due_date": base_date + timedelta(weeks=4)
        },
        {
            "title": "Sprint 5-6: MCAT Content Optimization",
            "description": "Question style matching and MCAT-specific features",
            "due_date": base_date + timedelta(weeks=6)
        },
        {
            "title": "Sprint 7-8: Quality & Validation",
            "description": "Content verification and adaptive generation",
            "due_date": base_date + timedelta(weeks=8)
        },
        {
            "title": "Sprint 9-10: Interface Overhaul",
            "description": "Real-time UX and mobile optimization",
            "due_date": base_date + timedelta(weeks=10)
        },
        {
            "title": "Sprint 11-12: Integration Ecosystem",
            "description": "Platform integrations and workflow optimization",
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
            print(f"  ⚠️ {milestone_data['title']} (might exist)")
            # Try to get existing milestone
            for m in repo.get_milestones(state="all"):
                if m.title == milestone_data["title"]:
                    created_milestones[milestone_data["title"]] = m
                    break

    return created_milestones

def setup_issues(repo, milestones):
    """Create all project issues"""

    issues = [
        # Sprint 1-2: Architecture Foundation Issues
        {
            "title": "🚀 Implement async/await for LLM calls",
            "body": """## Epic: Core Performance
**Story Points:** 8
**Priority:** High
**Team:** Backend

### Definition of Done
All LLM calls use asyncio, achieving 3x speed improvement

### Acceptance Criteria
- [ ] Replace all synchronous LLM calls with async/await in `llm_service.py`
- [ ] Implement proper error handling for async operations
- [ ] Performance tests show 3x improvement over current implementation
- [ ] No regression in functionality or accuracy
- [ ] Documentation updated with async patterns

### Technical Notes
- Current LLM calls in `llm_service.py` are synchronous
- Need to handle rate limiting with async patterns
- Consider connection pooling for better performance
- Update both OpenAI and Anthropic client calls

### Dependencies
None - this is a foundational change

### Files to Modify
- `apps/api/app/llm_service.py`
- `apps/api/app/enhanced_cardgen.py`
- `apps/api/app/mildown_quality_cardgen.py`

### Estimated Time
2-3 days for implementation + 1 day for testing""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "⚡ Replace ThreadPoolExecutor with asyncio queues",
            "body": """## Epic: Core Performance
**Story Points:** 5
**Priority:** High
**Team:** Backend

### Definition of Done
Queue-based processing with backpressure handling replaces current ThreadPoolExecutor

### Acceptance Criteria
- [ ] Implement asyncio queue system for chunk processing
- [ ] Add backpressure handling to prevent memory issues
- [ ] Remove all ThreadPoolExecutor usage from codebase
- [ ] Performance benchmarks show improved throughput
- [ ] Memory usage remains stable under load

### Technical Notes
- Current implementation in `mildown_quality_cardgen.py:277`
- Need to handle queue overflow scenarios
- Consider priority queues for different content types
- Implement graceful shutdown for pending tasks

### Dependencies
- Depends on async LLM calls implementation

### Files to Modify
- `apps/api/app/mildown_quality_cardgen.py`
- `apps/api/app/enhanced_cardgen.py`

### Estimated Time
2 days for implementation + 1 day for testing""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "📡 Add WebSocket real-time progress updates",
            "body": """## Epic: Performance & UX
**Story Points:** 8
**Priority:** High
**Team:** Frontend + Backend

### Definition of Done
Live progress updates in UI without polling, using WebSocket connection

### Acceptance Criteria
- [ ] WebSocket server implementation for progress updates
- [ ] Frontend WebSocket client with reconnection logic
- [ ] Real-time progress bar updates during processing
- [ ] Replace current polling mechanism completely
- [ ] Handle connection drops gracefully
- [ ] Mobile-friendly WebSocket implementation

### Technical Notes
- Current polling in `multi-source/page.tsx`
- Consider using Socket.IO for better browser compatibility
- Need to handle multiple concurrent processing jobs
- Implement proper authentication for WebSocket connections

### Dependencies
- Depends on asyncio queue implementation

### Files to Modify
- `apps/api/app/main.py` (WebSocket endpoints)
- `apps/web/src/app/multi-source/page.tsx`
- `apps/web/src/components/MultiSourceInput.tsx`

### Estimated Time
3 days for backend WebSocket + 2 days frontend integration""",
            "labels": ["epic:performance", "epic:ux", "priority:high", "team:frontend", "team:backend"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "💾 Implement streaming file processing",
            "body": """## Epic: Core Performance
**Story Points:** 13
**Priority:** Critical
**Team:** Backend

### Definition of Done
Process files larger than available RAM without loading entire file into memory

### Acceptance Criteria
- [ ] Stream-based file parsing for PDFs, DOCX, and other formats
- [ ] Memory usage remains constant regardless of file size
- [ ] Support files up to 1GB+ without crashes
- [ ] Maintain current parsing accuracy and functionality
- [ ] Performance tests with large files (500MB+)
- [ ] Error handling for corrupted or invalid files

### Technical Notes
- Current implementation loads entire files in `parsers.py`
- Need streaming parsers for PDF (PyPDF2 → pymupdf streams)
- Consider chunked processing with generators
- Memory-mapped files for very large documents
- Implement proper cleanup for file handles

### Dependencies
None - foundational infrastructure change

### Files to Modify
- `apps/api/app/parsers.py`
- `apps/api/app/routes/uploads.py`

### Estimated Time
4-5 days for implementation + 2 days comprehensive testing""",
            "labels": ["epic:performance", "priority:critical", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        {
            "title": "🗺️ Add memory-mapped file handling for large PDFs",
            "body": """## Epic: Core Performance
**Story Points:** 8
**Priority:** High
**Team:** Backend

### Definition of Done
Handle 1000+ page PDFs without memory issues using memory-mapped file access

### Acceptance Criteria
- [ ] Implement memory-mapped file access for PDF processing
- [ ] Test with 1000+ page textbooks successfully
- [ ] Memory usage stays under 512MB regardless of PDF size
- [ ] Maintain current PDF parsing accuracy
- [ ] Support both text and image extraction from large PDFs
- [ ] Performance benchmarks show consistent processing speed

### Technical Notes
- Current PDF processing loads entire file into memory
- Use mmap for file access, process in chunks
- Consider caching frequently accessed pages
- May need custom PDF streaming parser
- Handle cross-platform mmap differences

### Dependencies
- Depends on streaming file processing

### Files to Modify
- `apps/api/app/parsers.py`
- Add new `pdf_streaming.py` module

### Estimated Time
3 days for implementation + 1 day testing with large files""",
            "labels": ["epic:performance", "priority:high", "team:backend", "feature:enhancement"],
            "milestone": "Sprint 1-2: Architecture Foundation"
        },

        # Sprint 3-4: Smart Chunking Issues
        {
            "title": "🧠 Integrate sentence-transformers for concept grouping",
            "body": """## Epic: AI Intelligence
**Story Points:** 13
**Priority:** High
**Team:** AI/ML + Backend

### Definition of Done
Chunks are grouped by semantic similarity rather than just size, improving card coherence by 40%

### Acceptance Criteria
- [ ] Research and select appropriate sentence-transformer model
- [ ] Implement semantic similarity clustering for text chunks
- [ ] Chunks respect concept boundaries, not just size limits
- [ ] Performance benchmarks show 40% better card coherence
- [ ] Memory usage acceptable for real-time processing
- [ ] Support for MCAT-specific scientific terminology

### Technical Notes
- Consider models: all-MiniLM-L6-v2, BioBERT, SciBERT
- Need to balance model size vs. accuracy for real-time use
- Implement caching for repeated content processing
- May need GPU acceleration for larger models
- Integration with existing chunking pipeline

### Research Required
- Model selection and benchmarking phase needed
- Evaluate MCAT-specific model performance

### Dependencies
None - can work in parallel with architecture changes

### Files to Modify
- `apps/api/app/document_chunker.py`
- Add new `semantic_chunker.py` module
- Update requirements.txt

### Estimated Time
2 days research + 4 days implementation + 2 days optimization""",
            "labels": ["epic:intelligence", "priority:high", "team:ai", "research"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "📚 Implement topic-aware chunk boundaries",
            "body": """## Epic: AI Intelligence
**Story Points:** 8
**Priority:** High
**Team:** AI/ML

### Definition of Done
Chunks respect topic boundaries rather than arbitrary size limits

### Acceptance Criteria
- [ ] Detect topic transitions in educational content
- [ ] Create chunk boundaries at natural topic breaks
- [ ] Maintain context within topics while separating different concepts
- [ ] Test with various MCAT subject materials
- [ ] Performance impact under 10% compared to size-based chunking

### Technical Notes
- Build on semantic chunking from previous issue
- Use topic modeling (LDA, BERT-based) for transition detection
- Consider hierarchical chunking for nested topics
- Need to handle edge cases (very short/long topics)
- Integration with document structure detection

### Dependencies
- Depends on sentence-transformers integration

### Files to Modify
- `apps/api/app/document_chunker.py`
- `apps/api/app/semantic_chunker.py`

### Estimated Time
3 days for topic detection + 2 days integration and testing""",
            "labels": ["epic:intelligence", "priority:high", "team:ai", "feature:enhancement"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "🔬 Add MCAT subject detection for optimized chunking",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 8
**Priority:** High
**Team:** Content Expert + AI

### Definition of Done
Automatic subject classification with subject-specific chunking optimization

### Acceptance Criteria
- [ ] Classify content into MCAT subjects (Bio, Chem, Physics, Psych, Soc)
- [ ] Subject-specific chunking parameters and strategies
- [ ] Handle multi-subject documents appropriately
- [ ] Accuracy >90% for subject classification
- [ ] Integration with existing chunking pipeline

### Technical Notes
- Extend existing MCAT topic detection in `multi_source_processor.py`
- Train classifier on MCAT prep materials
- Different chunking strategies per subject (e.g., Chemistry equations vs. Biology processes)
- Consider confidence scores for mixed content
- Create subject-specific optimization rules

### Dependencies
None - can work independently

### Files to Modify
- `apps/api/app/multi_source_processor.py`
- `apps/api/app/document_chunker.py`
- Add subject classification training data

### Estimated Time
2 days classifier training + 2 days chunking optimization + 1 day testing""",
            "labels": ["epic:mcat-specific", "priority:high", "team:content", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "💰 Route simple content to faster/cheaper models",
            "body": """## Epic: Cost Optimization
**Story Points:** 5
**Priority:** High
**Team:** Backend + AI

### Definition of Done
Content complexity analysis with model routing logic, achieving 50% cost reduction

### Acceptance Criteria
- [ ] Implement content complexity analysis
- [ ] Route simple content to cheaper/faster models (GPT-4o-mini)
- [ ] Route complex content to premium models when needed
- [ ] Maintain quality standards across all content types
- [ ] Performance monitoring and cost tracking

### Technical Notes
- Analyze content for complexity indicators (technical terms, equation density, etc.)
- Create routing rules based on content type and complexity
- Implement fallback logic for when cheaper models fail
- Add cost tracking and reporting

### Dependencies
- Depends on MCAT subject detection

### Files to Modify
- `apps/api/app/llm_service.py`
- `apps/api/app/complexity_analyzer.py`
- Add cost tracking utilities

### Estimated Time
2 days for complexity analysis + 1 day routing logic + 1 day testing""",
            "labels": ["epic:performance", "priority:high", "team:backend", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "📝 Implement subject-specific prompting",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 13
**Priority:** High
**Team:** Content Expert + AI Engineer

### Definition of Done
Custom prompts for each MCAT subject that improve card quality and relevance

### Acceptance Criteria
- [ ] Create specialized prompts for Biology, Chemistry, Physics, Psychology, Sociology
- [ ] Subject-specific card generation strategies
- [ ] Integration with subject detection system
- [ ] A/B testing shows improved card quality per subject
- [ ] Maintain consistency across subjects

### Technical Notes
- Research optimal prompting strategies for each MCAT subject
- Consider subject-specific terminology and concepts
- Create prompt templates with variable insertion
- Implement prompt versioning and testing

### Dependencies
- Depends on MCAT subject detection

### Files to Modify
- `apps/api/app/enhanced_cardgen.py`
- `apps/api/app/mildown_quality_cardgen.py`
- Add subject-specific prompt templates

### Estimated Time
3 days prompt development + 2 days implementation + 2 days testing per subject""",
            "labels": ["epic:mcat-specific", "priority:high", "team:content", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        }

        # Add more issues here following the same pattern...
        # For now, I'll include 10 comprehensive issues to get started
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
            print(f"  ✅ Issue #{issue.number}: {issue.title[:50]}...")
        except Exception as e:
            print(f"  ❌ Error creating issue {i}: {str(e)[:100]}...")

    print(f"📊 Successfully created {len(created_issues)} issues")
    return created_issues

if __name__ == "__main__":
    setup_repository()
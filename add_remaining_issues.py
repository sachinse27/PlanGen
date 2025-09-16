#!/usr/bin/env python3
"""
Add remaining Sprint 3-12 issues to complete the 6-month project plan
"""

from github import Github
import os

# Configuration for existing repository
REPO_OWNER = "sachinse27"
REPO_NAME = "PlanGen"

def add_remaining_issues():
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
        g = Github(token)

    # Get existing repository
    repo = g.get_repo(f"{REPO_OWNER}/{REPO_NAME}")
    print(f"📂 Adding remaining issues to: {repo.html_url}")

    # Get existing milestones
    milestones = {m.title: m for m in repo.get_milestones(state="all")}
    print(f"📅 Found {len(milestones)} milestones")

    # Add Sprint 3-12 issues
    sprint_3_4_issues = create_sprint_3_4_issues()
    sprint_5_6_issues = create_sprint_5_6_issues()
    sprint_7_8_issues = create_sprint_7_8_issues()
    sprint_9_10_issues = create_sprint_9_10_issues()
    sprint_11_12_issues = create_sprint_11_12_issues()

    all_new_issues = (
        sprint_3_4_issues + sprint_5_6_issues + sprint_7_8_issues +
        sprint_9_10_issues + sprint_11_12_issues
    )

    print(f"📝 Creating {len(all_new_issues)} additional issues...")

    created_count = 0
    for issue_data in all_new_issues:
        try:
            milestone = milestones.get(issue_data["milestone"])
            issue = repo.create_issue(
                title=issue_data["title"],
                body=issue_data["body"],
                labels=issue_data["labels"],
                milestone=milestone
            )
            created_count += 1
            print(f"  ✅ Issue #{issue.number}: {issue.title[:60]}...")
        except Exception as e:
            print(f"  ❌ Error creating issue: {str(e)[:100]}...")

    print(f"\n🎉 Successfully added {created_count} issues!")
    print(f"📊 Total project issues: ~{created_count + 5} issues across 6 sprints")
    print(f"🔗 View all issues: {repo.html_url}/issues")

def create_sprint_3_4_issues():
    return [
        {
            "title": "🧠 Integrate sentence-transformers for concept grouping",
            "body": """## Epic: AI Intelligence
**Story Points:** 13
**Priority:** High
**Team:** AI/ML + Backend

### 🎯 Definition of Done
Chunks are grouped by semantic similarity rather than just size, improving card coherence by 40%

### ✅ Acceptance Criteria
- [ ] Research and select appropriate sentence-transformer model for MCAT content
- [ ] Implement semantic similarity clustering for text chunks
- [ ] Chunks respect concept boundaries, not arbitrary size limits
- [ ] Performance benchmarks show 40% better card coherence
- [ ] Memory usage acceptable for real-time processing (<2GB)
- [ ] Support for MCAT-specific scientific terminology and concepts

### 🔧 Technical Notes
- Consider models: all-MiniLM-L6-v2, BioBERT, SciBERT for scientific content
- Need to balance model size vs. accuracy for real-time use
- Implement caching for repeated content processing
- May need GPU acceleration for larger models
- Integration with existing chunking pipeline in `document_chunker.py`

### 📊 Research Required
- Model selection and benchmarking phase needed
- Evaluate MCAT-specific model performance
- Compare processing speed vs. quality trade-offs

### 📁 Files to Modify
- `apps/api/app/document_chunker.py` - Add semantic chunking
- Add new `semantic_chunker.py` module
- Update `requirements.txt` with sentence-transformers

### 🔗 Dependencies
None - can work in parallel with architecture changes

### ⏱️ Estimated Time
2 days research + 4 days implementation + 2 days optimization + 1 day integration

### 📊 Success Metrics
- 40% improvement in card coherence scores
- Processing time under 30 seconds for typical documents
- Semantic chunks align with expert topic boundaries 90% of the time""",
            "labels": ["epic:intelligence", "priority:high", "team:ai", "research"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "📚 Implement topic-aware chunk boundaries",
            "body": """## Epic: AI Intelligence
**Story Points:** 8
**Priority:** High
**Team:** AI/ML

### 🎯 Definition of Done
Chunks respect topic boundaries rather than arbitrary size limits

### ✅ Acceptance Criteria
- [ ] Detect topic transitions in educational content automatically
- [ ] Create chunk boundaries at natural topic breaks
- [ ] Maintain context within topics while separating different concepts
- [ ] Test with various MCAT subject materials (Bio, Chem, Physics, etc.)
- [ ] Performance impact under 10% compared to size-based chunking

### 🔧 Technical Notes
- Build on semantic chunking from previous issue
- Use topic modeling (LDA, BERT-based) for transition detection
- Consider hierarchical chunking for nested topics (main topic → subtopics)
- Need to handle edge cases (very short/long topics)
- Integration with document structure detection

### 📁 Files to Modify
- `apps/api/app/document_chunker.py` - Add topic detection
- `apps/api/app/semantic_chunker.py` - Topic boundary logic
- Add topic modeling utilities

### 🔗 Dependencies
- Depends on sentence-transformers integration (Issue #6)

### ⏱️ Estimated Time
3 days for topic detection + 2 days integration and testing + 1 day optimization

### 📊 Success Metrics
- Topic boundaries align with expert assessment 85%+ of the time
- No more than 10% performance impact
- Better card quality within topic-coherent chunks""",
            "labels": ["epic:intelligence", "priority:high", "team:ai", "feature:enhancement"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "🔬 Add MCAT subject detection for optimized chunking",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 8
**Priority:** High
**Team:** Content Expert + AI

### 🎯 Definition of Done
Automatic subject classification with subject-specific chunking optimization

### ✅ Acceptance Criteria
- [ ] Classify content into MCAT subjects (Biology, Chemistry, Physics, Psychology, Sociology)
- [ ] Subject-specific chunking parameters and strategies
- [ ] Handle multi-subject documents appropriately with confidence scores
- [ ] Accuracy >90% for subject classification on MCAT materials
- [ ] Integration with existing chunking pipeline

### 🔧 Technical Notes
- Extend existing MCAT topic detection in `multi_source_processor.py`
- Train classifier on MCAT prep materials and textbooks
- Different chunking strategies per subject (Chemistry equations vs. Biology processes)
- Consider confidence scores for mixed content
- Create subject-specific optimization rules

### 📁 Files to Modify
- `apps/api/app/multi_source_processor.py` - Extend subject detection
- `apps/api/app/document_chunker.py` - Add subject-specific logic
- Add subject classification training data and models

### 🔗 Dependencies
None - can work independently

### ⏱️ Estimated Time
2 days classifier training + 2 days chunking optimization + 1 day testing + 1 day integration

### 📊 Success Metrics
- >90% accuracy on MCAT subject classification
- Subject-specific chunks improve card relevance by 25%
- Multi-subject documents handled correctly""",
            "labels": ["epic:mcat-specific", "priority:high", "team:content", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "💰 Route simple content to faster/cheaper models",
            "body": """## Epic: Cost Optimization
**Story Points:** 5
**Priority:** High
**Team:** Backend + AI

### 🎯 Definition of Done
Content complexity analysis with model routing logic, achieving 50% cost reduction

### ✅ Acceptance Criteria
- [ ] Implement content complexity analysis algorithm
- [ ] Route simple content to cheaper/faster models (GPT-4o-mini, Claude Haiku)
- [ ] Route complex content to premium models when quality is needed
- [ ] Maintain quality standards across all content types
- [ ] Performance monitoring and cost tracking with detailed metrics

### 🔧 Technical Notes
- Analyze content for complexity indicators (technical terms, equation density, concept depth)
- Create routing rules based on content type and complexity
- Implement fallback logic for when cheaper models fail quality checks
- Add comprehensive cost tracking and reporting
- Consider user preferences for speed vs. quality trade-offs

### 📁 Files to Modify
- `apps/api/app/llm_service.py` - Add model routing logic
- `apps/api/app/complexity_analyzer.py` - Enhance complexity analysis
- Add cost tracking utilities and reporting

### 🔗 Dependencies
- Depends on MCAT subject detection (Issue #8)

### ⏱️ Estimated Time
2 days for complexity analysis + 1 day routing logic + 1 day testing + 1 day monitoring

### 📊 Success Metrics
- 50% reduction in API costs while maintaining quality
- <5% quality degradation on simple content
- Smart routing decisions 95% accurate""",
            "labels": ["epic:performance", "priority:high", "team:backend", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        },

        {
            "title": "📝 Implement subject-specific prompting",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 13
**Priority:** High
**Team:** Content Expert + AI Engineer

### 🎯 Definition of Done
Custom prompts for each MCAT subject that improve card quality and relevance

### ✅ Acceptance Criteria
- [ ] Create specialized prompts for Biology, Chemistry, Physics, Psychology, Sociology
- [ ] Subject-specific card generation strategies and question types
- [ ] Integration with subject detection system
- [ ] A/B testing shows improved card quality per subject area
- [ ] Maintain consistency across subjects while optimizing for each

### 🔧 Technical Notes
- Research optimal prompting strategies for each MCAT subject
- Consider subject-specific terminology, concepts, and learning objectives
- Create prompt templates with variable insertion for flexibility
- Implement prompt versioning and A/B testing framework
- Include subject-specific example formats and styles

### 📁 Files to Modify
- `apps/api/app/enhanced_cardgen.py` - Add subject-specific logic
- `apps/api/app/mildown_quality_cardgen.py` - Update quality prompts
- Add subject-specific prompt templates and examples

### 🔗 Dependencies
- Depends on MCAT subject detection (Issue #8)

### ⏱️ Estimated Time
3 days prompt development + 2 days implementation + 2 days testing per major subject

### 📊 Success Metrics
- 25% improvement in subject-specific card quality
- Higher student satisfaction scores per subject
- Better alignment with MCAT question styles""",
            "labels": ["epic:mcat-specific", "priority:high", "team:content", "team:ai"],
            "milestone": "Sprint 3-4: Smart Chunking"
        }
    ]

def create_sprint_5_6_issues():
    return [
        {
            "title": "🎯 Analyze real MCAT question patterns",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 8
**Priority:** High
**Team:** Content Expert

### 🎯 Definition of Done
Pattern library for MCAT question styles that can guide card generation

### ✅ Acceptance Criteria
- [ ] Analyze 500+ real MCAT questions from official AAMC materials
- [ ] Identify question pattern templates for each subject
- [ ] Document question complexity levels and cognitive skills tested
- [ ] Create style guide for card generation matching MCAT format
- [ ] Establish difficulty calibration based on real exam questions

### 🔧 Technical Notes
- Access to AAMC practice materials and question banks
- Pattern analysis for passage-based vs. discrete questions
- Identification of high-yield topics and question types
- Documentation of answer choice patterns and distractors
- Create templates for different cognitive levels (knowledge, application, analysis)

### 📁 Files to Create
- MCAT question pattern analysis document
- Subject-specific question templates
- Difficulty calibration guidelines
- Style guide for card generation

### 🔗 Dependencies
- Access to AAMC materials (research phase)

### ⏱️ Estimated Time
3 days analysis + 2 days documentation + 1 day validation + 2 days template creation

### 📊 Success Metrics
- Comprehensive pattern library for all MCAT subjects
- Clear difficulty calibration system
- Templates ready for AI implementation""",
            "labels": ["epic:mcat-specific", "research", "team:content", "priority:high"],
            "milestone": "Sprint 5-6: MCAT Content Optimization"
        },

        {
            "title": "🔄 Generate cards matching AAMC style and difficulty",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 13
**Priority:** Critical
**Team:** AI Engineer + Content Expert

### 🎯 Definition of Done
Generated cards are indistinguishable from real MCAT questions in style and difficulty

### ✅ Acceptance Criteria
- [ ] Implement MCAT question pattern templates in card generation
- [ ] Generate cards that match official AAMC style guidelines
- [ ] Proper difficulty calibration across all subjects
- [ ] Include appropriate answer choices and distractors
- [ ] Blind testing shows 90%+ match with real MCAT questions

### 🔧 Technical Notes
- Build on question pattern analysis from previous issue
- Implement template-based generation with variable insertion
- Create answer choice generation that includes plausible distractors
- Implement difficulty scaling based on cognitive complexity
- Add quality checks against MCAT standards

### 📁 Files to Modify
- `apps/api/app/enhanced_cardgen.py` - Add MCAT template system
- `apps/api/app/mildown_quality_cardgen.py` - Update for MCAT standards
- Add MCAT question templates and validation

### 🔗 Dependencies
- Depends on MCAT question pattern analysis (Issue #11)

### ⏱️ Estimated Time
4 days template implementation + 3 days quality system + 2 days testing + 2 days refinement

### 📊 Success Metrics
- 90%+ of cards deemed authentic MCAT-style by experts
- Proper difficulty distribution matching real exam
- High student satisfaction with question quality""",
            "labels": ["epic:mcat-specific", "priority:critical", "team:ai", "team:content"],
            "milestone": "Sprint 5-6: MCAT Content Optimization"
        },

        {
            "title": "📖 Implement passage-based card generation",
            "body": """## Epic: MCAT-Specific Features
**Story Points:** 13
**Priority:** High
**Team:** AI Engineer

### 🎯 Definition of Done
Generate reading comprehension cards from research papers and passages

### ✅ Acceptance Criteria
- [ ] Process scientific passages and create comprehension questions
- [ ] Generate questions that test reading comprehension skills
- [ ] Create cards for CARS (Critical Analysis and Reasoning Skills) practice
- [ ] Support both scientific and humanities passages
- [ ] Questions test analysis, evaluation, and application skills

### 🔧 Technical Notes
- Different from standard fact-based cards - focus on comprehension
- Need to identify key points, arguments, and relationships in passages
- Generate questions that test understanding rather than memorization
- Consider passage length and complexity for optimal card creation
- Integration with existing card generation pipeline

### 📁 Files to Modify
- `apps/api/app/enhanced_cardgen.py` - Add passage processing
- Add passage analysis and question generation modules
- Create CARS-specific templates and patterns

### 🔗 Dependencies
- Depends on MCAT-style card generation (Issue #12)

### ⏱️ Estimated Time
4 days passage analysis + 3 days question generation + 2 days CARS optimization + 2 days testing

### 📊 Success Metrics
- Generate high-quality passage-based questions
- Proper comprehension skill testing
- Integration with overall card generation system""",
            "labels": ["epic:mcat-specific", "priority:high", "team:ai"],
            "milestone": "Sprint 5-6: MCAT Content Optimization"
        }
    ]

def create_sprint_7_8_issues():
    return [
        {
            "title": "✅ Add fact-checking against trusted sources",
            "body": """## Epic: Content Quality
**Story Points:** 13
**Priority:** High
**Team:** Content Expert + AI

### 🎯 Definition of Done
Verify facts against Khan Academy, AAMC, and other trusted educational sources

### ✅ Acceptance Criteria
- [ ] Integration with trusted educational APIs and databases
- [ ] Automatic fact verification for generated cards
- [ ] Flag cards with potential accuracy issues
- [ ] Confidence scoring for factual claims
- [ ] Manual review workflow for flagged content

### 🔧 Technical Notes
- API access to educational knowledge bases (Khan Academy, etc.)
- Fact extraction and verification algorithms
- Confidence scoring based on source reliability
- Integration with card generation pipeline
- Human review process for edge cases

### 📁 Files to Modify
- Add fact-checking service and verification utilities
- Update card generation to include verification step
- Create review workflow for flagged content

### 🔗 Dependencies
- API access to knowledge bases (external dependency)

### ⏱️ Estimated Time
3 days API integration + 3 days verification logic + 2 days workflow + 2 days testing

### 📊 Success Metrics
- 95%+ accuracy in fact verification
- Minimal false positives in flagging system
- Integrated workflow for content review""",
            "labels": ["epic:content-quality", "priority:high", "team:content", "team:ai"],
            "milestone": "Sprint 7-8: Quality & Validation"
        },

        {
            "title": "⚖️ Create difficulty calibration system",
            "body": """## Epic: Content Quality
**Story Points:** 8
**Priority:** High
**Team:** AI Engineer + Content Expert

### 🎯 Definition of Done
Consistent difficulty levels across all generated content

### ✅ Acceptance Criteria
- [ ] Implement difficulty scoring algorithm
- [ ] Calibrate against real MCAT question difficulty
- [ ] Consistent difficulty within each level
- [ ] User-selectable difficulty preferences
- [ ] Automatic difficulty balancing in card sets

### 🔧 Technical Notes
- Analysis of difficulty factors (concept complexity, cognitive load, etc.)
- Machine learning model for difficulty prediction
- Calibration against expert assessments and student performance
- Integration with card generation and user preferences

### 📁 Files to Modify
- Add difficulty analysis and calibration modules
- Update card generation with difficulty controls
- Create user preference system

### 🔗 Dependencies
- Depends on MCAT question analysis and fact-checking

### ⏱️ Estimated Time
3 days algorithm development + 2 days calibration + 2 days integration + 1 day testing

### 📊 Success Metrics
- Consistent difficulty perception across users
- Proper difficulty distribution in generated sets
- User satisfaction with difficulty levels""",
            "labels": ["epic:content-quality", "priority:high", "team:ai", "team:content"],
            "milestone": "Sprint 7-8: Quality & Validation"
        }
    ]

def create_sprint_9_10_issues():
    return [
        {
            "title": "⚡ Implement progressive card delivery",
            "body": """## Epic: User Experience
**Story Points:** 13
**Priority:** Critical
**Team:** Frontend Developer

### 🎯 Definition of Done
Show cards as they're generated, students can start reviewing within 2 minutes

### ✅ Acceptance Criteria
- [ ] Cards appear in UI as soon as they're generated
- [ ] No waiting for entire batch to complete
- [ ] Smooth streaming of cards to interface
- [ ] Real-time count updates and progress indication
- [ ] Immediate review capability for early cards

### 🔧 Technical Notes
- Build on WebSocket implementation from Sprint 1-2
- Stream individual cards rather than batching
- Optimistic UI updates with proper error handling
- Integration with existing card preview components
- Mobile-optimized streaming interface

### 📁 Files to Modify
- `apps/web/src/app/multi-source/page.tsx` - Progressive display
- `apps/web/src/components/EnhancedCardPreview.tsx` - Streaming preview
- Update WebSocket handlers for card streaming

### 🔗 Dependencies
- Depends on WebSocket implementation (Issue #3)

### ⏱️ Estimated Time
4 days streaming implementation + 2 days UI optimization + 2 days mobile testing

### 📊 Success Metrics
- Students can review first cards within 2 minutes
- Smooth progressive loading experience
- High user satisfaction with immediate feedback""",
            "labels": ["epic:ux", "priority:critical", "team:frontend"],
            "milestone": "Sprint 9-10: Interface Overhaul"
        },

        {
            "title": "📱 Responsive design for mobile study",
            "body": """## Epic: Mobile Experience
**Story Points:** 13
**Priority:** Critical
**Team:** Frontend Developer

### 🎯 Definition of Done
Full mobile experience optimized for touch and on-the-go study

### ✅ Acceptance Criteria
- [ ] Touch-optimized interface for all screen sizes
- [ ] Optimized study workflow for mobile devices
- [ ] Fast loading on mobile connections
- [ ] Gesture-based navigation (swipe, tap, etc.)
- [ ] Mobile-specific study features (quick review, etc.)

### 🔧 Technical Notes
- Responsive design with mobile-first approach
- Touch gesture implementation for card navigation
- Performance optimization for mobile devices
- Mobile-specific UI patterns and interactions
- Progressive Web App (PWA) capabilities

### 📁 Files to Modify
- All frontend components for responsive design
- Add mobile-specific styling and interactions
- Update navigation and layout for mobile

### 🔗 Dependencies
None - can work in parallel

### ⏱️ Estimated Time
5 days responsive implementation + 3 days mobile optimization + 2 days PWA features

### 📊 Success Metrics
- 80%+ mobile user satisfaction
- Fast performance on mobile devices
- Intuitive mobile study experience""",
            "labels": ["epic:mobile", "priority:critical", "team:frontend"],
            "milestone": "Sprint 9-10: Interface Overhaul"
        }
    ]

def create_sprint_11_12_issues():
    return [
        {
            "title": "📚 Anki export/import functionality",
            "body": """## Epic: Integrations
**Story Points:** 13
**Priority:** Critical
**Team:** Backend Developer

### 🎯 Definition of Done
Seamless compatibility with Anki, the most popular flashcard app

### ✅ Acceptance Criteria
- [ ] Export cards to standard Anki (.apkg) format
- [ ] Import existing Anki decks for enhancement
- [ ] Preserve card metadata and scheduling information
- [ ] Support for media files (images, audio) in export
- [ ] Batch export of multiple decks

### 🔧 Technical Notes
- Build on existing APKG functionality in `deck_export.py`
- Ensure compatibility with latest Anki versions
- Proper handling of card types and formatting
- Media file packaging and export
- Import functionality for deck enhancement

### 📁 Files to Modify
- `apps/api/app/deck_export.py` - Enhanced Anki compatibility
- Add import functionality and media handling
- Update export UI and batch operations

### 🔗 Dependencies
None - builds on existing functionality

### ⏱️ Estimated Time
4 days export enhancement + 3 days import feature + 2 days media handling + 2 days testing

### 📊 Success Metrics
- Perfect Anki compatibility
- Successful import/export of complex decks
- High user adoption of integration feature""",
            "labels": ["epic:integrations", "priority:critical", "team:backend"],
            "milestone": "Sprint 11-12: Integration Ecosystem"
        },

        {
            "title": "☁️ Google Drive auto-processing",
            "body": """## Epic: Integrations
**Story Points:** 8
**Priority:** High
**Team:** Backend Developer

### 🎯 Definition of Done
Auto-process files added to watched Google Drive folders

### ✅ Acceptance Criteria
- [ ] Google Drive API integration and authentication
- [ ] Automatic processing of files added to watched folders
- [ ] Support for various file types (PDF, DOCX, etc.)
- [ ] User-configurable processing settings per folder
- [ ] Email notifications when processing completes

### 🔧 Technical Notes
- Google Drive API webhooks for file changes
- Authentication flow and token management
- Background processing of newly added files
- Integration with existing file processing pipeline
- Error handling and retry logic for failed processing

### 📁 Files to Modify
- Add Google Drive service and webhook handlers
- Update file processing to support Drive sources
- Create authentication and settings management

### 🔗 Dependencies
- Google Drive API access and setup

### ⏱️ Estimated Time
3 days API integration + 2 days webhook processing + 2 days authentication + 1 day testing

### 📊 Success Metrics
- Reliable auto-processing of Drive files
- User-friendly authentication flow
- High satisfaction with automated workflow""",
            "labels": ["epic:integrations", "priority:high", "team:backend"],
            "milestone": "Sprint 11-12: Integration Ecosystem"
        },

        {
            "title": "🔗 Notion/Obsidian plugin development",
            "body": """## Epic: Integrations
**Story Points:** 13
**Priority:** High
**Team:** Frontend Developer

### 🎯 Definition of Done
Turn knowledge graphs and notes into flashcards directly from note-taking apps

### ✅ Acceptance Criteria
- [ ] Notion plugin for direct card generation from pages
- [ ] Obsidian plugin for processing markdown notes
- [ ] Preserve internal links and note structure
- [ ] Batch processing of multiple notes/pages
- [ ] Sync generated cards back to note-taking apps

### 🔧 Technical Notes
- Plugin development for Notion and Obsidian APIs
- Markdown and rich text processing
- Link preservation and knowledge graph integration
- Plugin distribution and installation process
- Two-way sync capabilities

### 📁 Files to Create
- Separate plugin projects for Notion and Obsidian
- API integration for card generation
- Plugin documentation and distribution

### 🔗 Dependencies
- Plugin development research and API access

### ⏱️ Estimated Time
4 days Notion plugin + 4 days Obsidian plugin + 2 days sync features + 2 days distribution

### 📊 Success Metrics
- Successful plugin distribution and adoption
- Seamless integration with note-taking workflows
- High user satisfaction with knowledge graph integration""",
            "labels": ["epic:integrations", "priority:high", "team:frontend"],
            "milestone": "Sprint 11-12: Integration Ecosystem"
        }
    ]

if __name__ == "__main__":
    add_remaining_issues()
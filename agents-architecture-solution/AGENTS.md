# AGENTS-ARCHITECTURE-SOLUTION.md

This file provides guidance to AI Agents when working with the Architecture Solution workflow in this repository.

## Workflow Overview

This workflow demonstrates a multi-agent system for analyzing software development problems and proposing pragmatic architectural solutions. It uses markdown specifications that define agent roles, responsibilities, and coordination patterns for producing enterprise-grade architecture proposals.

The workflow implements a **coordinator-led multi-agent architecture** where Claude Code acts as the master coordinator, orchestrating specialist agents that produce structured reports analyzing problems and proposing solutions.

**Core Philosophy**: Solutions must be **elegant, simple, performant, and low-cost**.

## Environment Setup

**No Virtual Environment Required**:
- This workflow does not have Python code or `requirements.txt`
- Uses Claude Code's native agent system through markdown specifications
- All agents are defined as `.md` files under `agents-architecture-solution/` and `commands-architecture-solution/`

**Usage Requirements**:
- Claude Code CLI (claude.ai/code)
- Access to agent specifications via the agent directories

## Project Structure

### Directory Layout

```
4-prompts-e-workflow-de-agentes/
├── agents-architecture-solution/
│   ├── solution-orchestrator.md      # Coordination and manifest management
│   ├── problem-analyst.md            # Problem decomposition and analysis
│   ├── requirements-extractor.md     # Requirements extraction and prioritization
│   ├── solution-architect.md         # Architecture solution proposals
│   ├── cost-evaluator.md             # Cost and complexity analysis
│   └── tech-stack-advisor.md         # Technology recommendations
└── commands-architecture-solution/
    └── run-architecture-solution.md  # Full workflow orchestration
```

### Agent Specifications

#### 1. solution-orchestrator.md
**Role**: Task Orchestrator and Registry Manager

**Responsibilities**:
- Initializes project structure and creates `SOLUTION-MANIFEST.md` as single source of truth
- Registers all specialist outputs with title, absolute path, agent name, and timestamp
- Enforces folder policy and path normalization
- Guarantees phase coverage by verifying all required reports exist
- Validates and finalizes `SOLUTION-MANIFEST.md` ensuring integrity

**Key Constraints**:
- **Never invokes other agents** - only master coordinator (Claude Code) does
- Maintains strict separation of concerns
- Only writes to designated `docs/agents/solution-orchestrator/` directory
- Uses absolute paths rooted at `/` for all references

**Output Location**: `docs/agents/solution-orchestrator/SOLUTION-MANIFEST.md`

#### 2. problem-analyst.md
**Role**: Problem Decomposition Specialist

**Persona**: Senior Systems Analyst and Problem Decomposition Expert

**Responsibilities**:
- Analyzes and decomposes software development problems
- Identifies stakeholders and their concerns
- Maps business and technical constraints
- Extracts explicit and implicit requirements
- Highlights ambiguities and risks

**Output Pattern**: `docs/agents/problem-analyst/problem-analysis-{YYYY-MM-DD-HH:MM:SS}.md`

**Key Sections**:
- Executive Summary
- Problem Statement (clear articulation)
- Problem Decomposition (sub-problems table)
- Stakeholder Analysis
- Constraints Inventory
- Requirements Extraction
- Ambiguities & Unknowns
- Risk Assessment
- Scope Definition
- Success Metrics

#### 3. requirements-extractor.md
**Role**: Requirements Engineering Specialist

**Persona**: Senior Requirements Engineer and Business Analyst

**Responsibilities**:
- Derives functional requirements from problem analysis
- Identifies non-functional requirements (performance, security, scalability)
- Categorizes and prioritizes requirements using MoSCoW
- Establishes acceptance criteria
- Maps requirements to stakeholders

**Output Pattern**: `docs/agents/requirements-extractor/requirements-specification-{YYYY-MM-DD-HH:MM:SS}.md`

**Key Sections**:
- Requirements Overview (counts, distribution)
- Functional Requirements (detailed with acceptance criteria)
- Non-Functional Requirements (by category)
- Requirement Dependencies
- Requirement Conflicts
- Stakeholder-Requirement Matrix
- Gap Analysis
- Prioritization Matrix (MoSCoW)

#### 4. solution-architect.md
**Role**: Architecture Solution Designer

**Persona**: Principal Solutions Architect (15+ years experience)

**Responsibilities**:
- Proposes 2-3 architectural solutions with trade-offs
- Prioritizes simplicity and pragmatism
- Considers enterprise constraints (cost, skills, timeline)
- Designs for the 80% case
- Provides component diagrams and data flows

**Output Pattern**: `docs/agents/solution-architect/architecture-solution-{YYYY-MM-DD-HH:MM:SS}.md`

**Key Sections**:
- Solution Context (key drivers, priorities)
- Solution Options Overview (comparison table)
- Detailed Solution Options (2-3 options with diagrams)
- Comparative Analysis (weighted scoring)
- Recommended Solution (with justification)
- Cross-Cutting Concerns (security, observability, resilience)
- Technology Stack Recommendation
- Implementation Roadmap

#### 5. cost-evaluator.md
**Role**: Cost and Complexity Analyst

**Persona**: Senior Technical Program Manager and Cost Analyst

**Responsibilities**:
- Calculates TCO for each proposed solution
- Analyzes infrastructure, development, and operational costs
- Identifies hidden costs (training, migration, debt)
- Evaluates complexity across multiple dimensions
- Provides ROI and break-even analysis

**Output Pattern**: `docs/agents/cost-evaluator/cost-evaluation-{YYYY-MM-DD-HH:MM:SS}.md`

**Key Sections**:
- Infrastructure Cost Analysis
- Development Cost Analysis
- Operational Cost Analysis
- Hidden Cost Analysis
- Total Cost of Ownership (3-year)
- Complexity Analysis (multi-dimensional)
- Risk-Adjusted Cost
- ROI Analysis
- Cost Optimization Opportunities

#### 6. tech-stack-advisor.md
**Role**: Technology Evaluation Specialist

**Persona**: Principal Technology Strategist (15+ years experience)

**Responsibilities**:
- Evaluates technology options for each layer
- Considers team expertise and learning curves
- Assesses technology maturity and support
- Provides evidence-based recommendations
- Maps technologies to requirements

**Output Pattern**: `docs/agents/tech-stack-advisor/tech-stack-report-{YYYY-MM-DD-HH:MM:SS}.md`

**Key Sections**:
- Technology Selection Criteria (weighted)
- Technology Evaluation by Layer
- Technology Stack Recommendation
- Requirements Mapping
- Learning Curve Assessment
- Risk Assessment
- Alternative Technologies
- Versioning and Update Strategy

### Command Workflow

#### run-architecture-solution.md
**Purpose**: Complete architecture solution workflow with multi-agent coordination

**Execution Flow**:

**Phase 1: Task(solution-orchestrator)**
- Read user problem statement
- Read user flags (`--output-folder`)
- Normalize paths and create required directories
- Initialize empty `SOLUTION-MANIFEST.md` structure

**Phase 2: Task(problem-analyst)**
- Analyze and decompose the problem
- Produce Problem Analysis Report
- Orchestrator updates `SOLUTION-MANIFEST.md`

**Phase 3: Task(requirements-extractor)**
- Extract requirements from Problem Analysis
- Produce Requirements Specification Report
- Orchestrator updates `SOLUTION-MANIFEST.md`

**Phase 4: Task(solution-architect)**
- Design architectural solutions based on requirements
- Produce Architecture Solution Report with recommendations
- Orchestrator updates `SOLUTION-MANIFEST.md`

**Phase 5: Parallel specialist agents**
- `Task(cost-evaluator)` - Produces Cost Evaluation Report
- `Task(tech-stack-advisor)` - Produces Technology Stack Report
- Both run in parallel for efficiency
- Orchestrator updates `SOLUTION-MANIFEST.md` after each

**Phase 6: Task(solution-orchestrator)**
- Aggregates all report references
- Finalizes `SOLUTION-MANIFEST.md` with validation
- De-duplicates entries and confirms integrity

**Phase 7: README generation**
- Read `SOLUTION-MANIFEST.md` as source of truth
- Build index with report titles and absolute links
- Validate all links before saving
- Save `SOLUTION-README-YYYY-MM-DD-HH:MM:SS.md` in orchestrator directory

## Usage Examples

```bash
# Basic usage with problem statement
/run-architecture-solution "We need to build a real-time notification system that handles 100,000 concurrent users with sub-second delivery, integrating with our existing PostgreSQL database."

# With custom output folder
/run-architecture-solution --output-folder=./arch-docs "Design a multi-tenant SaaS platform for project management with role-based access control and real-time collaboration."

# Complex enterprise problem
/run-architecture-solution "Build an event-driven order processing system that handles 10,000 orders per hour with guaranteed delivery and audit trail. Must integrate with legacy ERP system via SOAP. Budget: $3,000/month infrastructure."
```

**Output Structure** (with `--output-folder`):
```
<output-folder>/
├── solution-orchestrator/
│   ├── SOLUTION-MANIFEST.md
│   └── SOLUTION-README-2025-01-13-14:30:00.md
├── problem-analyst/
│   └── problem-analysis-2025-01-13-14:30:00.md
├── requirements-extractor/
│   └── requirements-specification-2025-01-13-14:31:00.md
├── solution-architect/
│   └── architecture-solution-2025-01-13-14:32:00.md
├── cost-evaluator/
│   └── cost-evaluation-2025-01-13-14:33:00.md
└── tech-stack-advisor/
    └── tech-stack-report-2025-01-13-14:33:01.md
```

## Architecture & Key Concepts

### Coordinator-Led Multi-Agent Pattern

**Claude Code (YOU) = Master Coordinator**:
- Sequences phases and manages parallelism
- Invokes each agent with separate `Task()` calls
- Orchestrator NEVER spawns sub-agents
- All communication flows through coordinator

**Data Flow**:
```
Problem Statement
      │
      ▼
[Problem Analyst] ──▶ Problem Analysis Report
      │
      ▼
[Requirements Extractor] ──▶ Requirements Specification
      │
      ▼
[Solution Architect] ──▶ Architecture Solution Report
      │
      ├───────────────────┐
      ▼                   ▼
[Cost Evaluator]    [Tech Stack Advisor]
      │                   │
      ▼                   ▼
Cost Evaluation     Technology Stack Report
      │                   │
      └─────────┬─────────┘
                ▼
        [Orchestrator]
                │
                ▼
        SOLUTION-README
```

### Context Engineering

Each agent receives **only the inputs it needs**, not the full conversation history:

| Agent | Receives | Produces |
|-------|----------|----------|
| problem-analyst | Problem statement | Problem Analysis |
| requirements-extractor | Problem Analysis | Requirements Spec |
| solution-architect | Problem Analysis + Requirements | Architecture Solution |
| cost-evaluator | Architecture Solution | Cost Evaluation |
| tech-stack-advisor | Architecture Solution + Requirements | Tech Stack Report |

This ensures:
- Efficient use of context windows
- Each agent focuses on its specific task
- Clear data dependencies between phases

### Solution Philosophy

All solutions MUST prioritize (in order):

1. **Elegance** - Clean, well-structured architectures
2. **Simplicity** - Minimal moving parts, easy to understand
3. **Performance** - Meeting NFRs without over-provisioning
4. **Low Cost** - Optimal use of resources and budget

**Design Principles**:
- Design for the 80% case, document edge cases
- Avoid over-engineering for hypothetical requirements
- Prefer proven technologies over cutting-edge
- Consider team skills and organizational maturity
- Provide evolution paths for future growth

### Critical Constraints

1. **Strict Agent Separation**:
   - Each agent invoked with separate `Task()` call
   - Orchestrator NEVER spawns sub-agents
   - Claude Code coordinates sequences and parallelism

2. **Path Policy**:
   - ALL paths are absolute (rooted at `/`)
   - NEVER write outside designated locations
   - NEVER create ad-hoc folders like `reports/` or `output/`
   - Follow exact agent specifications

3. **Phase Coverage**:
   - MUST complete ALL phases
   - Coordinator verifies coverage before finalization
   - Re-run missing phases if needed

4. **Solution Quality**:
   - Solutions must be pragmatic for enterprise use
   - Cost evaluation is mandatory
   - No over-engineering allowed
   - Avoid "enterprise" solutions when simpler options work

5. **Evidence-Based Analysis**:
   - Use real-world pricing data
   - Cite specific metrics and benchmarks
   - Avoid vague language ("probably", "should be fine")
   - Document all assumptions

6. **No Duplication**:
   - Orchestrator validates before registration
   - NEVER duplicate reports with different names/timestamps
   - If changes needed: edit existing report

### SOLUTION-MANIFEST.md Template

```markdown
# SOLUTION-MANIFEST — <Problem Name>
Generated on: YYYY-MM-DD-HH:MM:SS
Orchestrator Path: /docs/agents/solution-orchestrator

## Tracked Reports
- Problem Analysis: /docs/agents/problem-analyst/problem-analysis-2025-01-13-14:30:00.md
- Requirements Specification: /docs/agents/requirements-extractor/requirements-specification-2025-01-13-14:31:00.md
- Architecture Solution: /docs/agents/solution-architect/architecture-solution-2025-01-13-14:32:00.md
- Cost Evaluation: /docs/agents/cost-evaluator/cost-evaluation-2025-01-13-14:33:00.md
- Technology Stack: /docs/agents/tech-stack-advisor/tech-stack-report-2025-01-13-14:33:01.md

## Phase Status
| Phase | Agent | Status | Timestamp |
|-------|-------|--------|-----------|
| 1. Problem Analysis | problem-analyst | completed | 2025-01-13-14:30:00 |
| 2. Requirements | requirements-extractor | completed | 2025-01-13-14:31:00 |
| 3. Architecture | solution-architect | completed | 2025-01-13-14:32:00 |
| 4. Cost Evaluation | cost-evaluator | completed | 2025-01-13-14:33:00 |
| 5. Tech Stack | tech-stack-advisor | completed | 2025-01-13-14:33:01 |

## Problem Information
- Problem statement: <summary>
- Output folder: <path>
- Constraints: <key constraints>
```

## Best Practices

### For Problem Statements

Provide clear, specific problem statements including:
- Business context and goals
- Scale requirements (users, transactions, data volume)
- Integration requirements (existing systems)
- Budget constraints
- Timeline considerations
- Known technical constraints

### For Solution Evaluation

When reviewing outputs, verify:
- All requirements are addressed
- Cost estimates use real-world pricing
- Solutions are appropriately simple
- Trade-offs are clearly documented
- Technology choices are justified

### For Workflow Execution

1. **Maximize Parallelism**:
   - Phase 5: Run cost-evaluator + tech-stack-advisor in parallel
   - Only synchronize when data dependencies exist

2. **Coverage Verification**:
   - Check all 5 phases complete before finalization
   - Verify all reports exist and paths are valid

3. **MANIFEST Discipline**:
   - Update after EACH agent completes
   - Validate paths exist before registration
   - Check for duplicates

## Negative Instructions

**NEVER**:
- Modify existing codebases (no PRs, refactors, config changes)
- Propose microservices for simple problems
- Recommend Kubernetes for single-instance apps
- Over-engineer for hypothetical requirements
- Use vague language ("probably safe", "seems OK")
- Include emojis or stylized characters
- Provide time estimates
- Create agent folders in repository root
- Create unauthorized files/folders (`reports/`, `output/`, `tmp/`)
- Duplicate reports (edit existing instead)
- Recommend solutions without cost analysis

**ALWAYS**:
- Follow agent specifications exactly
- Use absolute paths rooted at `/`
- Validate all phases complete
- Update `SOLUTION-MANIFEST.md` after each agent
- Verify paths before finalizing
- Prioritize simplicity over complexity
- Consider cost implications
- Provide evidence-based recommendations

## Version Compatibility

- **Claude Code**: Latest version with agent system support
- **Agent Specs**: Markdown format following YAML frontmatter conventions

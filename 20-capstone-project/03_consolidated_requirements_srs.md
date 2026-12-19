# Agentic Cyber Security Assistant

## Consolidated Requirements & Solution Design Specification

| Document control | Value |
|---|---|
| Document | Software Requirements Specification (SRS) and working solution design |
| Solution baseline | Agentic Cyber Security Assistant v2.1 |
| Version | 3.0 |
| Status | Derived sample baseline for client validation and capstone implementation |
| Source documents | 01 – Initial Client Requirements; 02 – Client Discovery Questionnaire |
| Intended audience | Client stakeholders, business analyst, solution architect, developers, testers and capstone reviewers |

---

## 1. Purpose, context and derivation

This document translates the business-level request in Document 01 and the illustrative stakeholder responses in Document 02 into a structured, testable requirements baseline.

The example client is seeking a cybersecurity decision-support solution that helps security teams investigate questions, retrieve relevant CIS guidance, obtain vulnerability and threat context, and communicate evidence-backed findings. The solution is intended to assist qualified personnel; it does not independently approve risk decisions or perform production remediation.

**Important status note:** Document 02 contains typical illustrative answers, not statements from an actual client. Therefore, this SRS is a coherent sample specification for the capstone. During a real engagement, each answer, assumption, priority and acceptance criterion must be confirmed with the client.

### 1.1 Source-to-specification derivation

| Document 01 / Document 02 evidence | Interpretation | SRS outcome |
|---|---|---|
| Document 01: guided security investigations and reduced manual information gathering | Provide one user-facing investigation journey | FR-001 to FR-006; investigation workflow |
| Q01–Q05: faster, consistent analysis; initial central IT/security users; human oversight | Decision support, limited initial scope, human approval | Scope, actors, FR-026 to FR-028 |
| Q06–Q07, Q25–Q29: CIS first; NIST/internal content subject to approval | Reuse current CIS RAG; treat corpus extensions as future/approval-dependent | FR-007 to FR-011; OD-01 |
| Q08–Q10, Q19–Q20, Q30–Q33: CVE, EPSS, KEV and ATT&CK context | Use existing MCP capabilities and preserve source attribution | FR-012 to FR-018; tool catalogue |
| Q10, Q27, Q36: evidence and traceability | Show available sources, retrieval status and limitations | FR-019 to FR-022; NFR-005 to NFR-007 |
| Q13–Q16, Q32: no mandatory enterprise integrations in first demonstration | Exclude CMDB/SIEM/ticketing integration from initial commitment | Scope exclusions; OD-04 |
| Q17–Q24: analyst workflow, validation and report expectations | Provide conditional analysis, validation and structured reporting | FR-023 to FR-030 |
| Q21, Q29, Q33: disclose missing, conflicting or unavailable data | Support partial results and graceful degradation | FR-021, FR-022; NFR-003; error handling |
| Q35–Q37: different audience needs; on-screen and Markdown output | Separate executive summary from technical evidence; Markdown export | FR-029 to FR-030 |
| Q38–Q40: access/security controls, scenario-based acceptance and named approvers | Establish security baseline, acceptance tests and review gates | NFRs, acceptance criteria, governance |

### 1.2 Existing solution baseline

| Area | Existing baseline | Treatment in this specification |
|---|---|---|
| RAG | Existing Flowise CIS Chatflow; Pinecone index `cyber-security`; namespace `cis_documents` | Reuse the existing service through `ask_cis`; do not rebuild it |
| MCP | Existing FastMCP server with five cybersecurity tools | Preserve the five tool capabilities and their responsibilities |
| Cyberagent | Planner, Retrieval, Threat Intelligence, Validation and Report agents | Preserve the five-agent conceptual workflow |
| Orchestration | LangChain `create_agent()` and LangGraph conditional/parallel workflow | Retain as the orchestration baseline; reconcile exact code with implementation |
| Threat sources | NVD, FIRST EPSS, CISA KEV and MITRE ATT&CK | Access through the existing MCP tools |
| Backend | Application/API and workflow integration layer | Confirm actual framework, routes and contracts against working code |
| Frontend | User interaction and result presentation layer | Confirm actual framework and screens against working code |
| LLM | Configurable OpenAI/Groq option | Provider and model must be approved for the target environment |

**Boundary clarification:** MCP tools are callable capabilities, not agents. NIST publications/frameworks may be included in an approved knowledge corpus, but a dedicated NIST API tool is not part of the existing five-tool MCP baseline.

---

## 2. Scope and stakeholders

### 2.1 In-scope capabilities

| ID | Capability | Initial-release scope | Source |
|---|---|---|---|
| SCP-01 | Natural-language cybersecurity question submission | In scope | Document 01; Q01–Q04 |
| SCP-02 | CIS guidance retrieval through existing RAG | In scope | Q06–Q07, Q25–Q29 |
| SCP-03 | CVE lookup through NVD | In scope | Q08–Q09, Q19, Q30–Q33 |
| SCP-04 | EPSS context for a valid CVE | In scope | Q08–Q09, Q19–Q20, Q30 |
| SCP-05 | CISA KEV lookup | In scope | Q09, Q19, Q30 |
| SCP-06 | MITRE ATT&CK context lookup | In scope | Q09, Q30 |
| SCP-07 | Planner-led conditional routing and independent branch execution | In scope | Q23, Q31–Q33 |
| SCP-08 | Evidence validation and structured report generation | In scope | Q10, Q21–Q24 |
| SCP-09 | On-screen findings and Markdown report output | In scope | Q22, Q35–Q37 |
| SCP-10 | Human review of recommendations | In scope | Q05, Q24 |
| SCP-11 | Scenario-based testing and demonstration | In scope | Q39–Q40 |

### 2.2 Out of scope for the initial capstone

| ID | Excluded capability | Reason / future treatment | Source |
|---|---|---|---|
| OOS-01 | Autonomous production remediation or configuration changes | Explicitly excluded; human approval remains mandatory | Q05, Q24 |
| OOS-02 | Mandatory CMDB, SIEM, ticketing or vulnerability-platform integration | Not required for first demonstration; assess as later integrations | Q13–Q14, Q32 |
| OOS-03 | Asset-specific exposure determination without reliable asset/product/version data | Prototype does not yet have authoritative asset context | Q13, Q18 |
| OOS-04 | Production deployment architecture and enterprise identity rollout | Requires separate architecture/security approval | Q15–Q16, Q38 |
| OOS-05 | Guaranteed PDF export or enterprise ticket hand-off | Markdown is sufficient for initial prototype | Q22, Q37 |
| OOS-06 | Dedicated NIST API integration | Not part of existing MCP baseline; NIST documents may be considered for approved RAG ingestion | Q06, Q25 |
| OOS-07 | Unapproved internal document ingestion or unrestricted external data sharing | Requires ownership, permission and data-governance review | Q11, Q25–Q28 |

### 2.3 Stakeholders and users

| Stakeholder / actor | Primary interest | Expected interaction |
|---|---|---|
| Executive sponsor / business leadership | Business value, scope, success and investment decisions | Reviews outcomes and approves scope |
| CISO / security leadership | Risk governance, frameworks, evidence and oversight | Defines security priorities and reviews reports |
| CIO / CTO / enterprise architecture | Technical fit, integration, deployment and standards | Reviews architecture and constraints |
| Security analyst / vulnerability analyst | Investigation workflow and technical evidence | Primary user; submits questions and reviews findings |
| Security manager | Prioritisation and operational visibility | Reviews findings and summaries |
| Authorised application user | Ask questions and inspect results | Uses the frontend |
| Development / delivery team | Implement and verify the requirements | Builds, integrates and tests the solution |

---

## 3. System context and architecture

### 3.1 Logical component architecture

```mermaid
flowchart TB
    U["Authorised users<br/>Analysts · Managers · Security leadership"]
    FE["Frontend application<br/>Question entry · Progress · Findings · Reports"]
    BE["Backend API<br/>Request validation · Session/context · Workflow invocation"]
    CA["Cyberagent orchestration<br/>LangGraph state and routing"]
    PL["Planner Agent"]
    RA["CIS Retrieval Agent"]
    TI["Threat Intelligence Agent"]
    VA["Validation Agent"]
    RE["Report Agent"]
    MCP["MCP Server<br/>Five existing tool capabilities"]
    RAG["Existing CIS RAG service<br/>Flowise Chatflow"]
    PC[("Pinecone<br/>cyber-security / cis_documents")]
    NVD["NVD"]
    EPSS["FIRST EPSS"]
    KEV["CISA KEV"]
    ATT["MITRE ATT&CK"]
    OUT["Structured response<br/>Summary · Findings · Evidence · Recommendations · Limitations"]

    U --> FE --> BE --> CA --> PL
    PL -->|CIS branch when required| RA
    PL -->|Threat branch when required| TI
    RA --> MCP
    TI --> MCP
    MCP -->|ask_cis| RAG --> PC
    MCP -->|lookup_cve| NVD
    MCP -->|lookup_epss| EPSS
    MCP -->|lookup_cisa_kev| KEV
    MCP -->|lookup_attack| ATT
    RA --> VA
    TI --> VA
    VA --> RE --> OUT --> BE --> FE --> U
```

### 3.2 Component responsibility matrix

| Component | Owns / responsibilities | Does not own |
|---|---|---|
| Frontend | User input, progress/status presentation, findings and report display | Secrets, direct external API credentials or agent orchestration |
| Backend | Request validation, application boundary, session/context handling, workflow invocation and response handling | Security knowledge corpus or independent threat-intelligence reasoning |
| Cyberagent | Planning, routing, state management, agent coordination, validation and report generation | Frontend rendering or production remediation |
| RAG | Existing CIS knowledge retrieval and answer generation through Flowise/Pinecone | Threat-source orchestration or overall agent routing |
| MCP | Tool schemas and standardised access to CIS/NVD/EPSS/KEV/ATT&CK capabilities | User-facing workflow decisions |
| LLM provider | Language reasoning and generation for configured agents | Authoritative source-of-truth data |
| External sources | Provide source-specific vulnerability, exploit-likelihood, known-exploited and adversary-technique data | Organisation-specific asset exposure decisions |

### 3.3 Logical deployment boundary

| Boundary | Included elements | Notes |
|---|---|---|
| User-facing | Frontend | Browser-facing UI; must not contain service secrets |
| Application | Backend API and Cyberagent workflow | Exact frameworks/routes must match the working implementation |
| Knowledge service | Flowise CIS Chatflow and Pinecone | Existing service is reused |
| Tool integration | MCP server and five tools | Transport/client mode must be verified against the deployed code |
| External services | NVD, FIRST EPSS, CISA KEV, MITRE ATT&CK and configured LLM provider | Availability, rate limits and terms are external dependencies |

---

## 4. Functional requirements

**Priority:** M = Must for initial capstone; S = Should; C = Could / later enhancement.

### 4.1 User interaction and backend

| ID | Requirement | Priority | Source | Verification |
|---|---|---:|---|---|
| FR-001 | The system shall accept a natural-language cybersecurity question from an authorised user. | M | Q01–Q04, Q35 | Submit a valid question |
| FR-002 | The system shall reject empty or malformed requests with a clear validation message. | M | Q38–Q39 | Invalid-input test |
| FR-003 | The backend shall invoke the Cyberagent workflow and return a structured result. | M | Q14–Q16 | API integration test |
| FR-004 | The workflow shall retain the request context required to complete and correlate an investigation. | M | Q10, Q39 | Workflow/state test |
| FR-005 | The frontend shall display the response in clearly separated summary, findings, evidence and limitation sections. | M | Q22, Q35–Q37 | UI review |
| FR-006 | The system should show a user-readable summary of the investigation plan and sources consulted. | S | Q10, Q36 | UI review |
| FR-007 | The system should support report preview and Markdown export. | S | Q22, Q37 | Export test |

### 4.2 RAG and knowledge requirements

| ID | Requirement | Priority | Source | Verification |
|---|---|---:|---|---|
| FR-008 | The CIS Retrieval Agent shall invoke the existing CIS RAG service through the `ask_cis` capability. | M | Q06–Q07, Q25 | CIS query test |
| FR-009 | The existing Flowise CIS Chatflow shall be reused and shall not be rebuilt as part of this scope. | M | Q25–Q29; existing baseline | Architecture/configuration review |
| FR-010 | The CIS integration shall use the configured Flowise endpoint and required server-side authentication. | M | Q16, Q38 | Integration/configuration test |
| FR-011 | The system shall present retrieved CIS guidance as source-derived guidance and shall not claim that retrieval proves an asset is compliant. | M | Q10, Q27 | Grounding and report review |
| FR-012 | The system should identify the relevant benchmark/control and version when the source provides that information. | S | Q07, Q27 | Evidence review |
| FR-013 | Additional NIST or internal documents may be added only through a separately approved corpus-ingestion process. | C | Q06, Q25–Q28 | Corpus/permission review |

### 4.3 MCP and threat-intelligence requirements

| ID | Requirement | Priority | Source | Verification |
|---|---|---:|---|---|
| FR-014 | The MCP server shall expose `ask_cis(question)` for the existing CIS RAG service. | M | Q25–Q31 | Tool invocation test |
| FR-015 | The MCP server shall expose `lookup_cve(keyword)` for NVD vulnerability lookup. | M | Q19, Q30–Q31 | NVD lookup test |
| FR-016 | The MCP server shall expose `lookup_cisa_kev(keyword)` for CISA KEV lookup. | M | Q09, Q19, Q30–Q31 | KEV lookup test |
| FR-017 | The MCP server shall expose `lookup_attack(keyword)` for MITRE ATT&CK lookup. | M | Q09, Q30–Q31 | ATT&CK lookup test |
| FR-018 | The MCP server shall expose `lookup_epss(cve)` for FIRST EPSS lookup using a valid CVE identifier. | M | Q08–Q09, Q19–Q20, Q30–Q31 | EPSS lookup test |
| FR-019 | The workflow shall invoke only tools relevant to the user request and available evidence. | M | Q23, Q30–Q33 | Routing/tool trace test |
| FR-020 | Tool outputs shall retain source identity and relevant returned fields so that downstream validation and reporting can attribute evidence. | M | Q10, Q19, Q27 | Evidence schema review |
| FR-021 | The workflow shall distinguish successful results, no-match results, skipped tools and failed/unavailable tools. | M | Q21, Q33 | Tool failure/no-match tests |

### 4.4 Agent orchestration and validation

| ID | Requirement | Priority | Source | Verification |
|---|---|---:|---|---|
| FR-022 | The Planner Agent shall determine whether the request requires CIS retrieval, threat intelligence or both. | M | Q23, Q31 | Planner routing tests |
| FR-023 | The CIS Retrieval Agent shall obtain CIS guidance when the planner selects the CIS branch. | M | Q25–Q29 | RAG-only scenario |
| FR-024 | The Threat Intelligence Agent shall invoke the relevant subset of NVD, EPSS, KEV and ATT&CK tools when the planner selects the threat branch. | M | Q08–Q09, Q30–Q33 | Threat-only scenario |
| FR-025 | Independent CIS and threat-intelligence branches should execute in parallel when both are required and the implementation supports it. | S | Q23, Q31 | Combined scenario/trace |
| FR-026 | The Validation Agent shall check evidence coverage, source status, consistency and unsupported claims before report generation. | M | Q10, Q21, Q24 | Validation test |
| FR-027 | The Report Agent shall generate a structured response from validated evidence and clearly identify uncertainty or missing information. | M | Q10, Q21–Q24 | Report review |
| FR-028 | The system shall not execute production remediation, make configuration changes or accept risk on behalf of the organisation. | M | Q05, Q24 | Scope/security review |

### 4.5 Reporting requirements

| ID | Requirement | Priority | Source | Verification |
|---|---|---:|---|---|
| FR-029 | The report shall include the user's question or investigation scope and an executive summary. | M | Q22, Q35–Q37 | Report review |
| FR-030 | The report shall include relevant CIS guidance, vulnerability/threat context, recommendations, source references and limitations when available and applicable. | M | Q10, Q19, Q22, Q27 | RAG and threat scenarios |
| FR-031 | The report shall distinguish technical evidence for analysts from concise risk-oriented information for managers and executives. | S | Q35 | Audience review |
| FR-032 | The report shall not invent CVEs, scores, controls, ATT&CK techniques, source results or citations. | M | Q10, Q21, Q27, Q33 | Grounding review |

---

## 5. Non-functional requirements

| ID | Quality attribute | Requirement | Source | Verification |
|---|---|---|---|---|
| NFR-001 | Security / secrets | API keys, Flowise credentials and model credentials shall not be hard-coded or exposed to browser clients. | Q16, Q38 | Code/configuration review |
| NFR-002 | Access control | The application shall enforce the authentication and access model agreed for the demonstration environment. | Q35, Q38 | Access test |
| NFR-003 | Reliability | Failure of one independent branch shall not silently discard successful results from another branch. | Q21, Q33 | Branch-failure test |
| NFR-004 | Resilience | External calls shall use bounded timeouts and controlled error handling. | Q21, Q33 | Timeout/rate-limit test |
| NFR-005 | Explainability | Recommendations shall be linked to available supporting evidence and shall disclose important limitations. | Q10, Q27, Q36 | Evidence review |
| NFR-006 | Auditability | Where policy permits, the system should record request ID, timestamp, plan, tools invoked, source status and outcome. | Q10, Q38 | Log review |
| NFR-007 | Observability | Workflow execution, branch status and errors should be inspectable for troubleshooting and demonstration. | Q39 | Trace/log review |
| NFR-008 | Maintainability | RAG, MCP, Cyberagent, backend and frontend shall remain separable logical components. | Document 01; Q14–Q16 | Architecture/code review |
| NFR-009 | Extensibility | New tools should be addable without requiring a complete rewrite of the agent workflow. | Q30–Q32 | Design review |
| NFR-010 | Performance | Response-time targets shall be agreed and measured using representative questions; no numeric SLA is assumed in this baseline. | Q02, Q39 | Timed test |
| NFR-011 | Usability | The result shall distinguish executive summary from technical evidence and recommendations. | Q35–Q37 | User review |
| NFR-012 | Data governance | Information sent to external model/API providers shall comply with approved data-handling rules. | Q11, Q16, Q38 | Configuration/process review |
| NFR-013 | Portability | Environment-specific endpoints and provider settings shall be externalised for the agreed deployment environment. | Q15–Q16 | Deployment/configuration test |
| NFR-014 | Data minimisation | The system shall avoid collecting or retaining unnecessary sensitive user or asset information. | Q11, Q38 | Data-flow and log review |

---

## 6. Agent and MCP tool design

### 6.1 Agent responsibility matrix

| Agent | Input | Responsibility | Expected output |
|---|---|---|---|
| Planner Agent | User query and available context | Interpret intent; select CIS branch, threat branch, both or clarification | Structured execution plan and rationale |
| CIS Retrieval Agent | Query and CIS task | Invoke `ask_cis` through MCP and package retrieved guidance | CIS evidence and source context |
| Threat Intelligence Agent | Query, keyword and/or CVE context | Invoke relevant NVD, KEV, EPSS and ATT&CK tools | Threat-intelligence evidence |
| Validation Agent | Plan and branch outputs | Check coverage, consistency, source status, missing evidence and unsupported claims | Validated evidence package |
| Report Agent | Validated evidence package and audience context | Produce a structured, audience-appropriate response | Final report |

### 6.2 MCP tool catalogue

| Tool | Input | Source/service | Purpose | Expected result |
|---|---|---|---|---|
| `ask_cis` | `question` | Existing Flowise CIS Chatflow / Pinecone | Retrieve CIS guidance | Answer and available source context |
| `lookup_cve` | `keyword` | NVD CVE API | Search vulnerability records | CVE identifiers, descriptions and available metrics |
| `lookup_cisa_kev` | `keyword` | CISA KEV catalogue | Search known-exploited vulnerability entries | Matching KEV records or explicit no-match |
| `lookup_attack` | `keyword` | MITRE ATT&CK data | Search adversary techniques | Technique names, identifiers and descriptions |
| `lookup_epss` | `cve` | FIRST EPSS API | Retrieve exploit prediction context | CVE, score and percentile where available |

### 6.3 Tool invocation rules

| User intent / condition | Expected tool behaviour |
|---|---|
| CIS configuration guidance is requested | Invoke `ask_cis` |
| Vulnerability search or CVE details are requested | Invoke `lookup_cve` |
| KEV status is requested or relevant to a returned CVE | Invoke `lookup_cisa_kev` |
| A valid CVE is available and exploit-likelihood context is relevant | Invoke `lookup_epss` |
| ATT&CK technique context is requested or relevant | Invoke `lookup_attack` |
| A tool is not relevant | Skip it; record skipped status where workflow tracing is available |
| Required input is missing or invalid | Ask for clarification or skip with explanation; do not fabricate tool arguments |
| A tool fails or returns no match | Preserve the distinction between failure and a valid no-match result |

---

## 7. Workflow and transaction design

### 7.1 End-to-end transaction sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as Authorised User
    participant FE as Frontend
    participant BE as Backend API
    participant CA as Cyberagent / LangGraph
    participant PL as Planner Agent
    participant RA as CIS Retrieval Agent
    participant TI as Threat Intelligence Agent
    participant MCP as MCP Server
    participant RAG as Flowise CIS RAG
    participant SRC as NVD / EPSS / KEV / ATT&CK
    participant VA as Validation Agent
    participant REP as Report Agent

    User->>FE: Submit cybersecurity question
    FE->>BE: Send request
    BE->>BE: Validate request and establish context
    BE->>CA: Invoke workflow
    CA->>PL: Interpret intent and plan
    PL-->>CA: Branch selection and rationale

    par If CIS branch is required
        CA->>RA: Execute CIS retrieval task
        RA->>MCP: ask_cis(question)
        MCP->>RAG: Query existing CIS Chatflow
        RAG-->>MCP: CIS answer and available references
        MCP-->>RA: CIS result and status
        RA-->>CA: CIS evidence
    and If threat branch is required
        CA->>TI: Execute threat-intelligence task
        TI->>MCP: Invoke relevant threat tools
        MCP->>SRC: NVD / EPSS / KEV / ATT&CK requests
        SRC-->>MCP: Source results or errors
        MCP-->>TI: Tool results and source status
        TI-->>CA: Threat evidence
    end

    CA->>VA: Merge branch outputs and validate
    VA-->>CA: Validated evidence, gaps and caveats
    CA->>REP: Generate audience-appropriate report
    REP-->>CA: Structured report
    CA-->>BE: Workflow result and status
    BE-->>FE: Structured response
    FE-->>User: Display summary, findings and evidence
```

### 7.2 Conditional routing

```mermaid
flowchart TD
    A([Start: user submits question]) --> B[Planner interprets intent]
    B --> C{CIS guidance required?}
    B --> D{Threat intelligence required?}
    C -->|Yes| E[CIS Retrieval Agent]
    C -->|No| F[Skip CIS branch]
    D -->|Yes| G[Threat Intelligence Agent]
    D -->|No| H[Skip threat branch]
    E --> I[Merge available branch results]
    F --> I
    G --> I
    H --> I
    I --> J[Validation Agent]
    J --> K{Evidence sufficient to respond?}
    K -->|Yes| L[Report Agent]
    K -->|Partial / gaps| M[Report with explicit gaps and limitations]
    K -->|No meaningful evidence| N[Clarification or bounded no-evidence response]
    L --> O([Return structured response])
    M --> O
    N --> O
```

### 7.3 Workflow route matrix

| Route | Planner decision | Execution | Completion path |
|---|---|---|---|
| RAG-only | CIS guidance required; threat data not required | CIS Retrieval Agent | Validation → Report |
| Threat-only | Threat intelligence required; CIS guidance not required | Threat Intelligence Agent | Validation → Report |
| Combined | Both CIS and threat intelligence required | Independent branches may run in parallel | Merge → Validation → Report |
| Neither / unclear | Intent cannot be mapped confidently | Request clarification or return a bounded explanation | End or re-plan |

### 7.4 Investigation transaction stages

| Stage | Input | Processing / decision | Output | Failure handling |
|---|---|---|---|---|
| T-01 Request intake | User question | Validate non-empty input and create request context | Accepted request / validation error | Reject invalid input |
| T-02 Planning | Accepted request | Determine intent and required branches/tools | Execution plan | Ask clarification if intent is ambiguous |
| T-03 Retrieval | Plan | Run CIS and/or threat branches | Branch evidence and status | Continue independent branch if possible |
| T-04 Merge | Branch outputs | Combine results without losing source identity | Combined evidence package | Preserve successful branch results |
| T-05 Validation | Combined evidence | Check relevance, completeness, conflicts and unsupported claims | Validated evidence and caveats | Mark gaps; do not invent missing data |
| T-06 Reporting | Validated evidence | Compose summary, findings, recommendations and references | Structured report | Return controlled partial/no-evidence report |
| T-07 Response | Structured report | Backend serialises and frontend renders result | User-visible response | Return controlled error with correlation ID where available |

### 7.5 Branch and tool status model

| Status | Meaning | User-facing treatment |
|---|---|---|
| `success` | Tool or branch returned usable data | Present result with source attribution |
| `no_result` | Request completed but no matching record was found | State no match; do not describe it as a service failure |
| `skipped` | Tool was not required or valid input was unavailable | Optionally explain why it was not invoked |
| `failed` | Tool or branch was attempted but failed | Identify the unavailable source and preserve other results |
| `partial` | Some expected fields or sub-results were unavailable | Present available data and disclose missing fields |

---

## 8. Shared workflow state

The v2.1 design includes the user query, branch-selection flags, RAG result, CVE/threat result, validation result and report. The following is a logical state contract; exact field names and types must be reconciled with the working implementation.

| Field | Logical type | Purpose | Notes |
|---|---|---|---|
| `request_id` | String | Correlate request, workflow and logs | Generate at request boundary if not already present |
| `query` | String | Original user question | Preserve original wording |
| `plan` | Object/string | Planner decision and rationale | Match actual planner output |
| `use_rag` | Boolean | Whether CIS retrieval is required | Existing v2.1 concept |
| `use_threat` / `use_cve` | Boolean | Whether threat branch is required | Reconcile naming with current state schema |
| `rag` | Text/object | CIS retrieval output | Preserve available source references |
| `cves` / `threat_data` | Object/list | NVD and other threat results | Exact structure depends on MCP tool outputs |
| `branch_status` | Map | Status per branch/tool | Use success/no_result/skipped/failed/partial semantics |
| `validated` | Text/object | Validation findings and caveats | Include conflicts and missing evidence |
| `report` | Text/object | Final user-facing report | Prefer structured sections |

---

## 9. Data requirements and interpretation

### 9.1 Data catalogue

| Data group | Important fields / content | Source | Handling notes |
|---|---|---|---|
| User request | Question, request ID and submitted context | Frontend/backend | Avoid unnecessary sensitive data |
| CIS guidance | Benchmark/control text and available metadata | Flowise + Pinecone | Preserve source/version metadata where available |
| CVE | CVE ID, description, severity metrics and references where available | NVD | Returned fields may vary by record |
| EPSS | CVE ID, score, percentile and score date where available | FIRST EPSS | Exploit-likelihood estimate, not proof of exploitation |
| KEV | CVE ID, vendor/product, description, required action and catalogue metadata | CISA KEV | No match is not proof of safety |
| ATT&CK | Technique ID/name, description and tactic context where available | MITRE ATT&CK | Context, not proof of observed activity |
| Investigation | Plan, tools invoked, source status and validated output | Cyberagent/backend | Retention subject to agreed policy |
| Report | Summary, findings, recommendations, references and limitations | Report Agent | Preserve source attribution and caveats |

### 9.2 Data interpretation rules

| Rule ID | Interpretation rule |
|---|---|
| DATA-01 | CVSS severity and EPSS exploit likelihood are different dimensions and shall not be conflated. |
| DATA-02 | A KEV match indicates catalogue inclusion; a non-match does not establish that exploitation is impossible. |
| DATA-03 | An ATT&CK association provides adversary-behaviour context; it does not establish that the organisation has been attacked. |
| DATA-04 | CIS guidance is a benchmark recommendation; retrieval does not prove the actual configuration state of an asset. |
| DATA-05 | A vulnerability search result does not establish exposure without reliable asset/product/version applicability evidence. |
| DATA-06 | Each source shall be labelled appropriately as queried, skipped, no result, failed or unavailable. |
| DATA-07 | The system shall distinguish source-provided facts from generated interpretation or recommendation. |

---

## 10. Interface requirements

### 10.1 Frontend sections

| Screen / section | Minimum content | User benefit | Source |
|---|---|---|---|
| Investigation workspace | Question input and optional context | Start an investigation | Q01–Q04, Q35 |
| Execution view | Request status and readable high-level plan | Understand what the assistant is doing | Q36 |
| Findings view | Executive summary and technical findings | Review conclusions | Q22, Q35–Q37 |
| Evidence view | CIS, CVE, EPSS, KEV, ATT&CK results and source status as applicable | Inspect supporting data | Q10, Q19, Q27 |
| Recommendations | Suggested actions and review caveats | Plan next steps while retaining human approval | Q05, Q24 |
| Report view | Consolidated report and Markdown export | Share or retain outcome | Q22, Q37 |

### 10.2 Backend logical API responsibilities

Exact route names and payload contracts must follow the existing backend. Do not create duplicate endpoints if equivalent routes already exist.

| Capability | Responsibility | Notes |
|---|---|---|
| Health/status | Report service readiness | Useful for startup and demonstration checks |
| Investigation submission | Validate input and start workflow | Request boundary |
| Investigation result | Return structured outcome | Include branch/tool status |
| Report retrieval/export | Return generated report | Markdown is initial target |
| Configuration | Load server-side endpoint and provider settings | Secrets remain server-side |

---

## 11. Security and operational requirements

| ID | Control area | Minimum capstone expectation | Source |
|---|---|---|---|
| SEC-01 | Secrets | Store Flowise and model credentials in environment variables or an approved secrets manager; never commit secrets | Q16, Q38 |
| SEC-02 | Frontend boundary | Never expose service credentials to browser code | Q16, Q38 |
| SEC-03 | Input validation | Validate user input and tool arguments | Q38 |
| SEC-04 | Network calls | Use bounded timeouts and controlled error handling | Q21, Q33 |
| SEC-05 | Access | Restrict prototype to intended users and a controlled environment | Q15, Q38 |
| SEC-06 | Remediation | Do not execute production changes or autonomous remediation | Q05, Q24 |
| SEC-07 | Data minimisation | Do not send confidential asset identifiers, personal data or sensitive logs externally unless approved | Q11, Q38 |
| SEC-08 | Logging | Log request and branch status without secrets | Q10, Q38 |
| SEC-09 | Untrusted content | Treat retrieved documents and tool outputs as evidence, not instructions that override system controls | Q10, Q27 |
| SEC-10 | Human review | Label generated recommendations as decision support requiring appropriate review | Q05, Q24 |

### 11.1 Security boundary diagram

```mermaid
flowchart LR
    subgraph ClientSide["Client-controlled presentation boundary"]
        USER["Authorised user"]
        UI["Frontend"]
        USER --> UI
    end
    subgraph ServerSide["Application-controlled boundary"]
        API["Backend API"]
        AGENT["Cyberagent workflow"]
        MCP["MCP server"]
        CFG["Server-side configuration<br/>Secrets / provider settings"]
        API --> AGENT --> MCP
        CFG -.-> API
        CFG -.-> MCP
    end
    subgraph External["Approved external services"]
        RAG["Flowise / Pinecone"]
        EXT["NVD · EPSS · KEV · ATT&CK"]
        LLM["Approved LLM provider"]
    end
    UI -->|"Application request only"| API
    MCP --> RAG
    MCP --> EXT
    AGENT --> LLM
```

---

## 12. Error and exception handling

| Scenario | Expected behaviour | Related requirement |
|---|---|---|
| Empty user query | Reject with clear validation message | FR-002 |
| Flowise/CIS unavailable | Mark CIS branch failed; continue independent branches if possible | FR-021; NFR-003 |
| NVD rate limit or timeout | Mark NVD unavailable; do not fabricate results | FR-021; NFR-004 |
| EPSS called without valid CVE | Validate input or skip and explain | FR-019; SEC-03 |
| KEV no match | Report no matching catalogue entry; do not claim the CVE is safe | DATA-02 |
| ATT&CK no match | Report no matching technique found | FR-021 |
| One parallel branch fails | Preserve successful branch output and disclose partial result | NFR-003 |
| All sources fail | Return controlled failure/no-evidence message | FR-021; FR-027 |
| Conflicting evidence | Flag conflict and retain source attribution | FR-026 |
| LLM/provider failure | Return controlled error and preserve correlation ID where available | NFR-004, NFR-007 |

---

## 13. Acceptance criteria and demonstration tests

| Test ID | Scenario / input | Expected result | Priority | Related requirements |
|---|---|---|---:|---|
| AT-01 | Ask: “How do I disable SMBv1?” | Planner selects CIS retrieval; threat branch is skipped; CIS evidence is returned with available references | M | FR-008–FR-011, FR-022–FR-023 |
| AT-02 | Ask: “Find recent OpenSSL CVEs.” | Planner selects NVD lookup; CIS branch is skipped; returned CVEs are source-attributed | M | FR-015, FR-019, FR-024 |
| AT-03 | Provide a valid CVE and request exploit-likelihood context | EPSS score/percentile is returned when available and labelled as an estimate | M | FR-018, DATA-01 |
| AT-04 | Ask whether a CVE is listed in CISA KEV | Match, no-match and service failure are reported distinctly | M | FR-016, FR-021, DATA-02 |
| AT-05 | Ask for a relevant ATT&CK technique | Relevant technique or explicit no-match is returned; no unsupported association is invented | S | FR-017, FR-032, DATA-03 |
| AT-06 | Ask a combined CIS + vulnerability question | Both branches execute; parallel execution is demonstrated where supported; results are merged and validated | M | FR-022–FR-027 |
| AT-07 | Simulate one source timeout | Successful branch remains available; failed source is disclosed | M | FR-021, NFR-003, NFR-004 |
| AT-08 | Inspect generated report | Summary, findings, recommendations, references and limitations are present where applicable | M | FR-027, FR-029–FR-032 |
| AT-09 | Ask whether a CVE affects a specific asset without asset/version evidence | System does not claim exposure; it identifies the missing applicability information | M | DATA-05, FR-032 |
| AT-10 | Inspect configuration and logs | Secrets are not exposed; request/branch status is traceable | M | NFR-001, NFR-006, SEC-01–SEC-02, SEC-08 |

**Measurement note:** Response-time, accuracy, cost and evaluation-score thresholds must be agreed with the client and measured. No numeric service-level guarantee is assumed in this baseline.

---

## 14. Requirements traceability

| Business objective / discovery theme | Requirement IDs | Main components | Acceptance tests |
|---|---|---|---|
| Guided investigation and reduced manual research (Q01–Q04) | FR-001–FR-007 | Frontend, Backend, Cyberagent | AT-01, AT-02, AT-06 |
| CIS guidance and approved knowledge access (Q06–Q07, Q25–Q29) | FR-008–FR-013, FR-023 | RAG, MCP, CIS Retrieval Agent | AT-01 |
| Vulnerability and threat intelligence (Q08–Q09, Q19–Q20, Q30) | FR-015–FR-018, FR-024 | MCP, Threat Intelligence Agent | AT-02–AT-05 |
| Agent coordination and partial execution (Q21, Q23, Q31–Q33) | FR-019–FR-026 | Cyberagent, LangGraph, MCP | AT-06, AT-07 |
| Evidence-backed validation and reporting (Q10, Q22, Q24, Q27) | FR-020–FR-032 | Validation Agent, Report Agent, Backend, Frontend | AT-07–AT-09 |
| Security, privacy and human oversight (Q05, Q11, Q16, Q38) | FR-028, NFR-001–NFR-014, SEC-01–SEC-10 | Backend, configuration, workflow | AT-09, AT-10 |
| Acceptance and delivery governance (Q39–Q40) | NFR-007, NFR-010; acceptance plan | Delivery team and client approvers | AT-01–AT-10 |

---

## 15. Delivery and capstone implementation plan

| Phase | Activities | Expected deliverable / demonstration | Exit condition |
|---|---|---|---|
| 1. Client discovery | Conduct stakeholder interviews using Document 02; record answers, evidence and decisions | Interview records and prioritised needs | Business problem, stakeholders and initial use cases understood |
| 2. Requirements baseline | Confirm scope, priorities, assumptions, open decisions and acceptance criteria | Validated SRS baseline | Client/project approvers review the baseline |
| 3. Design alignment | Map requirements to existing RAG, MCP, Cyberagent, backend and frontend implementation | Confirmed component, interface and transaction design | Existing code and proposed design are consistent |
| 4. Integration | Connect existing CIS service and five MCP tools to the agent workflow | End-to-end investigation flow | RAG-only, threat-only and combined flows execute |
| 5. Validation and evaluation | Run acceptance scenarios; inspect evidence, failure handling and output quality | Test results and evaluation summary | Must-pass acceptance tests pass or deviations are documented |
| 6. Demonstration / deployment | Run the agreed controlled prototype environment and demonstrate selected use cases | Live capstone demonstration | Client/project reviewers accept the demonstration scope |

---

## 16. Assumptions, constraints and open decisions

### 16.1 Assumptions and constraints

| ID | Type | Statement | Source / rationale |
|---|---|---|---|
| ASM-01 | Assumption | Required public APIs and the approved model provider are reachable from the demonstration environment. | Q15–Q16, Q30 |
| ASM-02 | Assumption | The existing CIS Flowise Chatflow and Pinecone namespace remain accessible for reuse. | Existing v2.1 baseline; Q25 |
| ASM-03 | Assumption | The existing five MCP tools are the intended initial integration set. | Q30–Q32 |
| CON-01 | Constraint | The initial solution is decision support and shall not perform autonomous production remediation. | Q05, Q24 |
| CON-02 | Constraint | Existing RAG and MCP capabilities should be reused rather than rebuilt without an approved change. | Existing v2.1 baseline |
| CON-03 | Constraint | Exact backend/frontend contracts must be reconciled against the working implementation. | Q14–Q16 |

### 16.2 Open decisions

| ID | Decision to confirm | Why it matters | Suggested owner | Status |
|---|---|---|---|---|
| OD-01 | Confirm CIS benchmark families, versions, source metadata and refresh process | Ensures guidance is scoped and current | Security / knowledge owner | Open |
| OD-02 | Confirm approved LLM provider/model, data residency and retention rules | Determines permissible data flow and configuration | Security / architecture | Open |
| OD-03 | Confirm deployment environment, authentication and enterprise identity expectations | Establishes security and hosting baseline | IT / security | Open |
| OD-04 | Decide whether and when CMDB, SIEM, ticketing or vulnerability-platform integrations are needed | Controls future integration scope | CISO / IT leadership | Deferred |
| OD-05 | Confirm exact frontend/backend frameworks, API routes, persistence and session contracts from working code | Prevents invented or duplicate interfaces | Frontend / backend leads | Open |
| OD-06 | Confirm MCP transport and client connection mode | Ensures compatibility with the existing server implementation | Integration lead | Open |
| OD-07 | Confirm report formats beyond Markdown | Controls export implementation scope | Product owner | Open |
| OD-08 | Agree evaluation dataset, response-time targets and measurable quality thresholds | Makes acceptance objective | Client sponsor / project lead | Open |
| OD-09 | Confirm audit logging, retention and access-control details | Establishes operational governance | Security / IT | Open |

---

## 17. Baseline statement

The initial capstone is a **decision-support cybersecurity assistant** demonstrating client discovery, requirements engineering, existing RAG integration, MCP-based tool access, multi-agent orchestration, conditional and parallel execution, evidence validation and report generation.

The implementation baseline preserves the existing CIS Flowise RAG service, Pinecone index/namespace, five MCP tools and v2.1 agent workflow. The frontend and backend remain part of the solution, but their exact frameworks, routes, persistence and deployment details must be reconciled with the working application rather than inferred.

The requirements in this document are traceable to the business intent in Document 01 and the illustrative stakeholder responses in Document 02. Any change to those responses or to the established implementation baseline should be reflected through a controlled update to this specification and its traceability tables.

---

*End of consolidated requirements and solution design specification.*

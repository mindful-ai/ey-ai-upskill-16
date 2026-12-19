# Agentic Cyber Security Assistant

## Client Engagement & Discovery Questionnaire

**Document:** Stakeholder discovery, illustrative response and requirement elicitation record  
**Question count:** 40 | **Version:** 2.0 | **Status:** Example engagement pack

---

## 1. Purpose and how to use this document

This questionnaire is intended to simulate a realistic client discovery engagement. It is organised by stakeholder level so that questions are asked of people who can provide the relevant business, security, technical or operational perspective.

Each question includes a **typical illustrative client answer**. These answers describe one plausible organisation for the purpose of this capstone. They are not facts about a real client and must be validated or replaced during an actual engagement.

The answers are deliberately specific enough to demonstrate how raw discussion becomes requirements in Document 03. Where an answer is uncertain, the uncertainty is retained as an assumption, constraint or open decision rather than silently treated as confirmed.

## 2. Discovery questions and illustrative client responses


### A. Executive sponsor and business leadership

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q01 | What business problem should the solution address first? | Business problem | We spend too much time collecting information from separate sources before we can make an informed assessment. We want a single guided investigation experience. |
| Q02 | Which outcomes matter most to the organisation? | Business value | Faster investigation, more consistent analysis, clearer reporting and less manual searching are the main benefits. We are not setting a quantified savings target yet. |
| Q03 | Which business units, locations or technology environments are in the initial scope? | Initial scope | For the first release, focus on the central IT and information-security teams and a representative set of enterprise technology questions. Broader business-unit rollout can follow. |
| Q04 | What would make the first release successful? | Success criteria | Users should be able to submit realistic security questions and receive relevant, understandable findings with traceable evidence and clear limitations. |
| Q05 | Which decisions must remain under human control? | Risk oversight | The system may analyse and recommend, but a qualified security professional must review and approve any operational action or risk acceptance. |

### B. CISO, security and risk leadership

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q06 | Which security frameworks, standards or internal policies guide your programme? | Governance frameworks | We use CIS guidance as a practical baseline and refer to NIST publications and internal security policies where applicable. |
| Q07 | Which CIS Benchmarks, technology families and versions should be prioritised? | Knowledge corpus | Start with the CIS benchmark content already available in the existing knowledge base. The exact technology families and versions will be confirmed during corpus review. |
| Q08 | How are vulnerabilities prioritised, and what matters beyond CVSS severity? | Risk prioritisation | CVSS is considered, but we also look at exploit likelihood, known exploitation, asset criticality, exposure and business impact. Asset-specific context is not yet integrated into the prototype. |
| Q09 | How are EPSS, CISA KEV and MITRE ATT&CK used today? | Threat intelligence | These sources are consulted manually when relevant. We want the assistant to retrieve their context and explain how it contributes to an investigation. |
| Q10 | What evidence and audit information should accompany a recommendation? | Evidence and audit | Show the source, identifier, retrieval time where available, relevant excerpt or result, and the reasoning that connects evidence to the recommendation. |
| Q11 | What restrictions apply to sending security information to external model or API providers? | Data governance | Do not send credentials, secrets or sensitive production data. Use approved providers and configuration; final data-handling and residency rules require security approval. |

### C. CIO, CTO and enterprise architecture

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q12 | Which technology domains are in the initial scope? | Technology scope | Initially focus on security configuration questions and vulnerability/threat intelligence across common enterprise technologies. Exact platforms will be selected during discovery. |
| Q13 | Which systems are authoritative for asset inventory, ownership and criticality? | Asset context | The organisation has asset and ownership records, but connecting them is outside the first prototype unless a suitable approved sample is provided. |
| Q14 | Which enterprise platforms must the solution integrate with? | Integration | No mandatory enterprise integration is required for the first demonstration. SIEM, CMDB, ticketing and vulnerability-management integrations are candidates for later phases. |
| Q15 | What deployment model is permitted? | Hosting | A controlled development or demonstration environment is acceptable initially. Production hosting and network placement require architecture and security review. |
| Q16 | What architecture standards apply to APIs, authentication, secrets, logging and models? | Architecture constraints | Use documented APIs, keep secrets outside the user interface, configure model providers centrally, and provide basic logging. Detailed enterprise standards will be supplied by architecture. |

### D. Security operations and vulnerability management

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q17 | Describe how a vulnerability is identified, assessed, assigned and closed today. | Current workflow | Analysts identify a vulnerability, gather vendor and threat information, assess relevance and severity, consult asset owners, then record and track the decision in existing processes. |
| Q18 | What information is needed to decide whether a CVE affects an asset? | Applicability context | CVE details, affected product and version, deployment context, exposure, asset criticality and available remediation guidance are useful. The prototype may not have all asset-specific inputs. |
| Q19 | Which vulnerability attributes should be presented together? | Finding data | At minimum show CVE identifier, description, CVSS where available, EPSS score and percentile, KEV status, affected-product details when returned, and source references. |
| Q20 | Which prioritisation thresholds or rules should be applied? | Prioritisation rules | Do not invent a universal threshold. Present source values and let the analyst interpret them; organisation-specific thresholds can be configured after approval. |
| Q21 | How should incomplete, conflicting, stale or unavailable source data be handled? | Validation and exceptions | Clearly mark missing or conflicting information, identify the source that failed, avoid filling gaps with guesses and allow the user to retry or continue with available evidence. |
| Q22 | What should an investigation report contain? | Reporting | Provide an executive summary, technical findings, relevant CIS guidance, CVE and threat context, recommendations, references and limitations. |
| Q23 | Which investigation scenarios should be demonstrated first? | Priority use cases | Demonstrate a CIS configuration question, a CVE lookup with EPSS and KEV context, and a broader question that needs both knowledge retrieval and threat intelligence. |
| Q24 | How should analysts review or correct AI-generated findings? | Human review | Analysts should be able to inspect evidence, identify uncertainty and decide whether recommendations are suitable. The prototype should not execute remediation. |

### E. Data, knowledge and RAG

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q25 | Which documents and knowledge sources should be searchable? | Knowledge sources | Use the existing CIS knowledge base first. NIST material, internal policies and runbooks may be considered after ownership, permission and document quality are confirmed. |
| Q26 | Who owns the source documents and how often do they change? | Content ownership | Security governance owns the approved benchmark and policy content. Update frequency and document owners need to be confirmed for each corpus. |
| Q27 | How should users know where an answer came from? | Retrieval transparency | Show source references and relevant supporting content wherever the underlying service provides them. Clearly distinguish retrieved guidance from generated explanation. |
| Q28 | Are there document access restrictions or separate knowledge areas? | Knowledge access | The prototype can use one approved knowledge collection. Role-based document filtering and multiple knowledge domains are future requirements pending policy review. |
| Q29 | How should the system respond when the knowledge base has no relevant answer? | RAG fallback | State that no sufficiently relevant guidance was found, avoid fabricating a control, and offer a threat-intelligence lookup only if the question warrants it. |

### F. MCP, agents and model services

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q30 | Which external intelligence sources are essential for the first release? | Source integrations | NVD, FIRST EPSS, CISA KEV and MITRE ATT&CK are the desired initial sources, subject to their public service availability and terms. |
| Q31 | Are the existing tool capabilities sufficient for the initial release? | MCP baseline | Yes. Start with the five existing capabilities: CIS RAG query, NVD CVE lookup, CISA KEV lookup, MITRE ATT&CK lookup and EPSS lookup. |
| Q32 | Which additional tools or sources are essential now rather than later? | Additional integrations | No additional external integration is essential for the first demonstration. Enterprise platform integrations can be assessed later. |
| Q33 | What should the assistant do when a source times out or returns unusable data? | Tool failure policy | Continue with independent sources where possible, record the failure, mark the result as partial and never present unavailable data as confirmed. |
| Q34 | Which model providers and usage constraints are acceptable? | LLM governance | Use a configurable approved provider. For the prototype, OpenAI or Groq may be used according to environment configuration; credentials and model selection must remain server-side. |

### G. Frontend, users and adoption

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q35 | Who will use the application and what level of detail do they need? | User roles and UX | Security analysts need technical evidence; managers need concise risk-oriented summaries; executives need a short overview and key decisions. |
| Q36 | Should users be able to inspect the plan, agents, sources and evidence? | Transparency | Yes. Show a readable summary of the investigation steps and sources consulted, without exposing sensitive internal prompts or secrets. |
| Q37 | Which report formats and interactions are needed? | Output format | A readable on-screen report and Markdown export are sufficient for the prototype. PDF and enterprise ticket hand-off can be considered later. |

### H. Security, delivery and acceptance

| ID | Discovery question | Requirement area | Typical illustrative client answer |
|---|---|---|---|
| Q38 | What authentication, authorisation, session and data-retention controls are mandatory? | Security baseline | The demonstration must restrict access to its intended users, protect credentials, avoid exposing secrets in browser code and avoid retaining unnecessary sensitive inputs. |
| Q39 | Which test scenarios and measures will determine whether the solution is useful? | Evaluation | Use representative questions with expected source evidence. Assess relevance, factual correctness, source traceability, graceful handling of missing data and response time. |
| Q40 | Who approves requirements and what are the delivery milestones? | Governance and delivery | The business sponsor, security lead and technical owner should review the scope and demonstration. Detailed names, dates and formal sign-off gates will be agreed during project planning. |


## 3. Consolidated interpretation of the sample answers

The following is the assumed outcome of the example discovery workshops. Document 03 is derived from this profile.

| Discovery theme | Consolidated sample interpretation |
|---|---|
| Business purpose | Provide a guided cybersecurity investigation and decision-support experience that reduces manual information gathering and improves reporting. |
| Initial users | Security analysts are the primary users; security managers and executives consume higher-level summaries. |
| Initial use cases | CIS guidance question-answering; CVE investigation; combined knowledge and threat-intelligence investigation. |
| Knowledge source | Reuse the existing CIS RAG service and its approved knowledge base. Additional NIST/internal content is subject to corpus approval. |
| Threat sources | Use NVD, FIRST EPSS, CISA KEV and MITRE ATT&CK through the existing MCP capabilities. |
| Agent workflow | Planner selects relevant branches; retrieval and threat-intelligence work may run independently; validation consolidates evidence; report generation produces the response. |
| Human oversight | The assistant provides analysis and recommendations only. Humans approve operational actions and risk decisions. |
| Data and integrations | No mandatory CMDB, SIEM, ticketing or asset-inventory integration in the initial demonstration. |
| Security | Keep secrets server-side, restrict intended access, minimise sensitive input retention and use an approved model provider. |
| Reporting | On-screen structured report and Markdown export for the prototype. |
| Failure handling | Partial results are allowed, but failed or missing sources must be disclosed. No fabricated data. |
| Acceptance | Validate against representative questions and expected evidence for relevance, correctness, traceability, graceful failure and response time. |

## 4. How answers become requirements

| Discovery evidence | Interpretation | Requirement/specification outcome |
|---|---|---|
| Q01–Q05 | A guided investigation tool is needed, with human approval retained. | Business requirements and scope boundary. |
| Q06–Q11, Q25–Q29 | Existing CIS knowledge is the starting point; sources and evidence must be visible; data governance applies. | RAG requirements, evidence requirements, data/security constraints. |
| Q12–Q16, Q38 | Initial deployment is a controlled prototype; enterprise integrations and detailed architecture controls need validation. | Interface, deployment, security and open-decision requirements. |
| Q17–Q24 | Analysts need combined vulnerability context, transparent limitations and a consistent report. | Functional requirements for investigation, validation and reporting. |
| Q30–Q34 | Existing five MCP tools are sufficient for the first release; failures must not invalidate independent evidence. | MCP/tool requirements, workflow routing and error handling. |
| Q35–Q37 | Analysts and leaders need different levels of report detail; Markdown is enough initially. | Frontend and report requirements. |
| Q39–Q40 | Evaluation must use agreed scenarios and named approvers. | Acceptance tests, governance and delivery gates. |

## 5. Interview record template

| Field | Entry |
|---|---|
| Interview / workshop ID | |
| Date and time | |
| Stakeholder name and role | |
| Business unit | |
| Facilitator / note taker | |
| Questions covered | |
| Client response / decision | |
| Evidence or artefact received | |
| Requirement IDs affected | |
| Assumptions / open issues | |
| Action owner and due date | |

## 6. Requirement classification guide

| Type | Meaning | Example |
|---|---|---|
| BR | Business requirement | Analysts need a consolidated investigation experience. |
| FR | Functional requirement | System retrieves CIS guidance for an applicable question. |
| NFR | Non-functional requirement | External calls use bounded timeouts. |
| IR | Interface requirement | Backend invokes the agent workflow through a defined interface. |
| DR | Data requirement | Store CVE identifier and source retrieval timestamp when available. |
| SR | Security requirement | API keys must not be exposed in frontend code. |
| CON | Constraint | Existing CIS Flowise Chatflow must be reused. |
| ASM | Assumption | The demonstration environment permits outbound access to required public APIs. |
| OD | Open decision | Production hosting and enterprise identity integration remain subject to approval. |

## 7. Workshop close-out checklist

| Check | Complete / notes |
|---|---|
| Business problem and desired outcomes confirmed | |
| Stakeholders and decision owners identified | |
| Current workflows and pain points captured | |
| Technology and data scope recorded | |
| Existing systems and integration needs identified | |
| Security, privacy and model constraints recorded | |
| Candidate requirements prioritised | |
| Assumptions and unresolved questions logged | |
| Acceptance scenarios and approvers identified | |
| Each material answer linked to a requirement or open decision | |

---

*End of client engagement and discovery questionnaire.*

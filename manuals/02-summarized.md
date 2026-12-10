# LLM SDK Integration --- Quick Workshop Notes

**Goal:** Build secure, reliable Python applications that call an LLM
API.

## 1. SDK setup, authentication and environment hygiene

Install the SDK and environment-variable helper:

``` bash
pip install openai python-dotenv
```

Keep credentials outside source code in a local `.env` file:

``` dotenv
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=your-supported-model
```

Add `.env` and virtual environments to `.gitignore`:

``` gitignore
.env
.venv/
```

Load the key securely:

``` python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

key = os.getenv("LLM_API_KEY")
if not key:
    raise RuntimeError("LLM_API_KEY is missing")

client = OpenAI(
    api_key=key,
    base_url=os.getenv("LLM_BASE_URL") or None,
    timeout=30.0,
    max_retries=2,
)
```

**Good practices:** Never hard-code, commit, print, or log secrets. Use
separate keys for development and production, restrict access, and
rotate exposed keys. For production, prefer a managed secrets store.

``` mermaid
flowchart TD
    A["Application starts"] --> B["Read environment / secret store"]
    B --> C{"Key available?"}
    C -- No --> D["Fail safely"]
    C -- Yes --> E["Create SDK client"]
    E --> F["Call LLM API"]
```

## 2. Chat completions, streaming and partial output

A chat request sends role-based messages---typically system, user, and
assistant---to the model.

``` python
response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL"),
    messages=[
        {"role": "system", "content": "Answer clearly and briefly."},
        {"role": "user", "content": "Explain RAG in two sentences."}
    ],
    max_completion_tokens=150,
)

print(response.choices[0].message.content)
```

**Streaming** returns generated content incrementally instead of waiting
for the full response:

``` python
stream = client.chat.completions.create(
    model=os.getenv("LLM_MODEL"),
    messages=[{"role": "user", "content": "Explain RAG."}],
    stream=True,
)

for chunk in stream:
    text = chunk.choices[0].delta.content
    if text:
        print(text, end="", flush=True)
```

``` mermaid
sequenceDiagram
    participant App as Application
    participant API as LLM API
    App->>API: Send request (stream=true)
    loop Generation
        API-->>App: Partial content chunk
        App->>App: Display or accumulate chunk
    end
    API-->>App: Stream completes
```

**Remember:** A chunk may contain only part of a word or JSON value.
Accumulate chunks before parsing; do not trigger downstream business
actions from incomplete output.

## 3. Structured outputs: JSON mode and response schemas

Applications need predictable data rather than free-form prose.

  -----------------------------------------------------------------------
  Method                  Purpose                 Limitation
  ----------------------- ----------------------- -----------------------
  JSON mode               Encourages              Does not enforce all
                          syntactically valid     fields or business
                          JSON                    rules

  Schema-constrained      Constrains structure    Model/provider support
  output                  and field types when    and schema subsets vary
                          supported               

  Application validation  Checks the result       Must be implemented by
                          against application     the application
                          rules                   
  -----------------------------------------------------------------------

Example validation with Pydantic:

``` python
from pydantic import BaseModel
from typing import Literal

class CustomerRecord(BaseModel):
    name: str
    email: str | None
    issue_type: Literal["billing", "delivery", "technical", "other"]
```

``` mermaid
flowchart LR
    A["LLM response"] --> B["Parse JSON"]
    B --> C["Validate schema"]
    C --> D{"Valid?"}
    D -- Yes --> E["Use structured record"]
    D -- No --> F["Reject / retry safely / review"]
```

**Key point:** Valid JSON does not guarantee correct facts. Validate
required fields, types, allowed values, and business rules.

## 4. Function / tool calling

Tool calling lets the model request an application function. The
application---not the model---executes the function.

A tool definition describes the function name, purpose, and JSON
argument schema. The application then routes the request to an
allowlisted function.

``` mermaid
sequenceDiagram
    participant App as Application
    participant LLM
    participant Tool as Python function
    App->>LLM: Prompt + tool definitions
    LLM-->>App: Tool name + arguments
    App->>App: Check name and validate arguments
    App->>Tool: Execute approved function
    Tool-->>App: Tool result
    App->>LLM: Return tool result (if needed)
    LLM-->>App: Final response
```

Simplified routing pattern:

``` python
if tool_name == "lookup_order":
    args = validate_arguments(tool_arguments)
    result = lookup_order(**args)
else:
    raise ValueError("Unsupported tool")
```

**Safety controls:** Allowlist tool names, validate arguments, enforce
authentication and authorisation, and require confirmation for
consequential actions. Never execute arbitrary model-generated code or
function names.

## 5. Robustness: retries, timeouts, rate limits and cost

  -----------------------------------------------------------------------
  Issue                               Recommended handling
  ----------------------------------- -----------------------------------
  Timeout                             Set a finite request timeout

  Rate limit (429)                    Respect `Retry-After`; back off and
                                      limit concurrency

  Transient server error (5xx)        Retry a limited number of times

  Authentication error (401/403)      Fix credentials or permissions; do
                                      not blindly retry

  Invalid request (400)               Correct parameters or schema

  Excessive token use                 Limit input/output, trim history,
                                      retrieve relevant context
  -----------------------------------------------------------------------

Configure basic timeout and retry behaviour in the SDK:

``` python
client = OpenAI(
    api_key=key,
    timeout=30.0,
    max_retries=2,
)
```

Use bounded exponential backoff with jitter for retryable failures.
Avoid stacking multiple unbounded retry loops.

``` mermaid
flowchart TD
    A["Send request"] --> B{"Success?"}
    B -- Yes --> C["Process response"]
    B -- No --> D{"Retryable error?"}
    D -- No --> E["Return controlled error"]
    D -- Yes --> F["Wait with backoff"]
    F --> G{"Retry budget left?"}
    G -- Yes --> A
    G -- No --> E
```

### Token and cost controls

-   Set an appropriate maximum output-token limit.
-   Keep prompts concise and remove irrelevant conversation history.
-   Use RAG to retrieve only relevant passages.
-   Route simple tasks to lower-cost models where quality permits.
-   Track input/output token usage and cost by workflow.
-   Set usage budgets, alerts, and concurrency limits.

A simple cost estimate is:

\[ `\text{Cost}`{=tex} =
`\frac{I \times P_i + O \times P_o}{1{,}000{,}000}`{=tex} \]

Where (I) and (O) are input and output tokens, and (P_i) and (P_o) are
their respective prices per million tokens.

------------------------------------------------------------------------

## Production checklist

-   [ ] Secrets loaded from environment variables or a secrets manager.
-   [ ] No credentials committed to source control or written to logs.
-   [ ] Timeouts and bounded retries configured.
-   [ ] Streaming chunks handled as partial data.
-   [ ] Structured responses parsed and validated.
-   [ ] Tool names allowlisted and arguments checked.
-   [ ] Rate limits, token usage, latency, and errors monitored.
-   [ ] Cost budgets and safe failure paths defined.

**Takeaway:** A reliable LLM integration combines secure configuration,
careful request handling, validated outputs, controlled tool execution,
and explicit resilience and cost controls.

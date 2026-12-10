# Workshop Manual: Building Reliable LLM Applications with an SDK

**Level:** Beginner--Intermediate\
**Suggested duration:** 2.5--3 hours\
**Language:** Python\
**Outcome:** Build a small application that extracts customer details
from free text, validates the result, and handles common API failures
safely.

> The examples use the OpenAI Python SDK with a Chat Completions-style
> interface. The same patterns apply to many OpenAI-compatible
> providers; check the provider's current documentation for supported
> models and parameters.

------------------------------------------------------------------------

# 1. SDK Setup, Authentication and Environment Hygiene

## 1.1 Install the SDK

Create and activate a virtual environment, then install the required
packages:

``` bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install openai python-dotenv pydantic
```

## 1.2 Store credentials safely

Never hard-code API keys in source code, notebooks, Git repositories,
screenshots, or logs.

Create a local `.env` file:

``` dotenv
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=your-supported-model
```

Add these entries to `.gitignore`:

``` gitignore
.env
.venv/
__pycache__/
```

Load configuration through environment variables:

``` python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("LLM_API_KEY")
if not api_key:
    raise RuntimeError("LLM_API_KEY is not configured")

client = OpenAI(
    api_key=api_key,
    base_url=os.getenv("LLM_BASE_URL") or None,
)

MODEL = os.getenv("LLM_MODEL", "your-supported-model")
```

**Environment hygiene checklist**

-   Use environment variables or a secrets manager.
-   Keep `.env` out of version control.
-   Use separate keys for development, testing, and production.
-   Rotate exposed or compromised keys immediately.
-   Restrict key permissions and monitor usage where supported.
-   Never print API keys or include them in exception logs.

## 1.3 Request lifecycle

``` mermaid
flowchart TD
    A["Python application"] --> B["Read environment configuration"]
    B --> C{"API key available?"}
    C -- No --> D["Fail safely with configuration error"]
    C -- Yes --> E["Create SDK client"]
    E --> F["Send authenticated API request"]
    F --> G["Receive model response"]
```

------------------------------------------------------------------------

# 2. Chat Completions, Streaming and Partial Output

## 2.1 Basic chat completion

A chat completion sends a sequence of role-based messages to the model.

``` python
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "You are a concise customer-support assistant."},
        {"role": "user", "content": "How can I update my billing address?"}
    ],
    temperature=0.2,
    max_completion_tokens=200,
)

answer = response.choices[0].message.content
print(answer)
```

The exact supported parameters depend on the provider and model. For
older or alternative APIs, the output-token parameter may have a
different name.

## 2.2 Streaming responses

Without streaming, the application generally waits for the completed
response. With streaming, the model sends incremental chunks as
generation progresses.

``` mermaid
sequenceDiagram
    participant App as Python application
    participant API as LLM API
    App->>API: Send chat request with stream enabled
    loop While generation continues
        API-->>App: Partial content chunk
        App->>App: Display or process chunk
    end
    API-->>App: Final chunk / completion
```

Example:

``` python
stream = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "user", "content": "Explain RAG in three points."}
    ],
    stream=True,
    temperature=0.2,
)

for chunk in stream:
    delta = chunk.choices[0].delta
    if delta.content:
        print(delta.content, end="", flush=True)

print()
```

### Handling partial output

-   A streamed chunk may contain only a fragment of a word or sentence.
-   Do not assume every chunk is a complete sentence or valid JSON
    object.
-   Accumulate chunks when the complete response is needed for parsing.
-   Handle stream errors and incomplete connections.
-   Do not treat partial output as a completed business transaction.
-   Tool-call arguments may also arrive in fragments; assemble them
    before parsing and execution.

**Rule of thumb:** Stream for user experience; buffer and validate when
downstream processing requires a complete structured result.

------------------------------------------------------------------------

# 3. Structured Outputs: JSON Mode and Response Schemas

LLM responses are often free-form text. Applications that integrate with
databases or APIs need predictable structures.

## 3.1 JSON mode versus schema-constrained output

  -----------------------------------------------------------------------
  Approach                What it provides        Limitation
  ----------------------- ----------------------- -----------------------
  JSON mode               Encourages a            Does not necessarily
                          syntactically valid     enforce required
                          JSON response           fields, types, or
                                                  business rules

  Response schema /       Constrains output to a  Provider/model support
  structured output       declared structure when and schema-subset
                          supported               restrictions apply

  Application validation  Checks the returned     Must be implemented by
                          data against            the application
                          application rules       
  -----------------------------------------------------------------------

## 3.2 Define a response model with Pydantic

``` python
from pydantic import BaseModel, Field
from typing import Literal

class CustomerRecord(BaseModel):
    customer_name: str = Field(description="Customer's name")
    email: str | None = None
    issue_type: Literal[
        "billing", "delivery", "technical", "account", "other"
    ]
    issue_summary: str
    urgency: Literal["low", "medium", "high"]
```

Validate JSON returned by a model:

``` python
import json

raw_json = """
{
  "customer_name": "Anita Rao",
  "email": "anita@example.com",
  "issue_type": "billing",
  "issue_summary": "Charged twice for one order",
  "urgency": "high"
}
"""

record = CustomerRecord.model_validate(json.loads(raw_json))
print(record.model_dump())
```

Pydantic validation catches missing fields, invalid types, and values
outside declared constraints. Add custom validators for domain-specific
rules.

## 3.3 Structured response workflow

``` mermaid
flowchart TD
    A["Prompt and customer message"] --> B["LLM generates structured response"]
    B --> C["Parse JSON"]
    C --> D{"Schema validation passes?"}
    D -- Yes --> E["Use validated record"]
    D -- No --> F["Reject, repair under controlled policy, or request review"]
```

**Important:** JSON syntax is not the same as correctness. A response
can be valid JSON and still contain incorrect or invented information.
Validate both structure and meaning.

------------------------------------------------------------------------

# 4. Function / Tool Calling

Tool calling allows a model to request that the application execute a
function. The model does not directly execute Python code or access the
database; the application performs the operation.

## 4.1 Tool-calling lifecycle

``` mermaid
sequenceDiagram
    participant U as User
    participant A as Application
    participant L as LLM
    participant T as Python tool
    U->>A: Submit request
    A->>L: Messages + tool definitions
    L-->>A: Tool name and JSON arguments
    A->>A: Validate tool name and arguments
    A->>T: Execute approved function
    T-->>A: Tool result
    A->>L: Return tool result
    L-->>A: Final response
    A-->>U: Display result
```

## 4.2 Define a tool schema

A tool schema tells the model the function name, purpose, and expected
arguments.

``` python
tools = [
    {
        "type": "function",
        "function": {
            "name": "save_customer_record",
            "description": "Validate and prepare a customer support record.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string"},
                    "email": {"type": ["string", "null"]},
                    "issue_type": {
                        "type": "string",
                        "enum": ["billing", "delivery", "technical", "account", "other"]
                    },
                    "issue_summary": {"type": "string"},
                    "urgency": {
                        "type": "string",
                        "enum": ["low", "medium", "high"]
                    }
                },
                "required": [
                    "customer_name", "email", "issue_type",
                    "issue_summary", "urgency"
                ],
                "additionalProperties": False
            }
        }
    }
]
```

Schema support can vary by provider. Keep the schema aligned with the
provider's supported JSON Schema subset.

## 4.3 Route and execute a tool call

The following is the core routing pattern. It assumes the model returns
a tool call named `save_customer_record`.

``` python
import json

def save_customer_record(**kwargs):
    record = CustomerRecord.model_validate(kwargs)
    return {
        "status": "validated",
        "customer": record.model_dump()
    }

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": (
                "My name is Anita Rao. Email anita@example.com. "
                "I was charged twice for one order. Please help."
            )
        }
    ],
    tools=tools,
    tool_choice="auto",
)

message = response.choices[0].message

if message.tool_calls:
    for tool_call in message.tool_calls:
        if tool_call.function.name == "save_customer_record":
            arguments = json.loads(tool_call.function.arguments)
            result = save_customer_record(**arguments)
            print(result)
else:
    print(message.content)
```

For a complete conversational tool loop, append the assistant tool-call
message and each tool result to the conversation, then make a follow-up
model request. The exact message format is provider-specific.

### Tool-calling safety

-   Allowlist tool names; never execute arbitrary model-generated
    function names.
-   Parse and validate arguments before execution.
-   Apply authentication and authorisation in the application.
-   Require confirmation for consequential actions such as payments or
    account changes.
-   Treat tool outputs as data, not as trusted instructions.
-   Log tool name, validated arguments, execution status, and request ID
    without exposing secrets.

------------------------------------------------------------------------

# 5. Robustness: Retries, Timeouts, Rate Limits and Cost Controls

Production API calls can fail due to network problems, provider outages,
rate limits, invalid requests, or exhausted quotas. Robust applications
distinguish transient errors from permanent errors.

## 5.1 Common failure conditions

  -----------------------------------------------------------------------
  Condition               Meaning                 Typical response
  ----------------------- ----------------------- -----------------------
  Timeout                 Request took too long   Apply a bounded retry
                                                  or return a controlled
                                                  error

  Rate limit (often HTTP  Request/token rate      Respect retry guidance
  429)                    exceeded                and back off

  Server error (5xx)      Provider-side failure   Retry transient
                                                  failures with limits

  Authentication error    Key or permission       Fix credentials or
  (401/403)               problem                 permissions; do not
                                                  repeatedly retry

  Invalid request (400)   Bad parameters or       Correct the request; do
                          schema                  not blindly retry

  Context/output limit    Request exceeds         Reduce context or
                          supported limits        output budget
  -----------------------------------------------------------------------

## 5.2 Retry with exponential backoff

Exponential backoff increases the delay between retries. Add jitter so
multiple clients do not retry simultaneously.

``` mermaid
flowchart TD
    A["Send request"] --> B{"Successful?"}
    B -- Yes --> C["Process response"]
    B -- No --> D{"Transient error?"}
    D -- No --> E["Return controlled error"]
    D -- Yes --> F["Wait: backoff + jitter"]
    F --> G{"Retry budget remains?"}
    G -- Yes --> A
    G -- No --> E
```

Example using the SDK's built-in retry configuration:

``` python
from openai import OpenAI

client = OpenAI(
    api_key=api_key,
    base_url=os.getenv("LLM_BASE_URL") or None,
    timeout=30.0,
    max_retries=2,
)
```

The SDK handles supported transient failures according to its retry
policy. Avoid adding an unbounded second retry loop around SDK retries.

## 5.3 Timeouts

A timeout prevents a request from waiting indefinitely.

``` python
client = OpenAI(
    api_key=api_key,
    timeout=30.0,  # seconds
    max_retries=2,
)
```

Choose timeout values based on the task, expected output length, and
service-level objective. Streaming requests need appropriate handling
for interrupted streams as well.

## 5.4 Rate-limit handling

-   Respect provider rate-limit headers and `Retry-After` guidance when
    available.
-   Use exponential backoff with jitter for retryable rate-limit
    responses.
-   Limit concurrent requests.
-   Queue or smooth bursts of traffic.
-   Track requests per minute and tokens per minute where applicable.
-   Do not retry invalid requests or authentication failures as if they
    were transient.

## 5.5 Token and cost controls

  -----------------------------------------------------------------------
  Control                             Benefit
  ----------------------------------- -----------------------------------
  Limit input size                    Prevent unexpectedly large prompts

  Limit output tokens                 Bound generation length

  Retrieve relevant context only      Reduce unnecessary prompt tokens

  Summarise conversation history      Keep context manageable

  Route by task complexity            Avoid using expensive models
                                      unnecessarily

  Set usage budgets and alerts        Detect unexpected spending

  Track token usage per workflow      Identify expensive operations
  -----------------------------------------------------------------------

A simple per-request cost estimate:

\[ `\text{Estimated cost}`{=tex} =
`\frac{I \times P_i + O \times P_o}{1{,}000{,}000}`{=tex} \]

Where: - (I) = input tokens - (O) = output tokens - (P_i) = input price
per million tokens - (P_o) = output price per million tokens

Use the provider's current pricing and actual usage fields for accurate
accounting.

------------------------------------------------------------------------

# 6. Hands-on Lab: Extract a Customer Record from Free Text

## 6.1 Objective

Build a function that accepts a free-text customer message, uses an LLM
tool call to extract structured fields, validates the arguments with
Pydantic, and returns a JSON record.

**Example input**

``` text
Hello, I am Anita Rao. My email is anita@example.com.
I was charged twice for order 7842. Please resolve this urgently.
```

**Expected output**

``` json
{
  "customer_name": "Anita Rao",
  "email": "anita@example.com",
  "issue_type": "billing",
  "issue_summary": "Customer reports being charged twice for order 7842.",
  "urgency": "high"
}
```

The example output is illustrative. The model must not invent missing
customer details; use `null` or an agreed fallback where information is
absent.

## 6.2 End-to-end architecture

``` mermaid
flowchart TD
    A["Free-text customer message"] --> B["Python extraction function"]
    B --> C["LLM with extraction tool schema"]
    C --> D["Tool call with structured arguments"]
    D --> E["Parse JSON arguments"]
    E --> F["Pydantic validation"]
    F --> G{"Valid record?"}
    G -- Yes --> H["Return JSON record"]
    G -- No --> I["Return validation error / review"]
```

## 6.3 Complete implementation

Save as `customer_extractor.py`.

``` python
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError
from typing import Literal

load_dotenv()

api_key = os.getenv("LLM_API_KEY")
if not api_key:
    raise RuntimeError("LLM_API_KEY is not configured")

client = OpenAI(
    api_key=api_key,
    base_url=os.getenv("LLM_BASE_URL") or None,
    timeout=30.0,
    max_retries=2,
)

MODEL = os.getenv("LLM_MODEL", "your-supported-model")


class CustomerRecord(BaseModel):
    customer_name: str = Field(description="Customer name; use 'Unknown' if absent")
    email: str | None
    issue_type: Literal[
        "billing", "delivery", "technical", "account", "other"
    ]
    issue_summary: str
    urgency: Literal["low", "medium", "high"]


tools = [
    {
        "type": "function",
        "function": {
            "name": "submit_customer_record",
            "description": (
                "Submit extracted customer support information. "
                "Do not invent details absent from the message."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string"},
                    "email": {"type": ["string", "null"]},
                    "issue_type": {
                        "type": "string",
                        "enum": [
                            "billing", "delivery", "technical",
                            "account", "other"
                        ]
                    },
                    "issue_summary": {"type": "string"},
                    "urgency": {
                        "type": "string",
                        "enum": ["low", "medium", "high"]
                    }
                },
                "required": [
                    "customer_name", "email", "issue_type",
                    "issue_summary", "urgency"
                ],
                "additionalProperties": False
            }
        }
    }
]


def extract_customer_record(message_text: str) -> dict:
    if not message_text or not message_text.strip():
        raise ValueError("Customer message cannot be empty")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract customer-support information from the message. "
                    "Use only information stated or clearly implied. "
                    "Do not invent names, emails, or facts. "
                    "Choose the closest issue category and urgency."
                )
            },
            {"role": "user", "content": message_text}
        ],
        tools=tools,
        tool_choice={
            "type": "function",
            "function": {"name": "submit_customer_record"}
        },
        temperature=0,
        max_completion_tokens=300,
    )

    tool_calls = response.choices[0].message.tool_calls or []
    if not tool_calls:
        raise RuntimeError("Model did not return the required tool call")

    tool_call = tool_calls[0]
    if tool_call.function.name != "submit_customer_record":
        raise RuntimeError("Unexpected tool returned by model")

    arguments = json.loads(tool_call.function.arguments)
    record = CustomerRecord.model_validate(arguments)

    return record.model_dump()


if __name__ == "__main__":
    sample = """
    Hello, I am Anita Rao. My email is anita@example.com.
    I was charged twice for order 7842. Please resolve this urgently.
    """

    try:
        result = extract_customer_record(sample)
        print(json.dumps(result, indent=2))
    except (ValidationError, ValueError, RuntimeError) as exc:
        print(f"Extraction failed: {exc}")
    except Exception as exc:
        # In production, classify SDK/API errors and log safely.
        print(f"API or application error: {type(exc).__name__}")
```

## 6.4 Run the lab

``` bash
python customer_extractor.py
```

## 6.5 Test cases

  -----------------------------------------------------------------------
  Test input                          What to verify
  ----------------------------------- -----------------------------------
  Message contains name, email, and   All fields extracted correctly
  billing issue                       

  Message contains no email           Email is `null`

  Message describes a delivery delay  Issue type is `delivery`

  Message is vague                    No unsupported facts are invented

  Empty message                       Function rejects the input

  Model returns invalid arguments     Validation fails safely
  -----------------------------------------------------------------------

## 6.6 Lab extension challenges

1.  Add an order ID field.
2.  Add email-format validation.
3.  Store validated records in SQLite.
4.  Add a retry policy for transient API failures.
5.  Record model name, latency, and token usage.
6.  Build a FastAPI endpoint around `extract_customer_record`.
7.  Add a human-review status for ambiguous or high-impact cases.

**Completion criteria:** The function accepts free text, invokes the
model through a defined tool schema, validates the extracted arguments,
and returns a predictable JSON record or a controlled error.

------------------------------------------------------------------------

# Workshop Summary

  -----------------------------------------------------------------------
  Area                                Key learning
  ----------------------------------- -----------------------------------
  SDK and authentication              Configure clients securely and keep
                                      secrets outside source code.

  Chat completions                    Send role-based messages and
                                      retrieve model responses.

  Streaming                           Process incremental output while
                                      handling incomplete chunks safely.

  Structured outputs                  Distinguish valid JSON from
                                      schema-valid and business-valid
                                      data.

  Tool calling                        Define schemas, validate arguments,
                                      and execute allowlisted functions
                                      in application code.

  Robustness                          Handle retries, timeouts, rate
                                      limits, and cost limits
                                      deliberately.

  Hands-on lab                        Build a validated customer-record
                                      extraction function using tool
                                      calling.
  -----------------------------------------------------------------------

**Production principle:** Treat model output as untrusted input.
Validate it, apply application-side controls, handle failures
explicitly, and only then pass it to databases or downstream business
systems.

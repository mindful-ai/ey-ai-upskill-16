# LangChain and LangGraph: Orchestration, Models, Runnables, Tools and Middleware

## Learning objectives

By the end of this module, learners should be able to:

1. Explain why an orchestration framework is useful and distinguish LangChain from LangGraph.
2. Initialize a chat model using `init_chat_model` without coupling application code to one provider.
3. Work with messages, prompt templates and structured output parsers.
4. Compose model and prompt components using the Runnable interface and the `|` operator.
5. Bind tools to a model and create a tool-using agent with `create_agent`.
6. Explain middleware and use it to control agent execution step by step.

> **Version note:** These examples follow the modern LangChain v1-style API surface. LangChain APIs and provider integrations evolve; check the installed version's documentation when adapting examples.

## 1. Why an orchestration framework?

A model API call is straightforward: send messages to a model and receive a response. Real applications usually need more:

- Prompt construction and reusable message templates.
- Model/provider configuration and switching.
- Tool definitions and tool execution.
- Structured output validation.
- Retrieval from knowledge sources.
- Multi-step control flow, retries and error handling.
- State, memory and human approval.
- Tracing, evaluation and observability.

An orchestration framework provides reusable abstractions for these concerns. It does not make a model inherently more intelligent; it makes the surrounding application easier to build, test and operate.

### Without and with orchestration

```mermaid
flowchart LR
    A[Application code] --> B[Provider-specific API]
    B --> C[Model]
    C --> D[Custom parsing and tool logic]
    D --> E[Application response]
```

```mermaid
flowchart LR
    A[Application] --> B[Prompt]
    B --> C[Model interface]
    C --> D[Output parser]
    D --> E[Response]
    C <--> F[Tools]
    G[Tracing / evaluation] -. observes .-> A
```

### LangChain versus LangGraph

| Technology | Main role | Think of it as |
|---|---|---|
| LangChain | High-level building blocks for models, prompts, tools, retrieval and agents | The application/agent framework |
| LangGraph | Stateful orchestration runtime for agent and workflow execution | The runtime and control-flow engine |

LangChain offers convenient APIs to build applications and agents. LangGraph provides a graph-based execution model for stateful, multi-step workflows: nodes perform work, edges define transitions, and state carries information between steps.

A useful mental model:

- **LangChain:** What components and agent abstractions can I use?
- **LangGraph:** How does execution move through steps, branch, loop, pause and resume?

Modern LangChain agents are built on LangGraph runtime capabilities. Start with `create_agent` for a standard tool-using agent; use LangGraph directly when you need custom stateful workflows or more explicit control flow.

### When to use which?

| Requirement | Suitable starting point |
|---|---|
| One model call with a prompt | Chat model interface |
| Prompt → model → parser pipeline | LangChain Runnables |
| Model that can call a few tools | `create_agent` |
| Branching, looping, persistent workflow state | LangGraph |
| Human approval, pause/resume and durable execution | LangGraph capabilities, often with LangChain components |

### Installation

```bash
pip install -U langchain langgraph langchain-openai python-dotenv
```

---

## 2. `init_chat_model` and the provider-agnostic model interface

### The problem: provider lock-in

Provider-specific SDKs expose different classes, configuration options and response formats. If application logic directly depends on one provider's SDK, changing providers can require changes throughout the codebase.

LangChain's chat model interface gives applications a common way to invoke different model providers. `init_chat_model` is a convenient factory function that creates a chat model configured for the requested provider and model identifier.

### Configure with environment variables

Create a `.env` file:

```text
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4.1-mini
```

Do not commit `.env` to source control. Add it to `.gitignore`.

### Initialize an OpenAI chat model

```python
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

model_name = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

model = init_chat_model(
    model_name,
    model_provider="openai",
    temperature=0
)

response = model.invoke("Explain RAG in two sentences.")
print(response.content)
```

The OpenAI integration package is installed separately as `langchain-openai`. The factory uses the provider integration and credentials available in the environment.

### Provider-agnostic application code

```python
from langchain.chat_models import init_chat_model

def build_model(provider: str, model_name: str):
    return init_chat_model(
        model_name,
        model_provider=provider,
        temperature=0
    )

model = build_model("openai", "gpt-4.1-mini")
# Other provider identifiers depend on installed integrations:
# model = build_model("anthropic", "...")
# model = build_model("google_genai", "...")

result = model.invoke("What is an embedding?")
print(result.content)
```

Provider neutrality does not mean every provider supports every feature identically. Tool calling, structured output, multimodal input, token usage metadata and model-specific parameters can differ. Keep provider-specific options at the configuration boundary and test capabilities before switching.

### Common invocation methods

| Method | Behavior | Typical use |
|---|---|---|
| `invoke(input)` | One request, one result | Standard synchronous call |
| `stream(input)` | Yields response chunks | Streaming user interfaces |
| `batch(inputs)` | Processes multiple inputs | Independent bulk requests |
| `ainvoke(input)` | Asynchronous invocation | Async applications |
| `astream(input)` | Asynchronous streaming | Async streaming applications |

---

## 3. Messages, prompt templates and output parsers

### Messages

Chat models generally consume a sequence of messages. Each message has a role and content.

| Message type | Purpose |
|---|---|
| System | Sets overall assistant behavior and constraints |
| Human | Contains the user's request |
| AI | Represents assistant output |
| Tool | Contains the result returned by a tool |

```python
from langchain_core.messages import SystemMessage, HumanMessage

messages = [
    SystemMessage(content="You are a concise technical tutor."),
    HumanMessage(content="Explain vector databases.")
]

response = model.invoke(messages)
print(response.content)
```

A conversation is not just a string. Message roles preserve the distinction between instructions, user input, assistant output and tool results.

### Prompt templates

Prompt templates make prompts reusable and parameterized.

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an enterprise {domain} assistant."),
    ("human", "Explain {topic} with one practical example.")
])

messages = prompt.invoke({
    "domain": "AI",
    "topic": "retrieval-augmented generation"
})

response = model.invoke(messages)
print(response.content)
```

Benefits include reusable prompt structures, separation of system instructions from user data, easier testing and less ad hoc string concatenation.

### Output parsers

An output parser converts model output into a predictable application representation.

```python
from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()
text = parser.invoke(response)
print(text)
```

For structured data, prefer schema-based structured output where supported. Pydantic provides a typed schema:

```python
from pydantic import BaseModel, Field

class FAQAnswer(BaseModel):
    answer: str = Field(description="Answer to the FAQ")
    confidence: str = Field(description="high, medium, or low")

structured_model = model.with_structured_output(FAQAnswer)

result = structured_model.invoke(
    "Answer briefly: What is an API? Use confidence high, medium, or low."
)

print(result.answer)
print(result.confidence)
```

Structured output is preferable to asking for JSON and hoping the model follows the format. Still validate business rules in application code; a schema does not prove factual correctness.

### Prompt → model → parser

```mermaid
flowchart LR
    A[Input variables] --> B[ChatPromptTemplate]
    B --> C[Chat model]
    C --> D[Output parser]
    D --> E[Application-ready result]
```

---

## 4. Composing components: Runnable and pipe model

LangChain components commonly implement the Runnable interface. This gives them a consistent way to be invoked, streamed, batched and composed.

The pipe operator `|` connects the output of one component to the input of the next.

### A basic chain

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_template(
    "Explain {concept} in three concise bullet points."
)

chain = prompt | model | StrOutputParser()

answer = chain.invoke({"concept": "vector search"})
print(answer)
```

The chain is read from left to right:

1. Prompt template receives a dictionary.
2. It produces chat messages.
3. The model produces an AI message.
4. The parser converts it to a string.

```mermaid
flowchart LR
    A[Dictionary input] --> B[Prompt template]
    B --> C[Chat model]
    C --> D[String parser]
    D --> E[String output]
```

### Batch and stream

```python
questions = [
    {"concept": "embeddings"},
    {"concept": "vector databases"},
    {"concept": "hybrid search"}
]

answers = chain.batch(questions)

for answer in answers:
    print(answer)
```

```python
for chunk in chain.stream({"concept": "agentic AI"}):
    print(chunk, end="", flush=True)
```

A Runnable pipeline is appropriate for a mostly linear process. If the workflow requires complex branching, loops, shared state, checkpoints or human approval, consider an agent or a LangGraph workflow.

---

## 5. Binding tools and the `create_agent` abstraction

### What is a tool?

A tool is a function an agent can call to perform an action or obtain information. Examples include searching an approved knowledge base, querying a database, calling an internal REST API, calculating a value or retrieving a document.

A tool should have a clear name, description, typed input and controlled behavior.

### Define a tool

```python
from langchain.tools import tool

@tool
def calculate_emi(principal: float, annual_rate: float, months: int) -> str:
    """Calculate the monthly EMI for a loan.

    Args:
        principal: Loan principal amount.
        annual_rate: Annual interest rate in percent.
        months: Loan duration in months.
    """
    if principal <= 0 or annual_rate < 0 or months <= 0:
        return "Invalid loan inputs."

    monthly_rate = annual_rate / 1200
    if monthly_rate == 0:
        emi = principal / months
    else:
        factor = (1 + monthly_rate) ** months
        emi = principal * monthly_rate * factor / (factor - 1)

    return f"Estimated monthly EMI: {emi:,.2f}"
```

The docstring helps the model understand when and how to use the tool. Input validation remains necessary even when using typed arguments.

### Bind a tool to a model

Tool binding exposes tool definitions to a model that supports tool calling. The model can then return a tool-call request. The application must execute the requested tool and provide its result back to the model.

```python
model_with_tools = model.bind_tools([calculate_emi])

response = model_with_tools.invoke(
    "Calculate EMI for a loan of 500000 at 9 percent annual interest for 60 months."
)

print(response)
```

`bind_tools` does not, by itself, implement a complete agent loop. It makes tools available to the model. The application must handle tool calls, execute them, append tool results and continue the conversation—or use an agent abstraction that manages this cycle.

### What `create_agent` provides

`create_agent` creates a tool-using agent with a standard execution loop. It coordinates model calls, tool execution and subsequent model responses.

```python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[calculate_emi],
    system_prompt=(
        "You are a banking information assistant. "
        "Use the EMI calculator for loan EMI calculations. "
        "Explain that results are estimates, not loan approvals or offers."
    )
)

result = agent.invoke({
    "messages": [
        {"role": "user", "content": "Calculate EMI for 500000 at 9% for 60 months."}
    ]
})

for message in result["messages"]:
    print(message.type, message.content)
```

The returned state includes message history. Depending on the interaction, it may contain assistant tool-call messages, tool result messages and a final assistant response.

```mermaid
flowchart TD
    A[User request] --> B[Agent calls model]
    B --> C{Tool call requested?}
    C -- No --> D[Return final response]
    C -- Yes --> E[Execute selected tool]
    E --> F[Add tool result to state]
    F --> B
```

### Tool binding versus `create_agent`

| Feature | `bind_tools` | `create_agent` |
|---|---|---|
| Makes tool schemas available to model | Yes | Yes, through agent setup |
| Executes tools automatically | No | Yes |
| Manages repeated model/tool cycle | No | Yes |
| Best for | Custom tool loop | Standard tool-using agent |

### Tool safety principles

- Treat tool inputs as untrusted.
- Validate arguments and enforce authorization in the tool implementation.
- Use least-privilege credentials.
- Apply timeouts, rate limits and error handling.
- Require human approval for consequential or irreversible actions.
- Never let a model decide whether a user is authorized to access a resource.

---

## 6. Middleware: step-by-step control of an agent

### What is middleware?

Middleware inserts application logic at defined points in an agent's execution lifecycle. It lets developers inspect, modify, validate or control execution around model and tool steps.

Typical use cases:

- Logging and tracing.
- Input validation and guardrails.
- Tool argument validation and authorization.
- Retry and error handling.
- Human approval.
- Limiting model/tool iterations.
- Transforming or filtering model output.

### Conceptual lifecycle

```mermaid
flowchart TD
    A[Incoming request] --> B[Before agent / input checks]
    B --> C[Model step]
    C --> D[After model checks]
    D --> E{Tool call?}
    E -- Yes --> F[Before tool checks]
    F --> G[Execute tool]
    G --> H[After tool checks]
    H --> C
    E -- No --> I[Final response checks]
    I --> J[Return response]
```

### Middleware versus prompt instructions

| Prompt instruction | Middleware |
|---|---|
| Tells the model what it should do | Application code controls execution |
| Probabilistic; model may not follow it | Deterministic checks can block or transform actions |
| Useful for tone, task and domain guidance | Useful for validation, authorization, limits and approvals |
| Not a security boundary | Can enforce application-level security when correctly implemented |

A prompt saying “never transfer money without approval” is not an adequate control. A tool implementation or middleware should enforce approval before the transfer action can execute.

### Built-in middleware concept

LangChain provides built-in middleware for common agent controls. Exact names, imports and configuration are version-dependent. A human-in-the-loop middleware can pause selected tool calls for review. In a real approval workflow, configure the consequential tool to require approval, and use a checkpointer and the supported resume flow.

For illustration, the following shows the general configuration shape; verify the exact constructor and interrupt settings against the installed release before running:

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware

agent = create_agent(
    model=model,
    tools=[calculate_emi],
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={"calculate_emi": False}
        )
    ]
)
```

This leaves the calculator tool unpaused. A payment or account-update action would be the kind of consequential tool for which approval may be appropriate. Do not treat the EMI calculator as a consequential action.

### Custom middleware concept (pseudocode)

The following is deliberately pseudocode: it illustrates where custom policy logic belongs. Use the current LangChain middleware interface and lifecycle hooks for the installed version when implementing it.

```python
# Conceptual pseudocode only
class InputPolicy:
    def before_model(self, state):
        question = latest_user_message(state)

        if contains_secret_or_credential(question):
            return block_request(
                "Please do not share passwords, PINs or OTPs."
            )

        return continue_execution(state)
```

The exact base class, hook signatures and return types are version-dependent. Prefer documented middleware interfaces for your installed LangChain release rather than copying pseudocode as executable code.

### Middleware design checklist

1. Identify the lifecycle point where the policy must run.
2. Decide whether it observes, modifies, blocks or pauses execution.
3. Keep authorization checks close to the protected tool or service.
4. Log decisions without recording secrets or unnecessary personal data.
5. Test normal, invalid, malicious and failure paths.
6. Make approval and resume behavior explicit for human-in-the-loop flows.

---

## 7. Putting the pieces together

```mermaid
flowchart TD
    U[User request] --> P[Prompt / messages]
    P --> A[LangChain agent abstraction]
    A --> M[Middleware controls]
    M --> L[LangGraph runtime]
    L --> C[Chat model via init_chat_model]
    C --> T{Tool call?}
    T -- Yes --> V[Validate and authorize]
    V --> X[Execute tool]
    X --> L
    T -- No --> O[Final response]
    O --> R[Application]
```

A practical enterprise architecture might use:

- `init_chat_model` to configure the model provider.
- Prompt templates to standardize instructions.
- Runnables for deterministic linear pipelines.
- Tools for bounded access to business systems.
- `create_agent` for standard model/tool cycles.
- Middleware for guardrails, logging, approvals and limits.
- LangGraph directly for complex stateful workflows and durable orchestration.

---

## 8. Hands-on exercises

1. **Provider abstraction:** Initialize an OpenAI model using `init_chat_model`. Move provider and model name into environment variables. Invoke the model.
2. **Prompt pipeline:** Create a `ChatPromptTemplate` with `{domain}` and `{topic}` variables. Compose it with the model and `StrOutputParser` using `|`.
3. **Runnable batch:** Pass five topics to `chain.batch()` and print each response.
4. **Tool calling:** Create a `get_exchange_rate` or `calculate_emi` tool. Bind it to the model and inspect the returned tool-call request.
5. **Agent:** Create an agent with two tools, such as a calculator and FAQ lookup. Ask a question requiring one tool and inspect the message history.
6. **Middleware policy:** Add a pre-model policy that blocks requests containing credentials. Add a separate authorization check inside a sensitive tool.

---

## 9. Key takeaways

- LangChain provides high-level building blocks for models, prompts, tools, retrieval and agents.
- LangGraph provides stateful graph execution and runtime capabilities.
- `init_chat_model` provides a common model interface across supported providers.
- Messages preserve role and conversation structure.
- Prompt templates make instructions reusable and parameterized.
- Parsers and structured output turn model responses into application-friendly data.
- Runnables and `|` compose linear pipelines.
- `bind_tools` exposes tool schemas; it does not itself run the complete tool loop.
- `create_agent` provides a standard tool-using agent loop.
- Middleware adds control around execution steps; use application-side checks for security-critical policies.

## References

- LangChain documentation: https://docs.langchain.com/
- LangChain chat models: https://docs.langchain.com/oss/python/langchain/models
- LangChain agents: https://docs.langchain.com/oss/python/langchain/agents
- LangChain middleware: https://docs.langchain.com/oss/python/langchain/middleware
- LangGraph documentation: https://docs.langchain.com/oss/python/langgraph/overview
- OpenAI integration: https://docs.langchain.com/oss/python/integrations/chat/openai

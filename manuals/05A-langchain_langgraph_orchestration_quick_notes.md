# LangChain and LangGraph — Quick Notes

## 1. Why an orchestration framework?

A model API call handles a prompt and response. Real applications also need prompt management, tools, retrieval, structured output, state, retries, guardrails, tracing and multi-step workflows.

| Component | Role |
|---|---|
| LangChain | High-level framework for models, prompts, tools, retrieval and agents |
| LangGraph | Stateful runtime for graph-based workflows, branching, loops, checkpoints and agent execution |

**Mental model:** LangChain supplies useful building blocks and abstractions; LangGraph provides the runtime/control-flow model for stateful execution. Modern LangChain agents use LangGraph runtime capabilities.

## 2. `init_chat_model` and provider-agnostic models

`init_chat_model` creates a chat model through a common LangChain interface.

```bash
pip install -U langchain langgraph langchain-openai python-dotenv
```

`.env`:

```text
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4.1-mini
```

Python:

```python
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

model = init_chat_model(
    os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    model_provider="openai",
    temperature=0
)

response = model.invoke("Explain RAG briefly.")
print(response.content)
```

Change provider/model configuration without rewriting the basic `invoke` call. Provider features and parameters are not perfectly identical, so test tool calling, structured output and multimodal support when switching.

| Method | Purpose |
|---|---|
| `invoke()` | One input, one result |
| `stream()` | Stream response chunks |
| `batch()` | Process multiple inputs |
| `ainvoke()` | Async invocation |
| `astream()` | Async streaming |

## 3. Messages, prompt templates and output parsers

**Messages** preserve roles and content:

- System: assistant behavior and constraints.
- Human: user request.
- AI: assistant response.
- Tool: tool execution result.

```python
from langchain_core.messages import SystemMessage, HumanMessage

messages = [
    SystemMessage(content="You are a concise AI tutor."),
    HumanMessage(content="Explain embeddings.")
]
response = model.invoke(messages)
```

**Prompt templates** make prompts reusable:

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a {domain} assistant."),
    ("human", "Explain {topic} briefly.")
])

messages = prompt.invoke({"domain": "banking", "topic": "RAG"})
```

**Output parsers** convert model output into a useful representation:

```python
from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()
text = parser.invoke(response)
```

For structured data, use schema-based output such as `model.with_structured_output(PydanticModel)` when supported, and validate business rules separately.

## 4. Runnable / pipe composition

Runnable components share a common interface. The `|` operator passes each component's output to the next.

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_template(
    "Explain {topic} in three bullet points."
)

chain = prompt | model | StrOutputParser()

answer = chain.invoke({"topic": "vector search"})
print(answer)
```

```mermaid
flowchart LR
    A[Input dictionary] --> B[Prompt] --> C[Model] --> D[Parser] --> E[Text output]
```

- `invoke`: one request.
- `batch`: multiple independent requests.
- `stream`: incremental output.

Use Runnables for mostly linear pipelines. Use agents or LangGraph when execution requires tool loops, branching or shared state.

## 5. Binding tools and `create_agent`

A **tool** is a typed function an agent can call, such as a calculator, FAQ search, database query or API operation.

```python
from langchain.tools import tool

@tool
def lookup_faq(topic: str) -> str:
    """Look up an approved general banking FAQ by topic."""
    faq = {
        "card": "Report a lost card immediately using official bank channels.",
        "statement": "Statements are available through official digital banking channels."
    }
    return faq.get(topic.lower(), "No matching approved FAQ was found.")
```

**Bind tools:**

```python
model_with_tools = model.bind_tools([lookup_faq])
response = model_with_tools.invoke("Find the FAQ about a lost card.")
```

`bind_tools` exposes tool schemas to the model. It does not automatically execute tools or manage the full tool loop.

**Create an agent:**

```python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[lookup_faq],
    system_prompt="Answer using approved FAQ information. Do not invent bank policies."
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "Find the lost card FAQ."}]
})
```

```mermaid
flowchart TD
    A[User] --> B[Model]
    B --> C{Tool call?}
    C -- Yes --> D[Execute tool]
    D --> B
    C -- No --> E[Final answer]
```

| `bind_tools` | `create_agent` |
|---|---|
| Makes tool definitions available to the model | Creates a tool-using agent |
| Application handles execution loop | Agent manages model/tool cycle |
| Useful for custom loops | Useful for standard agent workflows |

Always validate tool arguments and enforce authorization inside the tool or service. Do not rely on the model to enforce access control.

## 6. Middleware: step-by-step control

Middleware inserts application logic at points in an agent's lifecycle.

Typical uses:

- Input validation and guardrails.
- Logging and tracing.
- Tool authorization and argument checks.
- Retry/error handling.
- Iteration limits.
- Human approval.
- Output validation.

```mermaid
flowchart TD
    A[Request] --> B[Input checks]
    B --> C[Model]
    C --> D{Tool call?}
    D -- Yes --> E[Tool policy checks]
    E --> F[Execute tool]
    F --> C
    D -- No --> G[Output checks]
    G --> H[Response]
```

| Prompt instructions | Middleware |
|---|---|
| Tell the model how to behave | Application code controls execution |
| Useful for tone and task guidance | Useful for validation, limits and approvals |
| Model may not follow them | Can enforce deterministic checks |

**Security rule:** A prompt saying “do not transfer money without approval” is not enough. Enforce approval in application logic before the transfer tool executes.

Middleware interfaces and hook names are version-dependent. Use the documented middleware API for the installed LangChain version; do not copy conceptual pseudocode as executable code.

## Summary

- **LangChain:** model, prompt, tool, retrieval and agent abstractions.
- **LangGraph:** stateful orchestration runtime.
- **`init_chat_model`:** common chat-model initialization interface.
- **Messages:** role-aware conversation structure.
- **Prompt templates:** reusable parameterized instructions.
- **Output parsers:** convert responses to application-ready forms.
- **Runnables / `|`:** compose linear processing steps.
- **`bind_tools`:** expose tool schemas to a model.
- **`create_agent`:** manage a standard model/tool execution loop.
- **Middleware:** add validation, policy, logging, limits and approval around execution.

## References

- https://docs.langchain.com/
- https://docs.langchain.com/oss/python/langchain/models
- https://docs.langchain.com/oss/python/langchain/agents
- https://docs.langchain.com/oss/python/langchain/middleware
- https://docs.langchain.com/oss/python/langgraph/overview

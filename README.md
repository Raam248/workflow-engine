# Workflow Engine

A lightweight workflow/graph execution engine built with FastAPI. Think of it as a simplified version of LangGraph - you define nodes (functions), connect them with edges, and the engine handles the execution flow including loops and conditional branching.

## What It Does

This engine lets you:
- Define workflows as a graph of connected nodes
- Each node runs a function that transforms a shared state
- Support conditional branching (go to different nodes based on state)
- Handle loops (repeat nodes until conditions are met)
- Track execution with detailed logs
- Access everything via clean REST APIs

## Quick Start

### Installation

```bash
# clone/download the repo
cd workflow-engine

# install dependencies
pip install -r requirements.txt
```

### Run the Demo

See the engine in action without any API calls:

```bash
python demo.py
```

This runs a code review workflow that:
1. Extracts functions from code
2. Checks complexity metrics
3. Detects issues
4. Suggests improvements
5. Applies fixes
6. Loops back if quality score < 75 (max 3 iterations)

### Start the API Server

```bash
uvicorn app.main:app --reload
```

Then visit http://localhost:8000/docs for the interactive API documentation.

## Architecture

### Core Components

**WorkflowGraph** - The main graph engine that holds nodes and edges
- Nodes are Python functions that take and return a `WorkflowState`
- Edges connect nodes, optionally with conditions
- Executes nodes sequentially following edges until no more nodes

**WorkflowState** - Shared state dictionary that flows between nodes
- Simple key-value store
- Each node can read from and write to it
- Gets passed through the entire workflow

**Tool Registry** - Simple registry for callable functions
- Register tools with names
- Nodes can call registered tools
- Makes it easy to reuse logic across workflows

**Storage** - In-memory storage for graphs and runs
- Stores created graphs by ID
- Saves execution results (state + logs)
- Could swap for DB later if needed

## Example Workflow: Code Review

The included code review workflow demonstrates all key features:

```python
# nodes
extract -> complexity -> issues -> suggestions -> fixes
                                                   |
                                                   v
                                    (loop back if quality < 75)
```

Each node:
- **extract** - finds function definitions, counts lines
- **complexity** - measures nesting depth  
- **issues** - detects common problems (TODOs, long files, deep nesting)
- **suggestions** - generates improvement recommendations
- **fixes** - simulates applying fixes (improves quality score)

The workflow loops back from `fixes` to `issues` if quality score is below 75 and we haven't done 3 iterations yet.

## API Usage

### 1. Create a Graph

First you need to register your tools (if using the API approach):

```python
from app.tools import tool_registry
from app.workflows.code_review import register_code_review_tools

register_code_review_tools()
```

Then create a graph via API:

```bash
POST /graph/create
{
  "nodes": {
    "extract": "extract_functions",
    "complexity": "check_complexity",
    "issues": "detect_issues",
    "suggestions": "suggest_improvements",
    "fixes": "apply_fixes"
  },
  "edges": {
    "extract": "complexity",
    "complexity": "issues",
    "issues": "suggestions",
    "suggestions": "fixes"
  }
}
```

Response:
```json
{
  "graph_id": "abc-123-def",
  "message": "Graph created successfully"
}
```

**Note**: This simple API doesn't support conditional edges yet. For those, use the programmatic approach (see demo.py).

### 2. Run the Graph

```bash
POST /graph/run
{
  "graph_id": "abc-123-def",
  "initial_state": {
    "code": "def hello():\n    print('hi')",
    "iteration": 0
  }
}
```

Response:
```json
{
  "run_id": "run-456",
  "final_state": {
    "functions": ["hello"],
    "quality_score": 85,
    "suggestions": [...]
  },
  "logs": [...]
}
```

### 3. Get Run State

```bash
GET /graph/state/{run_id}
```

Returns the full state and execution logs for a completed run.

## Programmatic Usage

You can also build and run graphs directly in Python (better for complex workflows):

```python
from app.engine import WorkflowGraph, WorkflowState

# create graph
graph = WorkflowGraph()

# add nodes
def step1(state: WorkflowState) -> WorkflowState:
    state.set("value", 10)
    return state

def step2(state: WorkflowState) -> WorkflowState:
    val = state.get("value")
    state.set("value", val * 2)
    return state

graph.add_node("step1", step1)
graph.add_node("step2", step2)

# connect them
graph.add_edge("step1", "step2")

# run it
initial = WorkflowState(data={})
final, logs = graph.execute(initial)

print(final.get("value"))  # prints 20
```

### Adding Conditionals

```python
# add a choice node
graph.add_node("step3", step3_func)

# conditional edges
def go_left(state: WorkflowState) -> bool:
    return state.get("value") > 15

def go_right(state: WorkflowState) -> bool:
    return state.get("value") <= 15

graph.add_edge("step2", "step3", condition=go_left)
graph.add_edge("step2", "other_node", condition=go_right)
```

### Adding Loops

```python
# loop back if condition met
def should_continue(state: WorkflowState) -> bool:
    return state.get("count", 0) < 5

graph.add_edge("last_step", "first_step", condition=should_continue)
```

The engine has a max iteration limit (default 100) to prevent infinite loops.

## What's Supported

✅ **Nodes** - Python functions that transform state  
✅ **Edges** - Connect nodes in sequence  
✅ **Branching** - Conditional edges based on state  
✅ **Loops** - Cycle back to earlier nodes with conditions  
✅ **State Management** - Shared dict that flows through workflow  
✅ **Execution Logs** - Track what happened and when  
✅ **REST API** - Create and run graphs via HTTP  
✅ **Tool Registry** - Reusable function library  

## What Could Be Better

Given more time, here's what I'd add:

- **Parallel execution** - run independent nodes concurrently with asyncio
- **Persistent storage** - use SQLite/Postgres instead of in-memory dicts
- **WebSocket streaming** - stream execution logs in real-time
- **Better graph validation** - check for cycles, unreachable nodes, etc
- **Rich edge conditions** - support multiple conditions per edge, priorities
- **Workflow templates** - save/load graph definitions as JSON
- **Error handling** - retry logic, fallback nodes, better error states
- **Monitoring** - metrics, timing, execution statistics
- **Graph visualization** - auto-generate diagrams from graphs
- **More example workflows** - data pipelines, content generation, etc

## Project Structure

```
workflow-engine/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app + endpoints
│   ├── engine.py        # Core graph engine
│   ├── tools.py         # Tool registry
│   ├── storage.py       # In-memory storage
│   └── workflows/
│       ├── __init__.py
│       └── code_review.py   # Example workflow
├── demo.py              # Standalone demo script
├── requirements.txt
└── README.md
```

## Why This Approach?

I kept things intentionally simple and focused on clarity:

- **No overcomplicated abstractions** - just functions and dicts
- **Easy to understand** - read the code and see what it does
- **Flexible** - both API and programmatic usage
- **Practical** - includes a real working example
- **Extensible** - easy to add new features without rewriting core logic

The goal was to show clean Python structure, solid API design, and understanding of state-based workflows - not to build every possible feature.

## Testing

Run the demo to verify everything works:

```bash
python demo.py
```

You should see the workflow execute and output the final quality score, issues found, and suggestions.

To test the API:

```bash
# start server
uvicorn app.main:app --reload

# in another terminal, make requests
curl -X POST http://localhost:8000/graph/create -H "Content-Type: application/json" -d '{...}'
```

## License

Free to use for the internship assignment evaluation.

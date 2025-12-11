"""
Basic tests for the workflow engine
Run with: python tests.py
"""

from app.engine import WorkflowGraph, WorkflowState
from app.tools import ToolRegistry
from app.storage import Storage


def test_simple_workflow():
    """Test basic sequential workflow"""
    print("Testing simple workflow...")
    
    graph = WorkflowGraph()
    
    def add_ten(state: WorkflowState) -> WorkflowState:
        val = state.get("value", 0)
        state.set("value", val + 10)
        return state
    
    def multiply_two(state: WorkflowState) -> WorkflowState:
        val = state.get("value", 0)
        state.set("value", val * 2)
        return state
    
    graph.add_node("add", add_ten)
    graph.add_node("multiply", multiply_two)
    graph.add_edge("add", "multiply")
    
    initial = WorkflowState(data={"value": 5})
    final, logs = graph.execute(initial)
    
    assert final.get("value") == 30, f"Expected 30, got {final.get('value')}"
    assert len(logs) == 4, "Expected 4 log entries (2 nodes * 2 logs each)"
    print("  ✓ Simple workflow passed")


def test_conditional_branching():
    """Test conditional edges"""
    print("Testing conditional branching...")
    
    graph = WorkflowGraph()
    
    def start(state: WorkflowState) -> WorkflowState:
        state.set("initialized", True)
        return state
    
    def high_path(state: WorkflowState) -> WorkflowState:
        state.set("path", "high")
        return state
    
    def low_path(state: WorkflowState) -> WorkflowState:
        state.set("path", "low")
        return state
    
    graph.add_node("start", start)
    graph.add_node("high", high_path)
    graph.add_node("low", low_path)
    
    # test high path
    graph.add_edge("start", "high", condition=lambda s: s.get("value", 0) > 50)
    graph.add_edge("start", "low", condition=lambda s: s.get("value", 0) <= 50)
    
    initial = WorkflowState(data={"value": 75})
    final, _ = graph.execute(initial)
    
    assert final.get("path") == "high", "Should have taken high path"
    print("  ✓ Conditional branching passed")


def test_loop():
    """Test loop with exit condition"""
    print("Testing loop...")
    
    graph = WorkflowGraph()
    
    def increment(state: WorkflowState) -> WorkflowState:
        count = state.get("count", 0)
        state.set("count", count + 1)
        return state
    
    graph.add_node("inc", increment)
    
    # loop back if count < 5
    graph.add_edge("inc", "inc", condition=lambda s: s.get("count", 0) < 5)
    
    initial = WorkflowState(data={"count": 0})
    final, logs = graph.execute(initial)
    
    assert final.get("count") == 5, f"Expected count=5, got {final.get('count')}"
    print("  ✓ Loop passed")


def test_tool_registry():
    """Test tool registration and calling"""
    print("Testing tool registry...")
    
    registry = ToolRegistry()
    
    def my_tool(x, y):
        return x + y
    
    registry.register("add", my_tool)
    
    assert registry.has_tool("add"), "Tool should be registered"
    assert not registry.has_tool("nonexistent"), "Tool should not exist"
    
    result = registry.call("add", 5, 3)
    assert result == 8, f"Expected 8, got {result}"
    
    tools = registry.list_tools()
    assert "add" in tools, "Tool should be in list"
    
    print("  ✓ Tool registry passed")


def test_storage():
    """Test storage operations"""
    print("Testing storage...")
    
    storage = Storage()
    
    # create and save a graph
    graph = WorkflowGraph()
    graph_id = storage.save_graph(graph)
    
    # retrieve it
    retrieved = storage.get_graph(graph_id)
    assert retrieved is not None, "Graph should be retrieved"
    assert retrieved.graph_id == graph_id, "Graph IDs should match"
    
    # save a run
    run_id = storage.create_run_id()
    state = WorkflowState(data={"test": "value"})
    storage.save_run(run_id, graph_id, state, [])
    
    # retrieve run
    run_data = storage.get_run(run_id)
    assert run_data is not None, "Run should be retrieved"
    assert run_data["run_id"] == run_id, "Run IDs should match"
    
    print("  ✓ Storage passed")


def run_all_tests():
    print("\n=== Running Tests ===\n")
    
    try:
        test_simple_workflow()
        test_conditional_branching()
        test_loop()
        test_tool_registry()
        test_storage()
        
        print("\n✅ All tests passed!\n")
        return True
    
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

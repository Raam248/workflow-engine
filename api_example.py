"""
Example of using the workflow engine via programmatic API
Shows how to register tools and create workflows without HTTP calls
"""

from app.engine import WorkflowGraph, WorkflowState
from app.storage import storage
from app.workflows.code_review import register_code_review_tools, create_code_review_graph


def example_custom_workflow():
    """Create a custom workflow from scratch"""
    print("=== Custom Workflow Example ===\n")
    
    graph = WorkflowGraph()
    
    # define some simple data processing nodes
    def load_data(state: WorkflowState) -> WorkflowState:
        # simulate loading data
        state.update({
            "data": [1, 2, 3, 4, 5],
            "loaded": True
        })
        return state
    
    def process_data(state: WorkflowState) -> WorkflowState:
        data = state.get("data", [])
        # double each value
        processed = [x * 2 for x in data]
        state.update({
            "data": processed,
            "processed": True
        })
        return state
    
    def validate_data(state: WorkflowState) -> WorkflowState:
        data = state.get("data", [])
        is_valid = len(data) > 0 and all(isinstance(x, int) for x in data)
        state.update({
            "valid": is_valid,
            "count": len(data)
        })
        return state
    
    # build the graph
    graph.add_node("load", load_data)
    graph.add_node("process", process_data)
    graph.add_node("validate", validate_data)
    
    graph.add_edge("load", "process")
    graph.add_edge("process", "validate")
    
    # save to storage
    graph_id = storage.save_graph(graph)
    print(f"Created graph: {graph_id}\n")
    
    # run it
    initial = WorkflowState(data={})
    final, logs = graph.execute(initial)
    
    print("Results:")
    print(f"  Data: {final.get('data')}")
    print(f"  Valid: {final.get('valid')}")
    print(f"  Count: {final.get('count')}")
    
    # save the run
    run_id = storage.create_run_id()
    storage.save_run(run_id, graph_id, final, logs)
    print(f"\nSaved run: {run_id}")


def example_code_review():
    """Use the predefined code review workflow"""
    print("\n=== Code Review Workflow Example ===\n")
    
    # register the code review tools
    register_code_review_tools()
    
    # create the graph
    graph = create_code_review_graph()
    graph_id = storage.save_graph(graph)
    
    # some messy code to review
    code_sample = """
def badly_nested():
    if True:
        if True:
            if True:
                if True:
                    if True:
                        return "too deep"
"""
    
    # run the workflow
    initial = WorkflowState(data={
        "code": code_sample,
        "iteration": 0
    })
    
    final, logs = graph.execute(initial)
    
    print("Analysis Results:")
    print(f"  Quality Score: {final.get('quality_score')}")
    print(f"  Issues: {final.get('issue_count')}")
    print(f"  Iterations: {final.get('iteration')}")
    print(f"\n  Top Issues:")
    for issue in final.get('issues', [])[:3]:
        print(f"    • {issue}")


def example_with_conditionals():
    """Workflow with branching logic"""
    print("\n=== Conditional Workflow Example ===\n")
    
    graph = WorkflowGraph()
    
    def check_value(state: WorkflowState) -> WorkflowState:
        state.set("checked", True)
        return state
    
    def high_handler(state: WorkflowState) -> WorkflowState:
        val = state.get("value", 0)
        state.update({
            "result": f"High value: {val}",
            "category": "high"
        })
        return state
    
    def low_handler(state: WorkflowState) -> WorkflowState:
        val = state.get("value", 0)
        state.update({
            "result": f"Low value: {val}",
            "category": "low"
        })
        return state
    
    graph.add_node("check", check_value)
    graph.add_node("high", high_handler)
    graph.add_node("low", low_handler)
    
    # conditional branching
    graph.add_edge("check", "high", condition=lambda s: s.get("value", 0) >= 50)
    graph.add_edge("check", "low", condition=lambda s: s.get("value", 0) < 50)
    
    # test with high value
    initial = WorkflowState(data={"value": 85})
    final, _ = graph.execute(initial)
    
    print(f"Input: {initial.get('value')}")
    print(f"Result: {final.get('result')}")
    print(f"Category: {final.get('category')}")


if __name__ == "__main__":
    example_custom_workflow()
    example_code_review()
    example_with_conditionals()
    
    print("\n✅ All examples completed!\n")

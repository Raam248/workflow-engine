#!/usr/bin/env python3
"""
Quick demo script for the code review workflow
Run this to see the engine in action without hitting the API
"""

from app.workflows.code_review import create_code_review_graph
from app.engine import WorkflowState

# sample code to review
sample_code = """
def calculate_total(items):
    total = 0
    for item in items:
        if item['active']:
            if item['discounted']:
                if item['special_offer']:
                    total += item['price'] * 0.5
                else:
                    total += item['price'] * 0.8
            else:
                total += item['price']
    return total

def process_order(order):
    # TODO: add validation
    items = order['items']
    return calculate_total(items)

def send_email(address, content):
    print(f"Sending to {address}")
    # FIXME: implement actual email sending
    pass
"""

def run_demo():
    print("=== Code Review Workflow Demo ===\n")
    
    # create the graph
    graph = create_code_review_graph()
    print(f"Created graph with {len(graph.nodes)} nodes")
    print(f"Nodes: {list(graph.nodes.keys())}\n")
    
    # setup initial state with code to review
    initial_state = WorkflowState(data={
        "code": sample_code,
        "iteration": 0
    })
    
    print("Running workflow...\n")
    
    # execute
    final_state, logs = graph.execute(initial_state)
    
    # show results
    print("=== Execution Complete ===\n")
    print(f"Total steps executed: {len(logs) // 2}\n")  # divide by 2 since we log start+complete
    
    print("Final State:")
    print(f"  Functions found: {final_state.get('functions')}")
    print(f"  Line count: {final_state.get('line_count')}")
    print(f"  Max nesting: {final_state.get('max_nesting')}")
    print(f"  Quality score: {final_state.get('quality_score')}")
    print(f"  Iterations: {final_state.get('iteration')}")
    print(f"\n  Issues found:")
    for issue in final_state.get('issues', []):
        print(f"    - {issue}")
    print(f"\n  Suggestions:")
    for suggestion in final_state.get('suggestions', []):
        print(f"    - {suggestion}")
    
    print("\n=== Execution Log ===")
    for log in logs:
        if log.action == "complete":
            print(f"  ✓ {log.node}")

if __name__ == "__main__":
    run_demo()

# Code Review Mini-Agent - example workflow
# This demonstrates: nodes, edges, loops, and conditional branching

import re
from app.engine import WorkflowGraph, WorkflowState
from app.tools import tool_registry


# Tool functions for code review workflow
def extract_functions(state_data):
    """Extract function definitions from code"""
    code = state_data.get("code", "")
    
    # simple regex to find function definitions
    # works for python-style functions
    pattern = r'def\s+(\w+)\s*\([^)]*\):'
    functions = re.findall(pattern, code)
    
    # count lines too
    lines = len(code.split('\n'))
    
    return {
        "functions": functions,
        "function_count": len(functions),
        "line_count": lines,
        "extracted": True
    }


def check_complexity(state_data):
    """Check code complexity metrics"""
    code = state_data.get("code", "")
    functions = state_data.get("functions", [])
    
    # simple complexity check - count nested blocks
    indent_levels = []
    for line in code.split('\n'):
        stripped = line.lstrip()
        if stripped:
            indent = len(line) - len(stripped)
            indent_levels.append(indent // 4)  # assuming 4-space indents
    
    max_indent = max(indent_levels) if indent_levels else 0
    avg_indent = sum(indent_levels) / len(indent_levels) if indent_levels else 0
    
    return {
        "max_nesting": max_indent,
        "avg_nesting": round(avg_indent, 2),
        "complexity_checked": True
    }


def detect_issues(state_data):
    """Detect common code issues"""
    code = state_data.get("code", "")
    issues = []
    
    # look for common issues
    if "TODO" in code or "FIXME" in code:
        issues.append("Found TODO/FIXME comments")
    
    if len(code.split('\n')) > 100:
        issues.append("File is quite long (>100 lines)")
    
    if state_data.get("max_nesting", 0) > 4:
        issues.append(f"Deep nesting detected (max: {state_data['max_nesting']})")
    
    if state_data.get("function_count", 0) > 10:
        issues.append(f"Many functions in one file ({state_data['function_count']})")
    
    # basic quality score (higher is better)
    quality_score = 100
    quality_score -= len(issues) * 15
    quality_score -= min(state_data.get("max_nesting", 0) * 5, 30)
    
    return {
        "issues": issues,
        "issue_count": len(issues),
        "quality_score": max(quality_score, 0)  # don't go negative
    }


def suggest_improvements(state_data):
    """Generate improvement suggestions"""
    issues = state_data.get("issues", [])
    suggestions = []
    
    if "Deep nesting" in str(issues):
        suggestions.append("Consider extracting nested logic into separate functions")
    
    if "quite long" in str(issues):
        suggestions.append("Split file into smaller modules")
    
    if "Many functions" in str(issues):
        suggestions.append("Group related functions into classes or separate files")
    
    if "TODO" in str(issues):
        suggestions.append("Address TODO/FIXME comments before merging")
    
    # if no specific issues, give general advice
    if not suggestions:
        suggestions.append("Code looks good - consider adding docstrings if missing")
    
    iteration = state_data.get("iteration", 0) + 1
    
    return {
        "suggestions": suggestions,
        "iteration": iteration,
        "suggestions_generated": True
    }


def apply_fixes(state_data):
    """Simulate applying simple fixes"""
    quality_score = state_data.get("quality_score", 0)
    iteration = state_data.get("iteration", 0)
    
    # each iteration improves quality a bit
    improvement = 10 + (iteration * 2)
    new_score = min(quality_score + improvement, 100)
    
    return {
        "quality_score": new_score,
        "fixes_applied": True
    }


# register all tools
def register_code_review_tools():
    tool_registry.register("extract_functions", extract_functions)
    tool_registry.register("check_complexity", check_complexity)
    tool_registry.register("detect_issues", detect_issues)
    tool_registry.register("suggest_improvements", suggest_improvements)
    tool_registry.register("apply_fixes", apply_fixes)


def create_code_review_graph():
    """Build the code review workflow graph with looping"""
    graph = WorkflowGraph()
    
    # define node functions that wrap our tools
    def extract_node(state: WorkflowState) -> WorkflowState:
        result = extract_functions(state.data)
        state.update(result)
        return state
    
    def complexity_node(state: WorkflowState) -> WorkflowState:
        result = check_complexity(state.data)
        state.update(result)
        return state
    
    def issues_node(state: WorkflowState) -> WorkflowState:
        result = detect_issues(state.data)
        state.update(result)
        return state
    
    def suggestions_node(state: WorkflowState) -> WorkflowState:
        result = suggest_improvements(state.data)
        state.update(result)
        return state
    
    def fixes_node(state: WorkflowState) -> WorkflowState:
        result = apply_fixes(state.data)
        state.update(result)
        return state
    
    # add nodes to graph
    graph.add_node("extract", extract_node)
    graph.add_node("complexity", complexity_node)
    graph.add_node("issues", issues_node)
    graph.add_node("suggestions", suggestions_node)
    graph.add_node("fixes", fixes_node)
    
    # connect them in sequence
    graph.add_edge("extract", "complexity")
    graph.add_edge("complexity", "issues")
    graph.add_edge("issues", "suggestions")
    graph.add_edge("suggestions", "fixes")
    
    # loop back if quality isn't good enough (max 3 iterations)
    def should_loop(state: WorkflowState) -> bool:
        quality = state.get("quality_score", 0)
        iteration = state.get("iteration", 0)
        return quality < 75 and iteration < 3
    
    def should_exit(state: WorkflowState) -> bool:
        return not should_loop(state)
    
    # add conditional edges from fixes node
    graph.add_edge("fixes", "issues", condition=should_loop)  # loop back
    # no edge for exit case - workflow ends naturally
    
    return graph

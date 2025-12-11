# workflow engine - handles graph execution and state management
from typing import Dict, Any, Callable, Optional, List
from pydantic import BaseModel
from datetime import datetime
import uuid


class WorkflowState(BaseModel):
    """State object that gets passed between nodes"""
    data: Dict[str, Any] = {}
    
    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        self.data[key] = value
    
    def update(self, updates: Dict[str, Any]) -> None:
        # bulk update multiple keys at once
        self.data.update(updates)


class Node:
    # Each node wraps a function that transforms state
    def __init__(self, name: str, func: Callable[[WorkflowState], WorkflowState]):
        self.name = name
        self.func = func
    
    def execute(self, state: WorkflowState) -> WorkflowState:
        # just run the function and return updated state
        return self.func(state)


class Edge:
    """Edge connects two nodes, optionally with a condition"""
    def __init__(self, from_node: str, to_node: str, condition: Optional[Callable[[WorkflowState], bool]] = None):
        self.from_node = from_node
        self.to_node = to_node
        self.condition = condition  # None means always follow
    
    def should_follow(self, state: WorkflowState) -> bool:
        if self.condition is None:
            return True
        return self.condition(state)


class ExecutionLog(BaseModel):
    # simple log entry - tracks what happened when
    timestamp: str
    node: str
    action: str
    state_snapshot: Optional[Dict[str, Any]] = None


class WorkflowGraph:
    """The main graph - this is where everything comes together"""
    def __init__(self, graph_id: Optional[str] = None):
        self.graph_id = graph_id or str(uuid.uuid4())
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.start_node: Optional[str] = None
    
    def add_node(self, name: str, func: Callable[[WorkflowState], WorkflowState]) -> None:
        self.nodes[name] = Node(name, func)
        # first node added becomes start node by default
        if self.start_node is None:
            self.start_node = name
    
    def add_edge(self, from_node: str, to_node: str, condition: Optional[Callable[[WorkflowState], bool]] = None) -> None:
        # make sure both nodes exist before connecting them
        if from_node not in self.nodes:
            raise ValueError(f"Node '{from_node}' does not exist")
        if to_node not in self.nodes:
            raise ValueError(f"Node '{to_node}' does not exist")
        self.edges.append(Edge(from_node, to_node, condition))
    
    def set_start_node(self, node_name: str) -> None:
        if node_name not in self.nodes:
            raise ValueError(f"Node '{node_name}' does not exist")
        self.start_node = node_name
    
    def get_next_node(self, current_node: str, state: WorkflowState) -> Optional[str]:
        # look for edges leaving this node
        possible_edges = [e for e in self.edges if e.from_node == current_node]
        
        # return first edge whose condition passes (or has no condition)
        for edge in possible_edges:
            if edge.should_follow(state):
                return edge.to_node
        
        # no edges matched, we're done
        return None
    
    def execute(self, initial_state: WorkflowState, max_iterations: int = 100) -> tuple[WorkflowState, List[ExecutionLog]]:
        """Run the workflow from start to end"""
        if not self.start_node:
            raise ValueError("No start node defined")
        
        state = initial_state
        logs: List[ExecutionLog] = []
        current_node = self.start_node
        iterations = 0
        
        # keep going until we run out of nodes or hit max iterations
        while current_node and iterations < max_iterations:
            logs.append(ExecutionLog(
                timestamp=datetime.utcnow().isoformat(),
                node=current_node,
                action="start",
                state_snapshot=state.data.copy()
            ))
            
            # run the node
            node = self.nodes[current_node]
            state = node.execute(state)
            
            logs.append(ExecutionLog(
                timestamp=datetime.utcnow().isoformat(),
                node=current_node,
                action="complete",
                state_snapshot=state.data.copy()
            ))
            
            # figure out where to go next
            next_node = self.get_next_node(current_node, state)
            current_node = next_node
            iterations += 1
        
        # safety check - prevent infinite loops
        if iterations >= max_iterations:
            logs.append(ExecutionLog(
                timestamp=datetime.utcnow().isoformat(),
                node="system",
                action="max_iterations_reached",
                state_snapshot=state.data.copy()
            ))
        
        return state, logs


# Helper for loops - not strictly necessary but makes loop setup easier
class LoopNode:
    @staticmethod
    def create_loop_condition(
        condition_func: Callable[[WorkflowState], bool],
        loop_back_to: str,
        exit_to: str
    ) -> Callable[[WorkflowState], bool]:
        return condition_func

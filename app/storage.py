# In-memory storage for graphs and execution runs
# Could swap this out for a real DB later if needed

from typing import Dict, Optional
from app.engine import WorkflowGraph, WorkflowState, ExecutionLog
import uuid


class Storage:
    def __init__(self):
        # using dicts for now - simple and works
        self.graphs: Dict[str, WorkflowGraph] = {}
        self.runs: Dict[str, dict] = {}  # stores run state + logs
    
    def save_graph(self, graph: WorkflowGraph) -> str:
        self.graphs[graph.graph_id] = graph
        return graph.graph_id
    
    def get_graph(self, graph_id: str) -> Optional[WorkflowGraph]:
        return self.graphs.get(graph_id)
    
    def save_run(self, run_id: str, graph_id: str, state: WorkflowState, logs: list[ExecutionLog]) -> None:
        # store the complete execution info
        self.runs[run_id] = {
            "run_id": run_id,
            "graph_id": graph_id,
            "state": state,
            "logs": logs,
            "status": "completed"
        }
    
    def get_run(self, run_id: str) -> Optional[dict]:
        return self.runs.get(run_id)
    
    def create_run_id(self) -> str:
        return str(uuid.uuid4())


# singleton instance
storage = Storage()

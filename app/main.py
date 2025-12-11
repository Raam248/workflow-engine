from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.engine import WorkflowGraph, WorkflowState
from app.storage import storage
from app.tools import tool_registry

app = FastAPI(title="Workflow Engine API")


# request/response models
class GraphCreateRequest(BaseModel):
    nodes: Dict[str, str]  # node_name -> function_name
    edges: Dict[str, str]  # from_node -> to_node (simplified, no conditions for now)
    start_node: Optional[str] = None


class GraphCreateResponse(BaseModel):
    graph_id: str
    message: str


class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]


class GraphRunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    logs: list[Dict[str, Any]]


@app.get("/")
def root():
    return {"message": "Workflow Engine API - check /docs for endpoints"}


@app.post("/graph/create", response_model=GraphCreateResponse)
def create_graph(request: GraphCreateRequest):
    """Create a new workflow graph"""
    try:
        graph = WorkflowGraph()
        
        # add nodes - for now we'll use predefined tool functions
        for node_name, tool_name in request.nodes.items():
            if not tool_registry.has_tool(tool_name):
                raise HTTPException(
                    status_code=400,
                    detail=f"Tool '{tool_name}' not found in registry"
                )
            
            # wrap the tool in a node function
            tool_func = tool_registry.get(tool_name)
            def node_func(state: WorkflowState, func=tool_func) -> WorkflowState:
                # call the tool and update state with results
                result = func(state.data)
                if isinstance(result, dict):
                    state.update(result)
                return state
            
            graph.add_node(node_name, node_func)
        
        # connect nodes with edges
        for from_node, to_node in request.edges.items():
            graph.add_edge(from_node, to_node)
        
        # set custom start node if provided
        if request.start_node:
            graph.set_start_node(request.start_node)
        
        graph_id = storage.save_graph(graph)
        
        return GraphCreateResponse(
            graph_id=graph_id,
            message="Graph created successfully"
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating graph: {str(e)}")


@app.post("/graph/run", response_model=GraphRunResponse)
def run_graph(request: GraphRunRequest):
    """Execute a workflow graph"""
    graph = storage.get_graph(request.graph_id)
    if not graph:
        raise HTTPException(status_code=404, detail="Graph not found")
    
    try:
        # create initial state
        initial_state = WorkflowState(data=request.initial_state)
        
        # run the graph
        final_state, logs = graph.execute(initial_state)
        
        # save run results
        run_id = storage.create_run_id()
        storage.save_run(run_id, request.graph_id, final_state, logs)
        
        # convert logs to dict format for JSON response
        log_dicts = [log.model_dump() for log in logs]
        
        return GraphRunResponse(
            run_id=run_id,
            final_state=final_state.data,
            logs=log_dicts
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running graph: {str(e)}")


@app.get("/graph/state/{run_id}")
def get_run_state(run_id: str):
    """Get the state of a completed run"""
    run_data = storage.get_run(run_id)
    
    if not run_data:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return {
        "run_id": run_data["run_id"],
        "graph_id": run_data["graph_id"],
        "state": run_data["state"].data,
        "status": run_data["status"],
        "logs": [log.model_dump() for log in run_data["logs"]]
    }


@app.get("/tools")
def list_tools():
    """List all registered tools"""
    return {"tools": tool_registry.list_tools()}

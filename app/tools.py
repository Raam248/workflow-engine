# Simple registry to keep track of all available tools
from typing import Dict, Callable, Any


class ToolRegistry:
    """Manages a collection of callable tools/functions"""
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
    
    def register(self, name: str, func: Callable) -> None:
        # add a new tool to the registry
        self._tools[name] = func
    
    def get(self, name: str) -> Callable:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found")
        return self._tools[name]
    
    def call(self, name: str, *args, **kwargs) -> Any:
        # convenience method - get and call in one step
        tool = self.get(name)
        return tool(*args, **kwargs)
    
    def list_tools(self) -> list[str]:
        return list(self._tools.keys())
    
    def has_tool(self, name: str) -> bool:
        return name in self._tools


# global registry instance - use this throughout the app
tool_registry = ToolRegistry()

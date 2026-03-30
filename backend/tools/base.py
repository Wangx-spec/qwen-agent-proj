from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Type

try:
    import json5  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    json5 = None


class BaseTool:
    """Base class for all tools under backend/tools."""

    name: str = ""
    description: str = ""
    parameters: List[Dict[str, Any]] = []

    def call(self, params: Dict[str, Any], **kwargs: Any) -> str:
        raise NotImplementedError("Tool must implement call(params, **kwargs).")


class ToolRegistry:
    """In-memory registry for tool classes."""

    def __init__(self) -> None:
        self._tools: Dict[str, Type[BaseTool]] = {}

    def register(self, tool_cls: Type[BaseTool]) -> Type[BaseTool]:
        if not issubclass(tool_cls, BaseTool):
            raise TypeError(f"{tool_cls} must inherit from BaseTool.")
        if not tool_cls.name:
            raise ValueError(f"{tool_cls.__name__} must define a non-empty `name`.")
        self._tools[tool_cls.name] = tool_cls
        return tool_cls

    def get(self, tool_name: str) -> Optional[Type[BaseTool]]:
        return self._tools.get(tool_name)

    def create(self, tool_name: str) -> BaseTool:
        tool_cls = self.get(tool_name)
        if tool_cls is None:
            raise KeyError(f"Tool not found: {tool_name}")
        return tool_cls()

    def list_tools(self) -> List[Dict[str, Any]]:
        tool_list: List[Dict[str, Any]] = []
        for tool_name, tool_cls in self._tools.items():
            tool_list.append(
                {
                    "name": tool_name,
                    "description": tool_cls.description,
                    "parameters": tool_cls.parameters,
                }
            )
        return tool_list


registry = ToolRegistry()


def register_tool(name: Optional[str] = None) -> Callable[[Type[BaseTool]], Type[BaseTool]]:
    """Decorator for registering a tool class into default registry."""

    def decorator(tool_cls: Type[BaseTool]) -> Type[BaseTool]:
        if name:
            tool_cls.name = name
        return registry.register(tool_cls)

    return decorator


class ToolDispatcher:
    """Unified tool dispatcher with parse/validate/execute flow."""

    def __init__(self, tool_registry: Optional[ToolRegistry] = None) -> None:
        self.registry = tool_registry or registry

    def _parse_params(self, raw_params: Any) -> Dict[str, Any]:
        if raw_params is None:
            return {}
        if isinstance(raw_params, dict):
            return raw_params
        if isinstance(raw_params, str):
            text = raw_params.strip()
            if not text:
                return {}
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                if json5 is not None:
                    parsed = json5.loads(text)
                    if isinstance(parsed, dict):
                        return parsed
                raise ValueError("Tool params must be valid JSON object string.")
        raise TypeError("Tool params must be dict or JSON string.")

    def _validate_required(self, tool: BaseTool, params: Dict[str, Any]) -> None:
        required_fields = [
            item.get("name")
            for item in tool.parameters
            if item.get("required") is True and item.get("name")
        ]
        missing = [name for name in required_fields if name not in params]
        if missing:
            raise ValueError(f"Missing required params: {', '.join(missing)}")

    def dispatch(self, tool_name: str, raw_params: Any, **kwargs: Any) -> Dict[str, Any]:
        try:
            tool = self.registry.create(tool_name)
            params = self._parse_params(raw_params)
            self._validate_required(tool, params)
            result = tool.call(params=params, **kwargs)
            return {"ok": True, "tool": tool_name, "result": str(result)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "tool": tool_name, "error": str(exc)}
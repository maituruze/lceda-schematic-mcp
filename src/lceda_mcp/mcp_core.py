"""零依赖 MCP stdio 服务核心（JSON-RPC 2.0，协议版本 2025-06-18）。

只实现 MCP 服务端最常用的部分：initialize、ping、tools/list、tools/call。
这样 `pip install -e .` 不需要任何第三方依赖即可接入 stdio 宿主（Trae / Claude Code 等）；
需要 Streamable HTTP 时再安装可选依赖 `mcp`（`pip install -e ".[http]"`）。
"""
from __future__ import annotations

import inspect
import json
import sys
import traceback
import types
import typing
from dataclasses import dataclass
from typing import Any, Callable

PROTOCOL_VERSION = "2025-06-18"


@dataclass
class ToolSpec:
    name: str
    description: str
    input_schema: dict
    fn: Callable[..., Any]


def _schema_for_annotation(annotation: Any) -> dict:
    """把 Python 类型注解映射为 JSON Schema 片段（覆盖本项目用到的类型）。"""
    origin = typing.get_origin(annotation)
    args = typing.get_args(annotation)
    if origin in (typing.Union, types.UnionType):
        # 只处理 Optional[T] / T | None 的常见情形
        non_none = [arg for arg in args if arg is not type(None)]
        if len(non_none) == 1:
            return _schema_for_annotation(non_none[0])
        return {}
    if origin in (list, typing.List):
        item = _schema_for_annotation(args[0]) if args else {}
        return {"type": "array", "items": item}
    if origin in (dict, typing.Dict):
        return {"type": "object"}
    if annotation is str:
        return {"type": "string"}
    if annotation is int:
        return {"type": "integer"}
    if annotation is float:
        return {"type": "number"}
    if annotation is bool:
        return {"type": "boolean"}
    if annotation is list:
        return {"type": "array"}
    if annotation is dict:
        return {"type": "object"}
    return {}


def build_tool_spec(fn: Callable[..., Any]) -> ToolSpec:
    """由函数签名与 docstring 生成 MCP tools/list 所需的定义。"""
    signature = inspect.signature(fn)
    try:
        hints = typing.get_type_hints(fn)
    except Exception:
        hints = {}
    properties: dict[str, dict] = {}
    required: list[str] = []
    for name, param in signature.parameters.items():
        schema = _schema_for_annotation(hints.get(name, str))
        if param.default is inspect.Parameter.empty:
            required.append(name)
        else:
            schema = dict(schema)
            schema["default"] = param.default
        # 参数说明优先取 docstring 的 Args 段；未写时保留空描述
        properties[name] = schema
    description = inspect.getdoc(fn) or ""
    param_docs = _parse_arg_docs(description)
    for name, text in param_docs.items():
        if name in properties:
            properties[name]["description"] = text
    input_schema: dict[str, Any] = {"type": "object", "properties": properties}
    if required:
        input_schema["required"] = required
    return ToolSpec(name=fn.__name__, description=description, input_schema=input_schema, fn=fn)


def _parse_arg_docs(doc: str) -> dict[str, str]:
    """从 Google 风格 docstring 的 Args 段提取参数说明。"""
    result: dict[str, str] = {}
    lines = doc.splitlines()
    in_args = False
    current: str | None = None
    for line in lines:
        stripped = line.strip()
        if stripped in ("Args:", "参数:", "参数："):
            in_args = True
            continue
        if in_args:
            if not stripped:
                continue
            if stripped.endswith(":") and not line.startswith((" ", "\t")):
                break
            if ":" in stripped or "：" in stripped:
                sep = ":" if ":" in stripped else "："
                name = stripped.split(sep, 1)[0].strip()
                if name.isidentifier():
                    current = name
                    result[name] = stripped.split(sep, 1)[1].strip()
                    continue
            if current:
                result[current] = (result[current] + " " + stripped).strip()
    return result


class McpStdioServer:
    def __init__(self, tools: list[Callable[..., Any]], server_name: str, version: str, instructions: str = ""):
        self.tools = {spec.name: spec for spec in (build_tool_spec(fn) for fn in tools)}
        self.server_name = server_name
        self.version = version
        self.instructions = instructions

    # ---- JSON-RPC 处理 ----
    def handle_message(self, message: dict) -> dict | None:
        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params") or {}
        if method == "initialize":
            protocol = str(params.get("protocolVersion") or PROTOCOL_VERSION)
            return self._result(msg_id, {
                "protocolVersion": protocol,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": self.server_name, "version": self.version},
                "instructions": self.instructions,
            })
        if method == "ping":
            return self._result(msg_id, {})
        if method == "tools/list":
            return self._result(msg_id, {"tools": [
                {"name": spec.name, "description": spec.description, "inputSchema": spec.input_schema}
                for spec in self.tools.values()
            ]})
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments") or {}
            spec = self.tools.get(name)
            if spec is None:
                return self._error(msg_id, -32602, f"未知工具：{name}")
            if not isinstance(arguments, dict):
                return self._error(msg_id, -32602, "arguments 必须是对象")
            try:
                result = spec.fn(**arguments)
                return self._result(msg_id, self._tool_result(result))
            except TypeError as exc:
                return self._result(msg_id, self._tool_result({"ok": False, "error": {"code": "INVALID_ARGUMENTS", "message": str(exc)}}, is_error=True))
            except Exception as exc:  # noqa: BLE001
                traceback.print_exc(file=sys.stderr)
                return self._result(msg_id, self._tool_result({"ok": False, "error": {"code": type(exc).__name__, "message": str(exc)}}, is_error=True))
        if method in ("notifications/initialized", "notifications/cancelled"):
            return None
        if method == "resources/list":
            return self._result(msg_id, {"resources": []})
        if method == "prompts/list":
            return self._result(msg_id, {"prompts": []})
        if msg_id is None:
            return None
        return self._error(msg_id, -32601, f"Method not found: {method}")

    @staticmethod
    def _tool_result(result: Any, is_error: bool = False) -> dict:
        text = json.dumps(result, ensure_ascii=False, default=str)
        payload: dict[str, Any] = {"content": [{"type": "text", "text": text}], "isError": is_error}
        if isinstance(result, dict):
            payload["structuredContent"] = result
        return payload

    @staticmethod
    def _result(msg_id: Any, result: dict) -> dict:
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    @staticmethod
    def _error(msg_id: Any, code: int, message: str) -> dict:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}

    def serve_stdio(self) -> None:
        """按行读取 stdin 的 JSON-RPC 消息，向 stdout 写回响应。"""
        for raw in sys.stdin:
            line = raw.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError as exc:
                self._write({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}})
                continue
            if not isinstance(message, dict):
                self._write({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}})
                continue
            response = self.handle_message(message)
            if response is not None:
                self._write(response)

    @staticmethod
    def _write(payload: dict) -> None:
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, default=str) + "\n")
        sys.stdout.flush()


def serve_stdio(tools: list[Callable[..., Any]], server_name: str, version: str, instructions: str = "") -> None:
    McpStdioServer(tools=tools, server_name=server_name, version=version, instructions=instructions).serve_stdio()

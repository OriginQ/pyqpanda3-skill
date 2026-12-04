#!/usr/bin/env python3
"""mcp_client.py — MCP Streamable HTTP 客户端（API-only；自技能库 1.2.0 起不提供 CLI）

用法（由 AI/用户在 Python 代码中调用；本模块不打印业务数据）:
    import sys
    sys.path.insert(0, "<skill>/mcp_client")
    from mcp_client import MCPClient, MCPError, MCPConfigError, load_config, select_server

    servers = load_config("mcp_config.json")      # 配置不合法时抛 MCPConfigError
    name, cfg = select_server(servers)            # 多服务器时传 preferred
    client = MCPClient(cfg["url"], cfg["headers"])
    result = client.initialize()
    tools = client.list_tools()
    for item in client.call_tool("name", {...}):
        ...

依赖: requests（仅本模块需要；安装: pip install requests）。

数据通报走文件通道（channel/1）：调用方拿到 API 返回值后，应使用技能根
skill_channel.py 的 emit_result() 写入 UTF-8 结果文件，并只在 stdout/stderr
打印 ASCII 控制行；禁止把业务数据打印到 stdout。详见 SKILL.md「工具输出通道协议」。
"""

import json
import sys

import requests

if sys.version_info < (3, 9):
    sys.stderr.write("Error: Python 3.9+ required\n")
    sys.exit(1)


class MCPError(Exception):
    """MCP 协议层错误，包含 JSON-RPC 错误代码和消息"""
    def __init__(self, code, message, data=None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(f"[{code}] {message}")


class MCPConfigError(ValueError):
    """MCP 配置错误（load_config / select_server）"""


class MCPClient:
    """MCP Streamable HTTP 客户端

    通过 HTTP POST 与 MCP 服务器通信，使用 JSON-RPC 2.0 协议格式。
    支持普通 JSON 响应和流式 NDJSON 响应。
    """

    def __init__(self, url, headers=None):
        self.url = url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({
            "Content-Type": "application/json",
            # MCP Streamable HTTP 规范要求；部分服务端缺失该头时 tools/list 返回空
            "Accept": "application/json, text/event-stream",
        })
        if headers:
            self._session.headers.update(headers)
        self._next_id = 1
        self._initialized = False

    # ------------------------------------------------------------------
    # JSON-RPC 构建
    # ------------------------------------------------------------------

    def _next_request_id(self):
        rid = self._next_id
        self._next_id += 1
        return rid

    def _build_request(self, method, params=None):
        body = {
            "jsonrpc": "2.0",
            "id": self._next_request_id(),
            "method": method,
        }
        if params is not None:
            body["params"] = params
        return body

    def _build_notification(self, method, params=None):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        return body

    # ------------------------------------------------------------------
    # 底层 HTTP POST
    # ------------------------------------------------------------------

    def _post(self, body, stream=False):
        resp = self._session.post(self.url, json=body, stream=stream, timeout=30)
        resp.raise_for_status()
        return resp

    # ------------------------------------------------------------------
    # 响应解析（非 JSON 响应统一转为带单行摘要的 ValueError）
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(resp):
        try:
            return resp.json()
        except ValueError as e:
            body = " ".join(str(resp.text[:200]).split())
            raise ValueError(
                f"响应解析失败: 服务器返回非 JSON (HTTP {resp.status_code}) {body}"
            ) from e

    # ------------------------------------------------------------------
    # 普通请求（返回完整 JSON）
    # ------------------------------------------------------------------

    def _send_request(self, method, params=None):
        body = self._build_request(method, params)
        resp = self._post(body, stream=False)
        data = self._parse_json(resp)
        if "error" in data:
            err = data["error"]
            raise MCPError(err.get("code", 0), err.get("message", ""), err.get("data"))
        return data["result"]

    # ------------------------------------------------------------------
    # 流式请求（逐行 yield JSON-RPC 消息，适用于 NDJSON）
    # ------------------------------------------------------------------

    def _send_stream(self, method, params=None):
        body = self._build_request(method, params)
        resp = self._post(body, stream=True)
        content_type = resp.headers.get("Content-Type", "").lower()

        if "application/x-ndjson" in content_type:
            for line in resp.iter_lines(decode_unicode=True):
                if not line:
                    continue
                yield json.loads(line)
        else:
            data = self._parse_json(resp)
            if "error" in data:
                err = data["error"]
                raise MCPError(err.get("code", 0), err.get("message", ""), err.get("data"))
            yield data

    # ------------------------------------------------------------------
    # 通知（无响应）
    # ------------------------------------------------------------------

    def _send_notification(self, method, params=None):
        body = self._build_notification(method, params)
        try:
            self._session.post(self.url, json=body, timeout=5)
        except requests.RequestException:
            pass

    # ------------------------------------------------------------------
    # MCP 协议方法
    # ------------------------------------------------------------------

    def initialize(self):
        """执行 MCP 握手协议：发送 initialize 请求，再发送 notifications/initialized"""
        params = {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "mcp-client", "version": "1.0.0"},
        }
        result = self._send_request("initialize", params)
        self._send_notification("notifications/initialized")
        self._initialized = True
        return result

    def ping(self):
        return self._send_request("ping")

    def list_tools(self):
        if not self._initialized:
            self.initialize()
        return self._send_request("tools/list")

    def call_tool(self, name, arguments=None):
        if not self._initialized:
            self.initialize()
        params = {"name": name}
        if arguments is not None:
            params["arguments"] = arguments
        return self._send_stream("tools/call", params)

    def list_resources(self):
        if not self._initialized:
            self.initialize()
        return self._send_request("resources/list")

    def read_resource(self, uri):
        if not self._initialized:
            self.initialize()
        return self._send_request("resources/read", {"uri": uri})

    def list_prompts(self):
        if not self._initialized:
            self.initialize()
        return self._send_request("prompts/list")

    def get_prompt(self, name, arguments=None):
        if not self._initialized:
            self.initialize()
        params = {"name": name}
        if arguments is not None:
            params["arguments"] = arguments
        return self._send_request("prompts/get", params)


# ======================================================================
# 配置加载（API）
# ======================================================================

def load_config(config_path):
    """读取 MCP 配置 JSON，返回 {server_name: {"url": ..., "headers": ...}}。

    配置不合法时抛 MCPConfigError（ValueError 子类），不打印、不退出进程。
    """
    with open(config_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    servers = raw.get("mcpServers")
    if not servers:
        raise MCPConfigError("config missing 'mcpServers' field")

    parsed = {}
    for name, cfg in servers.items():
        transport = cfg.get("transport", "streamable-http")
        if transport != "streamable-http":
            raise MCPConfigError(f"unsupported transport '{transport}', only 'streamable-http'")
        if "url" not in cfg:
            raise MCPConfigError(f"server '{name}' missing 'url' field")
        parsed[name] = {
            "url": cfg["url"],
            "headers": cfg.get("headers", {}),
        }
    return parsed


def select_server(servers, preferred=None):
    """选择服务器，返回 (name, config)。

    多服务器且未指定 preferred 时抛 MCPConfigError。
    """
    if preferred:
        if preferred not in servers:
            raise MCPConfigError(
                f"server '{preferred}' not found; available: {list(servers.keys())}"
            )
        return preferred, servers[preferred]

    if len(servers) == 1:
        name = next(iter(servers))
        return name, servers[name]

    raise MCPConfigError(
        f"multiple servers configured {list(servers.keys())}; pass preferred"
    )


# ======================================================================
# 入口提示（API-only，不提供 CLI）
# ======================================================================

if __name__ == "__main__":
    sys.stderr.write(
        "mcp_client.py is an API-only module (CLI removed in skill 1.2.0); "
        "import MCPClient from your Python code. See SKILL.md.\n"
    )
    sys.exit(2)

"""阶段 7（U70/U71/U72/U73）离线冒烟：只验“不需要可执行外部依赖”的契约。

用法：
    .\\.venv\\Scripts\\python.exe runs\\u70-73\\smoke.py

设计：
- 不联网、不启真实 MCP server、不跑 claude/codex 命令、不弹托盘。
- 缺模块（如 channels 未写导致 enterprise_queue 无法 import）标记 SKIP/EXPECTED，不算 FAIL。
- 有 FAIL 返回 1，否则 0。
"""

from __future__ import annotations

import asyncio
import sys
import tempfile
import traceback
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

RESULTS = []


def check(unit: str, name: str, fn):
    try:
        detail = fn()
        RESULTS.append((unit, "PASS", name, detail))
    except ModuleNotFoundError as exc:
        RESULTS.append((unit, "EXPECTED", name, f"缺模块（等后续阶段）：{exc}"))
    except Exception as exc:  # noqa: BLE001
        RESULTS.append((unit, "FAIL", name, f"{type(exc).__name__}: {exc}"))
        traceback.print_exc()


# ---------------- U70 MCP ----------------
def u70_exception_hierarchy():
    from backend.modules.mcp.exceptions import (
        McpConnectionError,
        McpError,
        McpTimeoutError,
    )

    assert issubclass(McpConnectionError, McpError)
    assert issubclass(McpTimeoutError, McpConnectionError)
    d = McpTimeoutError("超时", {"server": "x"}).to_dict()
    assert "message" in d and "details" in d, d
    return f"to_dict keys={sorted(d)}"


def u70_validator_stdio_ok():
    from backend.modules.config.schema import McpServerConfig
    from backend.modules.mcp.validators import McpConfigValidator

    cfg = McpServerConfig(id="fs", name="fs", command="npx", args=["-y", "server-fs"])
    errors = McpConfigValidator().validate_server(cfg)
    assert errors == [], errors
    return "stdio 合法配置 → 0 条错误"


def u70_validator_stdio_missing_command():
    from backend.modules.config.schema import McpServerConfig
    from backend.modules.mcp.validators import McpConfigValidator

    errors = McpConfigValidator().validate_server(McpServerConfig(name="bad"))
    assert errors, "空配置本应报错"
    return f"缺 command → {len(errors)} 条：{errors[0][:40]}"


def u70_validator_http_missing_url():
    from backend.modules.config.schema import McpServerConfig
    from backend.modules.mcp.validators import McpConfigValidator

    cfg = McpServerConfig(name="remote", transport="streamable_http")
    errors = McpConfigValidator().validate_server(cfg)
    assert errors, "http 无 url 本应报错"
    return f"http 缺 url → {len(errors)} 条"


def u70_validator_tool_filter_name():
    from backend.modules.config.schema import McpServerConfig
    from backend.modules.mcp.validators import McpConfigValidator

    cfg = McpServerConfig(name="fs", command="npx", include_tools=["bad name!"])
    errors = McpConfigValidator().validate_server(cfg)
    assert errors, "非法工具名本应报错"
    return f"非法工具名 → {errors[0][:50]}"


def u70_client_singleton():
    from backend.modules.mcp.client import McpClientManager

    a = McpClientManager.get_instance()
    b = McpClientManager.get_instance()
    assert a is b
    return "get_instance() 单例一致"


def u70_wrapper_is_tool():
    from backend.modules.mcp.client import MCPToolWrapper
    from backend.modules.tools.base import Tool

    assert issubclass(MCPToolWrapper, Tool)
    return "MCPToolWrapper ⊂ Tool"


# ---------------- U71 external agents ----------------
def u71_registry_defaults():
    from backend.modules.external_agents.registry import ExternalAgentRegistry

    tmp = Path(tempfile.mkdtemp(prefix="ext-agents-"))
    reg = ExternalAgentRegistry(workspace=tmp)
    assert (tmp / "external_coding_tools.json").exists(), "默认配置文件未生成"
    names = [p.name for p in reg.list_profiles()]
    enabled, disabled = reg.describe_profiles()
    return f"profiles={names} enabled={enabled} disabled={disabled}"


def u71_registry_unknown_profile():
    from backend.modules.external_agents.registry import ExternalAgentRegistry

    tmp = Path(tempfile.mkdtemp(prefix="ext-agents-"))
    reg = ExternalAgentRegistry(workspace=tmp)
    try:
        reg.resolve_profile("no-such-agent")
    except Exception as exc:  # noqa: BLE001
        return f"未知 profile → {type(exc).__name__}"
    raise AssertionError("未知 profile 本应抛错")


def u71_routing_extract():
    from backend.modules.external_agents.routing import (
        extract_explicit_external_agent_request,
    )

    got = extract_explicit_external_agent_request("用 claude 帮我改一下配置")
    assert got is not None, "显式路由没识别"
    profile, task = got
    return f"profile={profile} task={task!r}"


def u71_cli_argv_and_timeout():
    from backend.modules.external_agents.adapters.cli import CliExternalAgentAdapter
    from backend.modules.external_agents.base import ExternalAgentProfile, ExternalAgentRequest

    adapter = CliExternalAgentAdapter()
    profile = ExternalAgentProfile(name="claude", type="cli", command="claude")
    ws = Path(tempfile.mkdtemp(prefix="ext-run-"))
    req = ExternalAgentRequest(
        task="hello", prompt="hello", workspace=ws, working_dir=ws
    )
    argv = adapter._build_argv("claude", profile, req, {})
    timeout = adapter._resolve_timeout(profile, req, 180)
    assert isinstance(argv, list) and argv, argv
    return f"argv={argv[:3]}… timeout={timeout}"


# ---------------- U72 cron ----------------
def u72_validate_schedule():
    from backend.modules.cron.service import CronService

    svc = CronService(db=None)
    ok = svc.validate_schedule("*/5 * * * *")
    bad = svc.validate_schedule("every 5 minutes")
    assert ok is True and bad is False
    return f"合法=True 非法=False"


def u72_next_run():
    from backend.modules.cron.service import CronService

    svc = CronService(db=None)
    base = datetime(2026, 1, 1, 10, 2)
    nxt = svc.calculate_next_run("*/5 * * * *", base_time=base)
    assert (nxt - base).total_seconds() == 180, nxt
    return f"10:02 → {nxt:%H:%M}"


def u72_types_roundtrip():
    from backend.modules.cron.types import CronJobInfo, JobStatus

    info = CronJobInfo(
        id="j1", name="n", schedule="*/5 * * * *", message="m", enabled=True
    )
    d = info.to_dict()
    assert d["id"] == "j1" and JobStatus.FAILED.value == "failed"
    return f"to_dict keys={sorted(d)}"


def u72_timezone():
    from backend.modules.cron.scheduler import _now_shanghai

    now = _now_shanghai()
    return f"tz={now.tzinfo} offset={now.utcoffset()}"


# ---------------- U73 messaging / tray ----------------
def u73_rate_limiter():
    from backend.modules.messaging.rate_limiter import RateLimiter

    async def run():
        rl = RateLimiter(rate=2, per=60)
        first = await rl.check("u1")
        second = await rl.check("u1")
        third = await rl.check("u1")
        rl.reset("u1")
        after = await rl.check("u1")
        return first, second, third, after, rl.get_stats()

    first, second, third, after, stats = asyncio.run(run())
    assert first[0] and second[0], (first, second)
    assert not third[0], third
    assert after[0], after
    return f"3rd denied={third[1]!r} stats_keys={sorted(stats)}"


def u73_queue_import():
    # 上游 import 顺序：channels.base 先于 messaging（app.py 亦然），否则循环导入
    import backend.modules.channels.base  # noqa: F401
    import backend.modules.messaging.enterprise_queue as q

    return f"queue classes={[n for n in dir(q) if n.endswith('Queue')]}"


def u73_tray_construct():
    from backend.modules.system.tray import SystemTray

    tray = SystemTray(window=None)
    return f"SystemTray ok, app_name={tray.app_name}"


def main() -> int:
    check("U70", "异常层级 + to_dict", u70_exception_hierarchy)
    check("U70", "validator: stdio 合法", u70_validator_stdio_ok)
    check("U70", "validator: stdio 缺 command", u70_validator_stdio_missing_command)
    check("U70", "validator: http 缺 url", u70_validator_http_missing_url)
    check("U70", "validator: 非法工具名", u70_validator_tool_filter_name)
    check("U70", "client 单例", u70_client_singleton)
    check("U70", "wrapper 继承 Tool", u70_wrapper_is_tool)
    check("U71", "registry 默认配置/profile 列表", u71_registry_defaults)
    check("U71", "registry 未知 profile 抛错", u71_registry_unknown_profile)
    check("U71", "routing 显式提取", u71_routing_extract)
    check("U71", "cli argv + timeout", u71_cli_argv_and_timeout)
    check("U72", "cron 表达式校验", u72_validate_schedule)
    check("U72", "下次运行时间", u72_next_run)
    check("U72", "types 往返", u72_types_roundtrip)
    check("U72", "时区", u72_timezone)
    check("U73", "限流 2/60", u73_rate_limiter)
    check("U73", "企业队列 import（等 channels）", u73_queue_import)
    check("U73", "托盘构造", u73_tray_construct)

    fails = 0
    for unit, status, name, detail in RESULTS:
        if status == "FAIL":
            fails += 1
        print(f"{status:8} {unit} {name}  :: {detail}")

    total = len(RESULTS)
    passed = sum(1 for r in RESULTS if r[1] == "PASS")
    skipped = sum(1 for r in RESULTS if r[1] == "EXPECTED")
    print(f"\n合计 {total} 条，PASS {passed}，EXPECTED {skipped}，FAIL {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
"""U12 破坏实验探针（只读 + 只在 runs/ 与 data/logs 下留痕，不碰 backend/）。

用法：
    .\\.venv\\Scripts\\python.exe runs\\u12\\probe.py

设计：
- 每一节独立 try/except，缺文件时打印 SKIP 而不是整体崩掉（可以边写边跑）。
- 只断言“该拦的拦住、该生效的生效”，不对实现细节做假设。
- 退出码：有 FAIL 返回 1，否则 0（方便 judge / CI 直接看）。
"""

from __future__ import annotations

import importlib
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RESULTS: list[tuple[str, str, str]] = []   # (name, status, detail)


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, "PASS" if ok else "FAIL", detail))


def skip(name: str, why: str) -> None:
    RESULTS.append((name, "SKIP", why))


def load(mod: str):
    """导入模块；失败返回 None（便于边写边跑）。"""
    try:
        return importlib.import_module(mod)
    except Exception as exc:  # noqa: BLE001 - 探针要吃掉所有导入错误
        return exc


# ---------------------------------------------------------------- 1. runtime_env
def probe_runtime_env() -> None:
    mod = load("backend.utils.runtime_env")
    if isinstance(mod, Exception):
        skip("runtime_env", f"未就绪：{type(mod).__name__}: {mod}")
        return

    prev = {k: os.environ.get(k) for k in ("EASEBOT_HOST", "EASEBOT_PORT")}

    def setenv(host: str | None, port: str | None) -> None:
        for key, val in (("EASEBOT_HOST", host), ("EASEBOT_PORT", port)):
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val

    try:
        # a. 默认值
        setenv(None, None)
        host, port = mod.resolve_bind_address()
        record("runtime_env/默认地址", host == "127.0.0.1" and port == 8000, f"{host}:{port}")

        # b. 合法覆盖
        setenv("0.0.0.0", "8123")
        host, port = mod.resolve_bind_address()
        record("runtime_env/合法覆盖", host == "0.0.0.0" and port == 8123, f"{host}:{port}")

        # c. 空串回落默认（不是当成 0 或报错）
        setenv("", "")
        host, port = mod.resolve_bind_address()
        record("runtime_env/空串回落", host == "127.0.0.1" and port == 8000, f"{host}:{port}")

        # d. 前后空格（.strip() 是否生效）
        setenv(None, "  8123  ")
        try:
            _, port = mod.resolve_bind_address()
            record("runtime_env/端口带空格", port == 8123, f"port={port}")
        except Exception as exc:  # noqa: BLE001
            record("runtime_env/端口带空格", False, f"不该抛：{type(exc).__name__}: {exc}")

        # e. 三种坏输入：非整数 / 0 / 越界 —— 都要 ValueError 且信息带变量名
        for raw, label in (("abc", "非整数"), ("0", "下界 0"), ("65536", "越界")):
            setenv(None, raw)
            try:
                mod.resolve_bind_address()
                record(f"runtime_env/坏值-{label}", False, f"没有抛异常（raw={raw!r}）")
            except ValueError as exc:
                has_name = "EASEBOT_PORT" in str(exc)
                record(f"runtime_env/坏值-{label}", has_name, f"{type(exc).__name__}: {exc}")
            except Exception as exc:  # noqa: BLE001
                record(f"runtime_env/坏值-{label}", False, f"异常类型不对：{type(exc).__name__}: {exc}")

        # f. apply_bind_env 会不会写回 os.environ（子进程要靠它继承）
        setenv(None, None)
        mod.apply_bind_env("127.0.0.1", 8231)
        ok = os.environ.get("EASEBOT_HOST") == "127.0.0.1" and os.environ.get("EASEBOT_PORT") == "8231"
        record("runtime_env/apply_bind_env 写回", ok, f"{os.environ.get('EASEBOT_HOST')}:{os.environ.get('EASEBOT_PORT')}")

        # g. get_local_client_host 把通配地址换 localhost
        ok = mod.get_local_client_host("0.0.0.0") == "localhost" and mod.get_local_client_host("10.1.2.3") == "10.1.2.3"
        record("runtime_env/客户端地址归一", ok, "")
    finally:
        for key, val in prev.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val


# ---------------------------------------------------------------- 2. logger
def probe_logger() -> None:
    mod = load("backend.utils.logger")
    if isinstance(mod, Exception):
        skip("logger", f"未就绪：{type(mod).__name__}: {mod}")
        return

    try:
        mod.setup_logger()
        log_dir = manifest = None
        from backend.utils.paths import DATA_DIR  # noqa: PLC0415

        log_dir = DATA_DIR / "logs"
        files = sorted(p.name for p in log_dir.glob("*.log"))
        today = datetime.now().strftime("%Y-%m-%d")
        expected = f"EaseBot_{today}.log"
        record("logger/日志文件落位", expected in files, f"{files}")

        # 文件名里若还有旧品牌，说明漏改
        bad = [f for f in files if "countbot" in f.lower()]
        record("logger/文件名无旧品牌", not bad, f"命中：{bad}")

        # 内容里要能找到 setup_logger 的收尾日志
        content = (log_dir / expected).read_text(encoding="utf-8", errors="replace") if expected in files else ""
        record("logger/内容可读", "日志系统初始化完成" in content, f"{len(content)} 字符")

        # uvicorn 噪音过滤器：4 个用例
        f = mod.SuppressNoisyAccessFilter()

        def mk(client: str, path: str, status: int):
            import logging  # noqa: PLC0415

            rec = logging.LogRecord("uvicorn.access", logging.INFO, __file__, 1, "", (), None)
            rec.args = (client, "GET", path, "HTTP/1.1", status)
            return rec

        cases = [
            ("远端 401 应丢", mk("203.0.113.9:5000", "/api/chat", 401), False),
            ("本机 401 应留", mk("127.0.0.1:5000", "/api/chat", 401), True),
            ("未知 404 应丢", mk("203.0.113.9:5000", "/wp-login.php", 404), False),
            ("应用内 404 应留", mk("203.0.113.9:5000", "/api/nope", 404), True),
        ]
        for label, rec, want in cases:
            got = f.filter(rec)
            record(f"logger/过滤-{label}", got is want, f"实际={got}")

        cfg = mod.build_uvicorn_log_config()
        ok = "suppress_noisy_access" in cfg.get("handlers", {}).get("access", {}).get("filters", [])
        record("logger/uvicorn 配置挂载", ok, "")
    except Exception:  # noqa: BLE001
        record("logger", False, traceback.format_exc(limit=2))


# ---------------------------------------------------------------- 3. network
def probe_network() -> None:
    mod = load("backend.utils.network")
    if isinstance(mod, Exception):
        skip("network", f"未就绪：{type(mod).__name__}: {mod}")
        return
    try:
        ips = mod.get_local_ips()
        record("network/返回列表", isinstance(ips, list), f"{ips}")
        record("network/不含回环", all(ip != "127.0.0.1" for ip in ips), f"{ips}")
    except Exception as exc:  # noqa: BLE001
        record("network", False, f"{type(exc).__name__}: {exc}")


# ---------------------------------------------------------------- 4. datetime_utils
def probe_datetime_utils() -> None:
    mod = load("backend.utils.datetime_utils")
    if isinstance(mod, Exception):
        skip("datetime_utils", f"未就绪：{type(mod).__name__}: {mod}")
        return
    try:
        record("datetime/NULL", mod.to_utc_iso(None) is None, "")
        naive = mod.to_utc_iso(datetime(2026, 1, 2, 3, 4, 5))
        record("datetime/naive 视为 UTC", naive == "2026-01-02T03:04:05Z", str(naive))
        aware = mod.to_utc_iso(datetime(2026, 1, 2, 11, 4, 5, tzinfo=timezone(__import__("datetime").timedelta(hours=8))))
        record("datetime/带时区转 UTC", aware == "2026-01-02T03:04:05Z", str(aware))
        record("datetime/以 Z 结尾", str(naive).endswith("Z"), "")
    except Exception as exc:  # noqa: BLE001
        record("datetime_utils", False, f"{type(exc).__name__}: {exc}")


def main() -> int:
    for fn in (probe_runtime_env, probe_logger, probe_network, probe_datetime_utils):
        fn()

    width = max(len(n) for n, _, _ in RESULTS)
    print("\n" + "=" * 78)
    for name, status, detail in RESULTS:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "SKIP": "SKIP"}[status]
        print(f"[{mark}] {name:<{width}}  {detail}")
    print("=" * 78)

    fails = [r for r in RESULTS if r[1] == "FAIL"]
    skips = [r for r in RESULTS if r[1] == "SKIP"]
    print(f"合计 {len(RESULTS)}：PASS {len(RESULTS) - len(fails) - len(skips)} / FAIL {len(fails)} / SKIP {len(skips)}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
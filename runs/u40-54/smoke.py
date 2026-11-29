"""阶段 4/5 移植后的功能冒烟：逐条对应主计划 §6 的判据。

跑法：
  $env:PYTHONPATH='D:/AI/Agent/EaseBot'
  .\.venv\Scripts\python.exe runs/u40-54/smoke.py
退出码 0 = 全过；每条打印 PASS/FAIL 与依据。
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

RESULTS = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, cond, detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"  :: {detail}" if detail else ""))


# ---------- U40 记忆 / 分析器 / 取消令牌 ----------
def u40() -> None:
    from backend.modules.agent.memory import MemoryStore
    from backend.modules.agent.task_manager import CancellationToken

    with tempfile.TemporaryDirectory() as td:
        store = MemoryStore(Path(td))
        store.append_entry("session", "alpha 第一条记忆")
        store.append_entry("session", "beta 第二条记忆")
        store.append_entry("session", "gamma 第三条记忆")
        check("U40 memory 追加后行数=3", store.get_line_count() == 3, f"lines={store.get_line_count()}")

        hit = store.search(["alpha"])
        check("U40 memory search 命中 alpha", "alpha" in hit, hit.strip().splitlines()[:1])
        miss = store.search(["zzz-not-exists"])
        check("U40 memory search 未命中返回空/无匹配", "alpha" not in miss, repr(miss[:40]))

        removed = store.delete_lines([1])
        check("U40 memory 删除第 1 行", removed == 1 and store.get_line_count() == 2,
              f"removed={removed} lines={store.get_line_count()}")
        stats = store.get_stats()
        check("U40 memory get_stats 有字段", isinstance(stats, dict) and len(stats) > 0, str(stats)[:60])

    token = CancellationToken()
    fired = []
    token.register_callback(lambda: fired.append(1))
    check("U40 取消令牌初始未取消", not token.is_cancelled)
    token.cancel()
    token.cancel()
    check("U40 取消令牌幂等且回调只触发一次", token.is_cancelled and len(fired) == 1, f"fired={len(fired)}")


# ---------- U50 切分与 BM25 ----------
DOC = """# 部署指南

部署分三步：准备环境、安装依赖、启动服务。

## Docker

使用 docker compose 启动：

```bash
# 这行是代码注释，不是标题
docker compose up -d
```

## 本地源码

python start_dev.py 即可启动开发服务器。
"""


def u50() -> None:
    from backend.modules.rag.chunker import HeadingChunker
    from backend.modules.rag.stores.bm25_store import ChunkedBM25Index

    chunker = HeadingChunker()
    chunks = chunker.chunk("deploy", "部署指南", DOC, tags=["部署"])
    paths = [c.heading_path for c in chunks]
    check("U50 heading_path 含父级链", "部署指南 > Docker" in paths, str(paths))
    check("U50 代码围栏里的 # 不产生标题",
          all("代码注释" not in p for p in paths) and len(paths) == 3, str(paths))
    check("U50 chunk_id 可回溯", all(c.chunk_id.startswith("deploy#") for c in chunks),
          str([c.chunk_id for c in chunks]))

    idx = ChunkedBM25Index()
    idx.add_document("deploy", "部署指南", DOC, tags=["部署"])
    idx.add_document("cron", "定时任务", "# 定时任务\n\n用 croniter 计算下一次触发时间。", tags=[])
    top = idx.search_chunks("docker 启动", top_k=3)
    check("U50 BM25 top1 命中部署文档", bool(top) and top[0]["slug"] == "deploy",
          str([(t["slug"], round(t["score"], 3)) for t in top]))
    check("U50 BM25 无关查询低分/为空", idx.search("croniter", top_k=3)[0][0].startswith("cron#"),
          str(idx.search("croniter", top_k=3))[:60])
    check("U50 chunk_id 能回查正文", bool(idx.get_chunk(top[0]["chunk_id"])),
          top[0]["chunk_id"])


# ---------- U51 向量存储 ----------
def u51() -> None:
    from backend.modules.rag.stores.vector_store import VectorStore

    vs = VectorStore()
    vs.add("a", [1.0, 0.0, 0.0, 0.0])
    vs.add("b", [0.0, 1.0, 0.0, 0.0])
    hits = vs.search([1.0, 0.0, 0.0, 0.0], top_k=2)
    check("U51 余弦 top1 命中自身", hits and hits[0][0] == "a" and abs(hits[0][1] - 1.0) < 1e-6, str(hits))
    check("U51 正交向量相似度=0", abs(dict(hits)["b"]) < 1e-6, str(dict(hits)))

    try:
        vs.add("c", [1.0, 0.0])
        check("U51 dim 冲突报错", False, "未抛错")
    except ValueError as e:
        check("U51 dim 冲突报错", "维度" in str(e), str(e))

    with tempfile.TemporaryDirectory() as td:
        p = str(Path(td) / "vec.json")
        vs.save_to_file(p)
        vs2 = VectorStore()
        loaded = vs2.load_from_file(p)
        check("U51 持久化往返一致", loaded and len(vs2) == 2 and vs2.dim == 4,
              f"loaded={loaded} len={len(vs2)} dim={vs2.dim}")


# ---------- U52 RRF + 降级 ----------
def u52() -> None:
    from backend.modules.rag.retriever import HybridRetriever, rrf_scores
    from backend.modules.rag.stores.bm25_store import ChunkedBM25Index

    scores = rrf_scores([["a", "b"], ["b", "c"]], k=60)
    expect = {"a": 1 / 61, "b": 1 / 62 + 1 / 61, "c": 1 / 62}
    ok = all(abs(scores[k_] - v) < 1e-12 for k_, v in expect.items())
    check("U52 RRF 与手算一致（k=60）", ok, str({k_: round(v, 6) for k_, v in scores.items()}))
    check("U52 RRF 双榜命中排第一", max(scores, key=scores.get) == "b", str(scores))

    class _Boom:
        async def embed_query(self, q):
            raise RuntimeError("embedding endpoint down")

    idx = ChunkedBM25Index()
    idx.add_document("deploy", "部署指南", DOC, tags=["部署"])
    idx.add_document("cron", "定时任务", "# 定时任务\n\n用 croniter 计算下一次触发时间。", tags=[])
    retriever = HybridRetriever(idx, None, _Boom(), candidate_k=10)
    import asyncio
    out = asyncio.run(retriever.search("docker 启动", top_k=3))
    check("U52 Dense 失败回落 BM25 不中断", bool(out) and out[0]["slug"] == "deploy",
          str([(o["slug"], o["score"]) for o in out]))


# ---------- U53 Wiki CRUD ----------
def u53() -> None:
    from backend.modules.wiki.service import WikiService

    with tempfile.TemporaryDirectory() as td:
        wiki = Path(td)
        (wiki / "concepts").mkdir(parents=True, exist_ok=True)
        (wiki / "concepts" / "deploy.md").write_text(
            "---\ntitle: 部署指南\ntags: [部署]\n---\n\n## Docker\n\ndocker compose up -d\n",
            encoding="utf-8")
        svc = WikiService(wiki)
        svc.force_sync()
        docs = svc.list_documents()
        check("U53 wiki 列表含 1 篇", len(docs) == 1, str([d.get("slug") for d in docs]))
        doc = svc.get_document("deploy")
        check("U53 wiki get 读到 frontmatter 标题", bool(doc) and doc["title"] == "部署指南",
              str(doc and doc.get("title")))
        hits = svc.search("docker compose")
        check("U53 wiki 搜索命中 deploy", any(h[0] == "deploy" for h in hits), str(hits)[:60])


# ---------- U47 环检测 ----------
def u47() -> None:
    from backend.modules.agent.workflow import WorkflowEngine

    eng = WorkflowEngine.__new__(WorkflowEngine)  # 只测纯函数，不装配运行时
    check("U47 环检测识别 a<->b", eng._detect_cycle({"a": ["b"], "b": ["a"]}) is True)
    check("U47 链式依赖不误报", eng._detect_cycle({"a": [], "b": ["a"], "c": ["b"]}) is False)


def main() -> int:
    for fn in (u40, u50, u51, u52, u53, u47):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            check(f"{fn.__name__} 运行异常", False, f"{type(e).__name__}: {e}")
    failed = [r for r in RESULTS if not r[1]]
    print(f"\n合计 {len(RESULTS)} 条，PASS {len(RESULTS) - len(failed)}，FAIL {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
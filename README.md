<div align="center">
 <h1>EaseHub</h1>
  <p>面向中文用户的开源 AI Agent 框架与运行中枢</p>
  <p>连接大模型、IM 渠道、工作流与外部工具，帮助 AI 真正进入执行链路</p>

  <p>
    中文 | <a href="README_EN.md">English</a>
  </p>

</div>


---

## EaseHub 是什么

EaseHub 是一个更加符合中文用户习惯的轻量级 AI Agent 框架，也是一个面向本地部署与长期运行的 AI Agent 中枢。

它把角色、团队、工作流、工具调用、记忆、大模型、IM 渠道和本地工作空间连接起来，让 AI 具备长期运行、跨入口协作与任务执行能力。

你可以把 EaseHub 理解为一个框架和中枢：

- 向上连接 100+ LLM 提供商与不同模型策略
- 向外连接 Web、微信、飞书、钉钉、Telegram、企业微信、QQ、微博等入口
- 向内组织角色、团队、工作流、记忆与安全边界
- 向执行层连接文件、Shell、Web、屏幕、文件传输，以及 Claude Code、Codex、OpenCode 一类外部行业工具

一句话概括：**EaseHub 是连接模型、渠道、团队和工具的 AI Agent 框架与运行中枢。**

EaseHub 由自然语言而生。EaseHub 的愿景，不是让更多人先学会复杂配置和编程再去使用 AI，而是让普通用户也能直接通过自然语言与 AI 交互，完成信息获取、内容生成、任务拆解、工具调用、流程编排，乃至搭建属于自己的个人助手、团队协作流与自动化系统。

---

## 为什么做 EaseHub

EaseHub 从自然语言驱动软件的趋势出发，致力于让 AI 真正落地到真实任务与日常工作中。

软件开发与使用方式正在发生变化：
1. 人与软件的交互，正从复杂指令与代码，逐步走向自然语言。
2. 工具与系统正从标准化产品，向更多人可自主定义、个性化创造的方向演进。

当前 AI Agent 的核心挑战，已不再是单一模型能力，而是如何将大模型、工具调用、多渠道接入、权限边界与长期运行能力，整合为一套可落地、可维护的系统。

OpenClaw 已经在本地执行、自主 Agent 方向上验证了可行路径。在此基础上，EaseHub 聚焦补齐**中文场景适配、轻量化部署、易用性扩展、安全管控与治理能力**等关键缺口。

EaseHub 不只是对话式 AI 应用，而是一套面向真实任务、可部署、可扩展、可治理的开源基础设施，让普通用户也能通过自然语言驱动 AI、组织工具、连接渠道，真正落地业务与日常流程。

---

## 核心能力

| 模块 | 说明 |
|------|------|
| Agent Loop | ReAct 推理、工具调用、结果反馈与迭代控制 |
| Agent Teams | `pipeline`、`graph`、`council` 三种协作模式 |
| 多机器人渠道矩阵 | 一个工作区可服务多个渠道、多个机器人、多个业务入口 |
| 配置分层 | 全局默认、角色、团队、会话运行时配置分层协同 |
| 工具与技能 | 文件、Shell、Web、截图、记忆、工作流、媒体发送与技能扩展 |
| 外部执行工具接入 | 将 Claude Code、Codex、OpenCode 等外部行业工具接入统一运行时 |
| 记忆与会话 | 长期记忆、摘要、上下文注入、会话隔离 |
| Cron 与 Heartbeat | 定时任务、主动提醒、后台长期运行 |
| 安全与工作空间 | 本地可控、路径限制、审计日志、超时与远程认证边界 |
| 多模型接入 | 兼容国产与国际主流模型接入，支持团队级模型覆盖 |

---

## 适用场景

- 希望把自然语言需求拆成多个角色协同完成的复杂任务
- 希望在本地或私有环境中运行自己的 AI 助手、AI 团队或自动化流程
- 需要同时服务 Web、企业微信、飞书、钉钉、Telegram、Discord 等多个入口
- 希望将工具调用、文件操作、消息通知、定时任务整合进同一运行环境
- 希望把大模型、消息渠道、工具调用和团队协作整合到一个统一中枢
- 希望在 AI 助手之外，进一步构建可持续运行的 Agent 系统

---

## 快速开始



```bash
git clone https://github.com/easehub-ai/easehub.git
cd easehub

# 默认安装
pip install -r requirements.txt

# 国内网络可使用阿里云镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

python start_app.py
```

启动完成后默认打开 `http://127.0.0.1:8000`。

可通过环境变量覆盖默认监听地址与端口，优先级为 `EASEHUB_HOST` / `EASEHUB_PORT` > 默认值。

```powershell
$env:EASEHUB_HOST = '0.0.0.0'
$env:EASEHUB_PORT = '8001'
python start_app.py
```

```cmd
set EASEHUB_HOST=0.0.0.0
set EASEHUB_PORT=8001
python start_app.py
```

如果国内网络访问 GitHub 受限，可切换到 Gitee：

```bash
git clone https://gitee.com/easehub-ai/easehub.git
```


---

## 文档入口

| 文档 | 说明 | 链接 |
|------|------|------|
| 快速开始 | 安装、配置、启动 | [https://easehub.cn/docs/getting-started/quick-start-guide](https://easehub.cn/docs/getting-started/quick-start-guide) |
| 配置手册 | 完整配置说明 | [https://easehub.cn/docs/getting-started/configuration-manual](https://easehub.cn/docs/getting-started/configuration-manual) |
| 部署与运维 | 启动、部署、排障 | [https://easehub.cn/docs/advanced/deployment](https://easehub.cn/docs/advanced/deployment) |
| 远程访问指南 | 远程初始化、认证、排障 | [https://easehub.cn/docs/advanced/remote-access](https://easehub.cn/docs/advanced/remote-access) |
| 认证说明 | 密码初始化与访问边界 | [https://easehub.cn/docs/advanced/auth](https://easehub.cn/docs/advanced/auth) |
| API 参考 | REST API 与 WebSocket | [https://easehub.cn/docs/api-reference](https://easehub.cn/docs/api-reference) |
| 发布说明 | 版本演进记录 | [https://easehub.cn/docs/releases/v0.8.0](https://easehub.cn/docs/releases/v0.8.0) |

完整站点文档请查看：[https://easehub.cn/docs](https://easehub.cn/docs)

---

## 项目状态

easehub 短期内将不再由作者持续更新，当前主要供对 AI Agent 感兴趣的同学学习、研究和二次开发使用。欢迎各位开发者以 Issue、文档改进、功能修复或新能力等各种形式提交 PR，共同完善项目。

---

## 开发与贡献

### 本地开发

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```


### 问题反馈

- GitHub Issues: https://github.com/easehub-ai/easehub/issues

---

## 开源协议与致谢

### 开源协议

MIT License

### 项目灵感

- OpenClaw
- NanoHub
- ZeroClaw
- anthropics/skills

### 技术致谢

感谢 FastAPI、Vue.js、SQLAlchemy、Pydantic、LiteLLM 等开源项目。

---

<div align="center">
  <p>连接模型、渠道、团队与工具的 AI Agent 中枢</p>
  <p>
    <a href="https://easehub.cn">官方网站</a> ·
    <a href="https://github.com/easehub-ai/easehub">GitHub</a> ·
    <a href="https://gitee.com/easehub-ai/easehub">Gitee</a> ·
    <a href="https://easehub.cn/docs">完整文档</a>
  </p>
  <p><strong>说明：</strong><code>654321.ai</code> 域名已过期，不再使用；项目网站现为 <a href="https://easehub.cn">easehub.cn</a>。</p>
</div>

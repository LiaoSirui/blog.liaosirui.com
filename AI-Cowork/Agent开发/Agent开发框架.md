- Pi-Agent

[github.com/earendil-works/pi](https://github.com/earendil-works/pi) / [pi.dev](https://pi.dev/)

Pi（pi-coding-agent）不是业务应用框架，是极简的 coding harness。CLI 直接改仓库，SDK 把同一套循环嵌进 Node。默认工具只有读、写、改文件和 bash，系统提示极短，工作流靠 extension 自己长。

- deepseek-harness

[github.com/deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) / [deepseek.com/harness](https://deepseek.com/harness/en/)

通用 Agent 底座/框架

- LangChain / LangGraph / DeepAgents

[github.com/langchain-ai/deepagents](https://github.com/langchain-ai/deepagents) / [docs.langchain.com/deepagents](https://docs.langchain.com/deepagents)

Python 生态的 LLM 全家桶：LangChain 接现成工具，复杂状态编排靠底层的 LangGraph。而 DeepAgents 是官方基于 LangGraph 封装的深度任务套件——内置了任务规划（write_todos）、文件级长记忆和子 Agent 派发，专门对付 Deep Research、复杂长调研这种多步重活，免得从零手画状态图。

适合已有 Python 数据栈、逻辑极深极重的场景。当生态在 JS 端还是二等公民时，别为了统一语言硬迁。代价是抽象层深、黑盒感重，生产上几乎必须外挂一套链路追踪（如 Langfuse / Phoenix / LangSmith），不然节点报错极难排查，拼装胶水也多。

- Claude-Agent-SDK

[github.com/anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python)

官方 Agent SDK

- Codex

[github.com/openai/codex](https://github.com/openai/codex) / [developers.openai.com/codex](https://developers.openai.com/codex)

编码 Agent 产品体系
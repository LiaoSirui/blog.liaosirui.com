## Context7

Context7 由 Upstash 团队开发，旨在解决大语言模型因依赖过时或通用信息导致的代码相关问题。它通过直接从源码获取最新的、特定版本的库文档与代码示例，帮助 AI 在处理快速演进的框架、SDK 和各类语言包时避免使用过时 API。

- 官方网站：<https://context7.com/>

Claude Code 安装

```bash
# 本地 stdio 方式（推荐）
claude mcp add -s user context7 -- npx -y @upstash/context7-mcp@latest

# 或使用官方交互式配置（支持 OAuth / API Key，需 Node.js 22.13+）
npx ctx7 setup --claude

# 远程 HTTP 方式
claude mcp add -s user --transport http context7 https://mcp.context7.com/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"
```

Pi 安装

方式一：Pi 原生扩展包（推荐）

安装并重启 Pi 后，会添加 Context7 文档工具、引导技能以及用于手动查询的 `/c7-docs` 命令：

```bash
pi install npm:@upstash/context7-pi
```

设置 API 密钥：

```bash
export CONTEXT7_API_KEY="YOUR_API_KEY"
```

方式二：通过 `pi-mcp-adapter` 接入标准 MCP

在 `~/.pi/agent/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "context7": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp@latest"]
    }
  }
}
```

## Playwright

Playwright MCP 彻底解决了 AI 模型在网页操作上的核心痛点，让 AI 驱动的网页自动化成为现实。无论是自动化测试、表单交互，还是爬取动态网页数据与页面排错，都可以直接完成。

Claude Code 安装

```bash
# 无头版
claude mcp add -s user playwright -- npx @playwright/mcp@latest --headless

# 窗口版
claude mcp add -s user playwright -- npx @playwright/mcp@latest
```

Pi 安装

方式一：Pi 原生 Playwright 扩展 `pi-webwright`

```bash
pi install npm:pi-webwright
bunx playwright install chromium
```

方式二：通过 `pi-mcp-adapter` 接入标准 MCP

在 `~/.pi/agent/mcp.json` 中添加（如需窗口模式，去掉 `"--headless"` 即可）：

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest", "--headless"]
    }
  }
}
```

## Exa Search

面向开发者的实时编程与网页搜索工具，帮助检索实时数据统计、验证信息、定位 Bug 修复与复杂错误解决方案。系统会执行多重搜索直至定位合适信息，并将结果直接带入开发环境。

- 官方网站：<https://docs.exa.ai/examples/exa-mcp>

Claude Code 安装

```bash
claude mcp add -s user exa -e EXA_API_KEY=YOUR_API_KEY -- npx -y exa-mcp-server
```

Pi 安装

通过 `pi-mcp-adapter` 在 `~/.pi/agent/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "exa": {
      "command": "npx",
      "args": ["-y", "exa-mcp-server"],
      "env": {
        "EXA_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

## Brave Search

Brave Search 以保护用户隐私和中立的搜索结果著称，支持网页、本地商家、图片、视频与新闻检索，为依赖外部信息的 AI 提供更可靠、无偏见的数据基础。

- 官方仓库：<https://github.com/brave/brave-search-mcp-server>

Claude Code 安装

```bash
claude mcp add -s user brave-search -e BRAVE_API_KEY=YOUR_API_KEY -- npx -y @modelcontextprotocol/server-brave-search
```

Pi 安装

通过 `pi-mcp-adapter` 在 `~/.pi/agent/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

## Olostep

Olostep 提供网页搜索、JS 渲染抓取、文档爬取、站点映射、调试和结构化数据抽取等研究流程能力。当任务需要超出模型内置知识的最新资料时，可帮助高效获取最新信息。

- 官方网站：<https://www.olostep.com/>

Claude Code 安装

```bash
# 托管 HTTP（OAuth 登录，推荐；添加后在会话中执行 /mcp 完成登录）
claude mcp add -s user --transport http olostep https://use.olostep.com/mcp

# 托管 HTTP（API Key）
claude mcp add -s user --transport http olostep https://mcp.olostep.com/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"

# 本地 stdio 方式
claude mcp add -s user olostep -e OLOSTEP_API_KEY=YOUR_API_KEY -- npx -y olostep-mcp
```

Pi 安装

方式一：安装 Olostep 技能到 Pi 全局技能目录（推荐）

```bash
bunx -y olostep-cli@latest add skills \
  --no-global \
  --agent-skills-dir ~/.pi/agent/skills
```

设置 API 密钥：

```bash
export OLOSTEP_API_KEY="YOUR_API_KEY"
```

方式二：通过 `pi-mcp-adapter` 接入标准 MCP

在 `~/.pi/agent/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "olostep": {
      "command": "npx",
      "args": ["-y", "olostep-mcp"],
      "env": {
        "OLOSTEP_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```



## Claude Task Master

Claude Task Master 是一个虚拟 AI 项目经理，可将功能需求转化为产品需求文档（PRD）和可供 AI 执行的分步任务。提交功能需求后，软件会分析各类任务并按复杂度展开组织，防止遗漏。

- 官方网站：<https://www.task-master.dev/>

Claude Code 安装

```bash
claude mcp add -s user taskmaster-ai -- npx -y task-master-ai
```

添加后可在项目中运行 `npx task-master init` 或直接让 AI 初始化，随后将 PRD 放入 `.taskmaster/docs/prd.txt` 解析任务。

Pi 安装

通过 `pi-mcp-adapter` 在 `~/.pi/agent/mcp.json` 中添加（`env` 中按实际使用的模型提供商填写对应 API Key）：

```json
{
  "mcpServers": {
    "taskmaster-ai": {
      "command": "npx",
      "args": ["-y", "task-master-ai"],
      "env": {
        "ANTHROPIC_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

## Magic UI

提供可直接集成到工作流的动画 React / Tailwind CSS UI 组件和设计模板。通过 MCP 浏览组件库选择所需元素并自动集成，特别适用于落地页、仪表盘和完整应用界面。

- 官方网站：<https://magicui.design/docs/mcp>

Claude Code 安装

```bash
claude mcp add -s user magicui -- npx -y @magicuidesign/mcp@latest
```

Pi 安装

通过 `pi-mcp-adapter` 在 `~/.pi/agent/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "magicui": {
      "command": "npx",
      "args": ["-y", "@magicuidesign/mcp@latest"]
    }
  }
}
```

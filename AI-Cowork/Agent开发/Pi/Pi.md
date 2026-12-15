## Pi Agent

Pi Agent 是 earendil-works 推出的终端编码代理，围绕 `read`、`write`、`edit`、`bash` 四个默认工具工作，并通过扩展、技能、提示模板和 Pi Packages 扩展能力

安装方式：

```bash
bun install -g @earendil-works/pi-coding-agent
```

## 配置 Pi

Pi 的设置文件是 JSON，优先级是项目覆盖全局：

- `~/.pi/agent/settings.json`
- `.pi/settings.json`

```json
{
  "defaultProvider": "ollama",
  "defaultModel": "<model-id>",
  "defaultThinkingLevel": "medium",
  "defaultProjectTrust": "ask"
}

```

如果接的是本地模型或 OpenAI 兼容服务，可以用 `~/.pi/agent/models.json`：

```json
{
  "providers": {
    "ollama": {
      "baseUrl": "https://ollama.dev.alpha-quant.tech/v1",
      "api": "openai-completions",
      "apiKey": "ollama",
      "compat": {
        "supportsDeveloperRole": false,
        "supportsReasoningEffort": false
      },
      "models": [
        {
          "id": "qwen3.8:27b"
        }
      ]
    }
  }
}

```

## 扩展 Pi

安装包的常见方式有三种：

```bash
pi install npm:@foo/bar@1.0.0
pi install git:github.com/user/repo@v1
pi install /absolute/path/to/package
```

- `pi-subagents`

子代理、并行任务、审查、探索、后台作业

```bash
pi install npm:pi-subagents
```

- `pi-memory`

持久记忆、决策记录、长期上下文检索

```bash
# pi install npm:pi-memory
```

- `pi-webwright`

Webwright 允许 Pi 使用 Playwright 针对本地或已部署的应用运行基于浏览器的测试，包括 Streamlit、Gradio、FastAPI 前端、React 或 Next.js 项目、Vercel 预览和 Hugging Face Spaces

```bash
pi install npm:pi-webwright

bunx playwright install chromium
```

Webwright 让 Pi 在 Chromium 中打开应用、测试主要用户流程、与表单或文件上传交互、检查结果是否正确渲染、查看浏览器错误，并保存截图与日志

该包包含一个为可检视、基于工件的工作流设计的浏览器测试技能

- `pi-code`

把 Claude Code 的 `.claude/` 配置、skills、hooks、MCP、agents 迁到 Pi

```bash
pi install npm:pi-code
```

- `pi-hermes-memory`

Hermes Memory 增加了本地的持久化记忆，让 Pi 能搜索先前会话、保留有用的项目上下文、整合重复信息并扫描密钥

它在本地运行，因此无需单独的托管记忆 API 密钥

```bash
pi install npm:pi-hermes-memory
```

将 Hermes Memory 与清晰的项目文档配合使用：

1. `MEMORY.md`：要审阅并提交的项目事实、偏好与说明
2. `docs/decisions/`： 将重要的架构、数据与工程决策存储在仓库中
3. `pi-hermes-memory`： 本地跨会话回忆、可搜索的会话历史与自动记忆整合

请将 `MEMORY.md` 和 `docs/decisions/` 作为项目的可见事实来源。

- `@barlevalon/skills`

可通过可复用的工程工作流进行扩展，使其在规划、调试、测试、代码审查、文档编写以及交接或发布准备等方面更一致

```bash
pi install npm:@barlevalon/skills
```

- `@hypabolic/pi-hypa`

防止冗长的终端输出占据 Pi 的上下文窗口

Hypa 会通过本地压缩层自动重写受支持的 shell 命令。它保留关键信息（如错误和最终结果），同时减少软件包安装、测试套件、模型运行、构建与部署中的重复日志

```bash
pi install npm:@hypabolic/pi-hypa
```

- `@samfp/pi-memory`

轻量记忆、用户偏好和会话模式学习

```bash
pi install npm:@samfp/pi-memory
```

- `@spikat/pi-review`

已提交分支和暂存区代码审查

```bash
pi install npm:@spikat/pi-review
```

- `@gotgenes/pi-subagents`

Claude Code 风格子代理、后台代理、可视化 agent 面板

```bash
pi install npm:@gotgenes/pi-subagents
```

## 主题

Pi 支持第三方主题包，方便在不改变代理行为的前提下改进终端界面。

`@spences10/pi-themes` 包含多款精致的暗色主题，包括 Catppuccin Mocha、Dracula、Gruvbox Dark、Nord、One Dark 和 Tokyo Night。

安装社区主题包：

```bash
pi install npm:@spences10/pi-themes
```

打开设置菜单：

```bash
/settings
```

在可用主题中选择 Catppuccin Mocha。该主题为清爽的暗色风格，对比强烈，适合作为长时间编码的默认选项。

## 其他工具

VSCode 插件

```bash
code --install-extension johnny-zhao.pi-agent-studio
```

推荐安装：

- GitHub CLI 让 Pi 可直接在终端中操作仓库、拉取请求、议题、发布和 GitHub Actions
- Vercel CLI 让 Pi 能从终端部署 Web 应用、检查项目、查看部署日志并管理环境变量

- Hugging Face 命令行工具为 `hf`，随 `huggingface_hub` 包提供。使用 Hugging Face CLI 创建和管理模型、数据集与 Space 仓库；上传项目文件；下载模型或数据集
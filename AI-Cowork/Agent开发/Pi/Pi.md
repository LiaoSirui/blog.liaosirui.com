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

| 插件 / 包                  | 适合场景                                                     | 安装命令                                  |
| -------------------------- | ------------------------------------------------------------ | ----------------------------------------- |
| `pi-subagents`             | 子代理、并行任务、审查、探索、后台作业                       | `pi install npm:pi-subagents`             |
| `pi-memory`                | 持久记忆、决策记录、长期上下文检索                           | `pi install npm:pi-memory`                |
| `@gotgenes/pi-subagents`   | Claude Code 风格子代理、后台代理、可视化 agent 面板          | `pi install npm:@gotgenes/pi-subagents`   |
| `pi-code`                  | 把 Claude Code 的 `.claude/` 配置、skills、hooks、MCP、agents 迁到 Pi | `pi install npm:pi-code`                  |
| `@tian.zuo/pi-antigravity` | 在 Pi 里使用 Antigravity / agy 模型                          | `pi install npm:@tian.zuo/pi-antigravity` |
| `@samfp/pi-memory`         | 轻量记忆、用户偏好和会话模式学习                             | `pi install npm:@samfp/pi-memory`         |
| `@spikat/pi-review`        | 已提交分支和暂存区代码审查                                   | `pi install npm:@spikat/pi-review`        |
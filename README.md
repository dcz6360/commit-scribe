# commit-scribe

> 智能 Commit & PR 描述生成器 — 读取暂存 diff，调用 LLM，一键生成符合 Conventional Commits 规范的提交消息与完整 PR 描述。

[English](./README.en.md) | [OpenAI Codex OSS Application Notes](./OPENAI_CODEX_OSS_APPLICATION.md)

![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-0.1.0-orange)
![CI](https://github.com/dcz6360/commit-scribe/actions/workflows/ci.yml/badge.svg)

`commit-scribe` 是一个轻量级 Git 辅助命令行工具。它会读取当前仓库已暂存（staged）的 diff，发送给 OpenAI 兼容的大语言模型，自动生成：

- **3 条**符合 [Conventional Commits](https://www.conventionalcommits.org/) 规范的候选提交消息；
- 一份**完整的 PR 描述**（含「摘要 / 改动内容 / 测试要点」三个章节）。

首选提交消息会自动复制到剪贴板；工具还可一键安装为 `prepare-commit-msg` 钩子，让每次 `git commit` 自动生成消息。

---

## 特性

- 基于 `git diff --cached` 自动捕获暂存改动
- 严格遵循 Conventional Commits 规范（`type(scope): subject`）
- 同时生成 PR 描述（Markdown，含摘要 / 改动内容 / 测试要点）
- 一键安装 / 卸载 `prepare-commit-msg` 钩子
- 使用 `rich` 美化终端输出
- 自动复制首选消息到剪贴板（`pyperclip`，不可用时优雅降级）
- 仅依赖 `requests` 调用 OpenAI 兼容接口，无需安装 `openai` SDK
- 完善的错误处理：空 diff、未配置 Key、鉴权失败、网络异常均有友好提示

---

## 安装

### 从源码安装（推荐开发使用）

```bash
git clone https://github.com/dcz6360/commit-scribe.git
cd commit-scribe
pip install -e .
```

### 使用 pipx 隔离安装

```bash
pipx install git+https://github.com/dcz6360/commit-scribe.git
```

### 仅安装运行依赖

```bash
pip install -r requirements.txt
```

---

## 配置

`commit-scribe` 通过环境变量进行配置：

| 环境变量 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `COMMIT_SCRIBE_API_KEY` | 是 | — | OpenAI 兼容接口的 API Key |
| `COMMIT_SCRIBE_BASE_URL` | 否 | `https://api.openai.com/v1` | OpenAI 兼容接口地址（可指向 Azure、本地 vLLM、ollama 等） |
| `COMMIT_SCRIBE_MODEL` | 否 | `gpt-4o-mini` | 默认使用的模型 |

### 配置示例

**Linux / macOS：**

```bash
export COMMIT_SCRIBE_API_KEY=sk-xxxxxxxxxxxx
export COMMIT_SCRIBE_BASE_URL=https://api.openai.com/v1
export COMMIT_SCRIBE_MODEL=gpt-4o-mini
```

**Windows CMD：**

```cmd
set COMMIT_SCRIBE_API_KEY=sk-xxxxxxxxxxxx
set COMMIT_SCRIBE_BASE_URL=https://api.openai.com/v1
set COMMIT_SCRIBE_MODEL=gpt-4o-mini
```

**PowerShell：**

```powershell
$env:COMMIT_SCRIBE_API_KEY='sk-xxxxxxxxxxxx'
$env:COMMIT_SCRIBE_BASE_URL='https://api.openai.com/v1'
$env:COMMIT_SCRIBE_MODEL='gpt-4o-mini'
```

也可复制 `.env.example` 为 `.env` 并填入真实值（需自行加载 `.env`，例如配合 `direnv` 或在 shell 中 `source`）。

---

## 用法

### 快速体验（无需 API Key）

```bash
commit-scribe --demo
```

使用内置示例 diff，立即展示工具生成的 commit 消息和 PR 描述，无需任何配置：

```
候选 Commit 消息
  1. fix(auth): replace plaintext password comparison with bcrypt verification
  2. feat(auth): add login event logging with IP address tracking
  3. refactor(auth): extract verify_password helper for password validation

PR 描述
  ## 摘要
  本次变更修复了认证模块的安全漏洞...
  ## 改动内容
  - src/auth/login.py：将明文密码比较替换为 bcrypt 验证...
  ## 测试要点
  - 验证使用正确密码可成功登录...
```

### 生成 commit 消息与 PR 描述

```bash
git add .
commit-scribe
```

工具会用 `rich` 打印 3 条候选消息与 PR 描述，并把首选消息复制到剪贴板。

### 仅输出 PR 描述（Markdown）

```bash
commit-scribe --pr > pr_description.md
```

### 指定模型

```bash
commit-scribe --model gpt-4o
```

### 关闭剪贴板复制

```bash
commit-scribe --no-copy
```

### 查看帮助

```bash
commit-scribe --help
```

---

## Git 钩子

### 安装钩子

在任意 git 仓库根目录执行：

```bash
commit-scribe --install-hook
```

该命令会在 `.git/hooks/` 下写入 `prepare-commit-msg` 钩子（POSIX 下赋予可执行权限，Windows 下额外写入兼容脚本）。此后每次 `git commit` 都会自动调用 `commit-scribe` 生成提交消息并填入编辑器。

### 卸载钩子

```bash
commit-scribe --uninstall-hook
```

> 钩子会跳过 merge / squash / amend 等场景，避免覆盖既有消息。

---

## 支持的模型

任何兼容 OpenAI Chat Completions 接口（`POST /v1/chat/completions`）的模型均可使用，例如：

- OpenAI：`gpt-4o`、`gpt-4o-mini`、`gpt-4-turbo`
- DeepSeek：`deepseek-chat`（设置 `COMMIT_SCRIBE_BASE_URL`）
- 本地部署：`ollama`、`vLLM`、`LM Studio` 等提供的兼容端点

---

## 隐私说明

`commit-scribe` 仅将当前仓库**已暂存的 diff 文本**发送给你配置的 LLM 接口，不会上传仓库元数据、提交历史或其他文件内容。请确保你使用的接口提供方符合你的数据合规要求。建议在包含敏感信息的仓库中使用私有部署的模型端点。

---

## 项目结构

```
commit-scribe/
├── src/commit_scribe/
│   ├── __init__.py        # 版本号
│   ├── __main__.py        # 支持 python -m commit_scribe
│   ├── cli.py             # argparse 入口
│   ├── git_utils.py       # git diff / 钩子管理
│   ├── llm.py             # LLM 调用与响应解析
│   └── prompts.py         # prompt 模板
├── tests/
│   └── test_git_utils.py  # 单元测试
├── pyproject.toml
├── requirements.txt
├── .env.example
├── README.en.md
├── OPENAI_CODEX_OSS_APPLICATION.md
├── LICENSE
└── README.md
```

---

## 开发

```bash
pip install -e ".[dev]"
python -m pytest tests/ -q
```

---

## License

[MIT](./LICENSE) © 2026 commit-scribe contributors

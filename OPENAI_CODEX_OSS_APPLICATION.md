# OpenAI Codex OSS Application

This document provides an English application description for `commit-scribe`, plus Chinese guidance for filling out an OpenAI Codex OSS application or a similar open-source program form.

---

## English Application Description

### Project name

commit-scribe

### Repository

https://github.com/dcz6360/commit-scribe

### Short summary

`commit-scribe` is an open-source Python CLI that reads staged Git diffs and uses an OpenAI-compatible LLM to generate high-quality Conventional Commits messages and structured Pull Request descriptions.

### Project description

`commit-scribe` helps developers turn code changes into clear, consistent, review-friendly commit and Pull Request text. The tool reads only the staged diff from the current Git repository, sends that diff to a configured OpenAI-compatible Chat Completions endpoint, and returns three candidate commit messages plus a complete Markdown Pull Request description.

The project focuses on improving everyday software engineering workflow quality while keeping the implementation lightweight and transparent. It supports OpenAI-compatible model providers, local model deployments, and private endpoints through environment-variable configuration. It also includes a demo mode that works without an API key and a `prepare-commit-msg` hook installer for teams that want automated assistance during `git commit`.

### Problem statement

Many developers understand their code changes well but still spend extra time writing concise commit messages and complete Pull Request descriptions. Inconsistent commit style makes changelogs harder to scan, and incomplete PR descriptions slow down reviews. This is especially common in fast-moving projects, small teams, and open-source repositories where contributors have different writing habits.

### How the project uses OpenAI / Codex

The project uses OpenAI-compatible language models to summarize staged Git diffs into developer-facing artifacts:

1. Three Conventional Commits candidate messages in `type(scope): subject` format.
2. A Markdown Pull Request description containing summary, change details, and testing notes.
3. Optional integration with the Git `prepare-commit-msg` hook so generated text can be inserted into the commit flow.

Only the staged diff text is sent to the configured endpoint. Repository metadata, full file contents outside the diff, commit history, and credentials are not uploaded by the tool.

### Why this is a good fit for Codex OSS support

`commit-scribe` is a practical developer-tooling project where model quality directly affects usefulness. Better code understanding and summarization can produce clearer commit messages, more accurate PR descriptions, and fewer review round trips. Codex OSS support would help the project validate model-assisted Git workflows, improve prompt quality, and make AI-assisted contribution hygiene more accessible to open-source maintainers.

### Current status

- Python 3.9+ CLI package
- OpenAI-compatible Chat Completions integration
- Conventional Commits output
- Pull Request description generation
- Demo mode without an API key
- Git hook installation and uninstallation
- Unit tests for Git utility behavior
- GitHub Actions CI across Linux, Windows, and Python 3.9 through 3.12

### Intended users

- Open-source maintainers who want clearer commit and PR hygiene
- Individual developers who want faster commit writing
- Teams standardizing on Conventional Commits
- Developers using OpenAI-compatible cloud or local model endpoints

### Open-source impact

The project lowers the friction of contributing clear changes to open-source repositories. It encourages consistent commit history, better PR descriptions, and more complete review context. Because it supports compatible endpoints and local deployments, maintainers can choose providers that fit their privacy and cost requirements.

### Privacy and safety considerations

The tool is intentionally scoped to staged diff text. Users are responsible for reviewing generated content before committing or opening a PR. The documentation advises users to avoid sending sensitive diffs to third-party providers and to use private or local endpoints when working on confidential repositories.

### Example application answer

> commit-scribe is an MIT-licensed Python CLI for generating Conventional Commits messages and Pull Request descriptions from staged Git diffs. It uses an OpenAI-compatible Chat Completions endpoint to summarize the diff into three candidate commit messages and a structured Markdown PR description. The project is designed for open-source maintainers and developers who want clearer commit history and faster review preparation. It includes a demo mode, configurable model endpoint, Git hook integration, and CI-tested Python support. Codex OSS support would help improve the quality, accuracy, and reliability of AI-assisted developer workflows while keeping the project lightweight, transparent, and privacy-conscious.

---

## 中文填写建议

### 1. 项目名称怎么填

填写：

```text
commit-scribe
```

如果表单需要一句话说明，可以写：

```text
An open-source CLI that generates Conventional Commits messages and Pull Request descriptions from staged Git diffs.
```

### 2. 项目链接怎么填

填写 GitHub 仓库地址：

```text
https://github.com/dcz6360/commit-scribe
```

如表单要求补充文档链接，可同时填写：

```text
https://github.com/dcz6360/commit-scribe/blob/main/README.en.md
```

### 3. 项目介绍建议突出什么

建议突出以下 4 点：

1. `commit-scribe` 是开发者工具，不是通用聊天应用。
2. 它读取的是 staged diff，用于生成 commit message 和 PR description。
3. 输出遵循 Conventional Commits，有明确工程实践价值。
4. 项目支持 OpenAI-compatible endpoint，也支持用户配置私有或本地模型端点。

### 4. 使用场景建议怎么写

可以写：

```text
The project helps developers and open-source maintainers write clearer commit messages and Pull Request descriptions with less manual effort. It is especially useful for repositories that follow Conventional Commits or need consistent PR review context.
```

中文理解：强调它能减少手写 commit / PR 文案成本，并提升开源协作质量。

### 5. 为什么申请 Codex OSS 支持

建议从“模型能力对项目质量有直接影响”这个角度写：

```text
Higher-quality code understanding and summarization directly improve the usefulness of commit-scribe. Codex OSS support would help the project generate more accurate commit messages, better PR descriptions, and more reliable developer workflow automation for open-source contributors.
```

### 6. 数据与隐私怎么说明

建议明确边界：

```text
commit-scribe sends only staged diff text to the configured OpenAI-compatible endpoint. It does not upload repository metadata, full repository contents, commit history, or credentials. Users are encouraged to review generated output before use and to choose private endpoints for sensitive repositories.
```

### 7. 如果表单问“用户是谁”

可以填写：

```text
The primary users are open-source maintainers, individual developers, and engineering teams that want consistent commit history and clearer Pull Request descriptions.
```

### 8. 如果表单问“开源影响”

可以填写：

```text
The project improves open-source collaboration by making commit history easier to scan and Pull Requests easier to review. It lowers the writing burden for contributors while encouraging consistent contribution standards.
```

### 9. 如果表单问“当前阶段”

可以填写：

```text
The project is an early-stage but functional Python CLI with a working OpenAI-compatible integration, demo mode, Git hook support, tests, and GitHub Actions CI.
```

### 10. 填写时注意事项

- 不要夸大用户规模；如果没有真实数据，不要写“thousands of users”。
- 不要承诺未实现功能，例如 Web UI、IDE 插件或企业后台。
- 强调当前已有能力：CLI、staged diff、Conventional Commits、PR description、Git hook、CI。
- 强调隐私边界：只发送 staged diff，用户可选择兼容接口或私有端点。
- 英文表述保持具体，不要只写“AI improves productivity”这类泛泛描述。

---

## Copy-ready version

```text
commit-scribe is an MIT-licensed Python CLI for generating Conventional Commits messages and Pull Request descriptions from staged Git diffs. It uses an OpenAI-compatible Chat Completions endpoint to summarize code changes into three candidate commit messages and a structured Markdown PR description.

The project addresses a common developer workflow problem: writing concise, consistent, and review-friendly commit and PR text takes time, and inconsistent commit style makes open-source collaboration harder. commit-scribe helps maintainers and contributors produce clearer change descriptions with less manual effort.

The tool is intentionally lightweight and privacy-conscious. It sends only staged diff text to the configured endpoint and does not upload repository metadata, commit history, unrelated file contents, or credentials. Users can configure OpenAI-compatible cloud providers, private endpoints, or local model deployments.

Codex OSS support would help improve the quality and reliability of model-assisted Git workflows. Better code understanding and summarization would directly improve generated commit messages, Pull Request descriptions, and the overall contribution experience for open-source developers.
```

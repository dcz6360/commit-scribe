"""Prompt templates sent to the LLM.

All templates request Conventional Commits formatted messages and a full
pull-request description (summary / changes / testing notes). The user
template relies on the ``{diff}`` placeholder which is filled in at call
time.
"""

# Role & rules description given to the model as the system message.
SYSTEM_PROMPT = """\
You are an expert software engineer who writes high-quality Git commit
messages and pull-request descriptions. You strictly follow the Conventional
Commits specification (https://www.conventionalcommits.org/).

Rules for commit messages:
- Format: `type(scope): subject`
- `type` is one of: feat, fix, docs, style, refactor, perf, test, build, ci, \
chore, revert
- `scope` is optional but encouraged when the change is focused
- `subject` is lowercase, imperative mood, no trailing period, <= 72 chars
- The message must accurately reflect the provided diff

You also produce a pull-request description written in Markdown with exactly
three sections: `## 摘要` (Summary), `## 改动内容` (Changes), `## 测试要点`
(Testing notes). Write the PR description in Chinese.
"""

# User message template; ``{diff}`` is replaced with the staged diff text.
USER_PROMPT_TEMPLATE = """\
Analyze the following staged Git diff and produce:

1. Three (3) candidate Conventional Commit messages, ranked from best to \
worst. Each on its own line, prefixed with `1. `, `2. `, `3. `.
2. A complete pull-request description in Markdown.

Respond using EXACTLY the format below and add nothing outside the markers:

===COMMIT_MESSAGES===
1. type(scope): subject
2. type(scope): subject
3. type(scope): subject
===PR_DESCRIPTION===
## 摘要
<one or two sentence summary in Chinese>

## 改动内容
- <bullet list of key changes in Chinese>

## 测试要点
- <bullet list of suggested testing steps in Chinese>

Here is the diff:

```diff
{diff}
```
"""

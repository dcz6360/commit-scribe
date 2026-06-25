"""Offline demo mode: sample diff and pre-generated output for evaluation.

Allows reviewers and new users to see commit-scribe's output format without
configuring an API key.
"""

from __future__ import annotations

SAMPLE_DIFF = """\
diff --git a/src/auth/login.py b/src/auth/login.py
index 1a2b3c4..5d6e7f8 100644
--- a/src/auth/login.py
+++ b/src/auth/login.py
@@ -15,8 +15,12 @@ def authenticate(username, password):
     user = db.get_user(username)
     if user is None:
         return None
-    if user.password_hash == hash(password):
-        return create_session(user)
+    if verify_password(user.password_hash, password):
+        session = create_session(user)
+        log_login_event(user.id, ip_address=request.remote_addr)
+        return session
     return None
+def verify_password(stored_hash, plaintext):
+    return bcrypt.checkpw(plaintext.encode(), stored_hash.encode())
diff --git a/src/auth/models.py b/src/auth/models.py
index 9a8b7c6..5d4e3f2 100644
--- a/src/auth/models.py
+++ b/src/auth/models.py
@@ -3,6 +3,7 @@ from dataclasses import dataclass
 @dataclass
 class User:
     id: int
     username: str
     password_hash: str
+    last_login_ip: str = ""
"""

# Pre-generated output matching the format the LLM would return.
DEMO_MESSAGES = [
    "fix(auth): replace plaintext password comparison with bcrypt verification",
    "feat(auth): add login event logging with IP address tracking",
    "refactor(auth): extract verify_password helper for password validation",
]

DEMO_PR_DESCRIPTION = """\
## 摘要
本次变更修复了认证模块的安全漏洞，将明文密码比较替换为 bcrypt 哈希验证，并新增登录事件日志记录（含 IP 地址），提升账户安全性。

## 改动内容
- **`src/auth/login.py`**：将 `user.password_hash == hash(password)` 的明文比较替换为 `verify_password()` 函数调用，使用 `bcrypt.checkpw` 进行安全验证
- **`src/auth/login.py`**：新增 `log_login_event()` 调用，记录用户 ID 和来源 IP 地址
- **`src/auth/models.py`**：为 `User` 数据类新增 `last_login_ip` 字段（默认空字符串）

## 测试要点
- 验证使用正确密码可成功登录，且 `last_login_ip` 字段被正确填充
- 验证使用错误密码返回 None，不创建会话
- 验证 `verify_password` 对 bcrypt 哈希正确校验
- 验证 `log_login_event` 记录正确的用户 ID 和 IP
- 确认现有登录测试用例不被破坏（需更新 mock）\
"""

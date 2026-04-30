# GitHub 上传说明

目标仓库：

```text
https://github.com/LONG10222/-NHANES-Meta-
```

本地已经完成：

```bash
git init
git branch -M main
git remote add origin https://github.com/LONG10222/-NHANES-Meta-.git
git config http.version HTTP/1.1
```

上传前检查：

```bash
git status
git add .
git commit -m "Initial diabetic foot TCM agent project"
git push -u origin main
```

说明：

- `.venv/` 已忽略，不上传虚拟环境。
- `data/raw/nhanes/**/*.XPT` 已忽略，不上传 NHANES 原始大文件。
- 已保留处理后演示数据、模型、报告、知识库和模板，便于课程展示复现。
- 如果 GitHub 推送要求登录，请按终端提示使用 GitHub 账号、token 或 SSH key。
- 如果再次出现 HTTP2 网络错误，可保留当前仓库级配置 `git config http.version HTTP/1.1` 后重试。

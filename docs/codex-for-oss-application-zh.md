# Codex for OSS 申请准备指南

这个仓库可以作为真实开源项目发布，但申请时必须填写真实信息。不要填写不存在的星标数、下载量、维护者身份或用户采用情况。

## 申请页看重什么

- 公开 GitHub 仓库。
- 申请人是主要维护者或核心维护者。
- 项目活跃维护：PR 评审、issue 分类、版本发布、持续维护职责。
- 项目有实质使用量、广泛采用度，或能说明对软件生态的重要性。
- API 额度应用于核心 OSS 维护工作，例如 PR 评审、维护自动化、发布工作流。

## 发布前建议

1. 把仓库推到 GitHub，并设置为 public。
2. 核对仓库链接和 maintainer 信息。
3. 跑通 CI，并创建第一个 release，例如 `v0.1.0`。
4. 用真实项目数据生成 `report.md` 和 `metrics.json`。
5. 开几个真实 issue：roadmap、good first issue、bug 或 enhancement。
6. 邀请真实用户试用，收集 stars、forks、issue、PR、下载量或下游使用证据。

## 表单字段草稿

### GitHub 代码仓库 URL

`https://github.com/forest520/oss-signal-kit`

### 说明你的角色

主要维护者

### 为什么这个代码仓库符合要求？（最多 500 字）

早期版本可先不要提交，等有真实采用证据后再更新。草稿：

> OSS Signal Kit 是一个本地优先的开源维护者工具，我是主要维护者。它把 GitHub issue/PR 导出转换为维护摘要、过期任务、PR 评审队列、标签热点和贡献者信号，帮助维护者更快完成 issue 分类、PR 评审准备和发布计划。当前指标请以真实 GitHub stars、forks、下载量、贡献者和使用案例更新后提交。

### 你将如何针对自己的项目使用 API 额度？（最多 500 字）

> 我会把 API 额度用于核心 OSS 维护工作：对 PR 生成评审摘要和风险清单，对 issue 进行聚类和标签建议，生成 release note 草稿、维护者交接摘要和高评论线程摘要。所有 API 调用都会是 opt-in、可审计、可关闭，不上传无关数据，也不会替代维护者最终判断。

### 还有其他需要说明的事项吗？（最多 500 字）

> 仓库会保持公开，CI、贡献指南、安全政策和行为准则已准备好。申请前会用真实仓库导出生成维护报告，并更新 stars、forks、下载量、用户反馈、贡献者数量和 release 记录，确保表单信息准确完整。

## 命令生成草稿

```bash
oss-signal-kit brief \
  --issues issues.json \
  --prs prs.json \
  --repo repo.json \
  --out report.md \
  --json-out metrics.json

oss-signal-kit application \
  --profile examples/project-profile.json \
  --summary metrics.json \
  --out application-draft.md
```

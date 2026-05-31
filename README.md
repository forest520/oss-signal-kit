# OSS Signal Kit

Local-first maintainer analytics for open-source projects.

OSS Signal Kit turns GitHub issue and pull-request exports into a concise
maintenance brief: triage pressure, stale work, review queue health, active
contributors, release risks, and a draft application note for maintainer support
programs.

The project is intentionally small and dependency-free. It is meant for
maintainers who want a reproducible snapshot before a weekly triage session,
release review, funding application, or contributor handoff.

## Why this exists

Maintainers are often asked to prove that a project is active and important, but
the evidence is scattered across issues, PRs, labels, releases, and discussion.
This CLI creates a repeatable, auditable summary from exported repository data
without uploading private maintainer notes to another service.

## Features

- Generate a Markdown maintainer brief from GitHub issue and PR JSON exports.
- Compute stale issues, review queue size, blocked PRs, label hotspots, and
  contributor activity.
- Produce a compact JSON metrics file for dashboards or automation.
- Draft truthful 500-character application answers from a project profile.
- Redact common secrets from pasted logs before opening a public issue.

## Install

From a checkout:

```powershell
git clone https://github.com/forest520/oss-signal-kit.git
cd oss-signal-kit
python -m pip install -e .
```

During local development without installing:

```powershell
$env:PYTHONPATH = "src"
python -m oss_signal_kit brief --issues examples/issues.json --prs examples/prs.json --repo examples/repo.json --out report.md --json-out metrics.json
```

## Export GitHub data

The CLI accepts JSON created by GitHub CLI:

```bash
gh issue list --state all --limit 200 \
  --json number,title,state,labels,author,createdAt,updatedAt,comments,url \
  > issues.json

gh pr list --state all --limit 200 \
  --json number,title,state,labels,author,createdAt,updatedAt,isDraft,reviewDecision,mergeStateStatus,url \
  > prs.json

gh repo view OWNER/REPO \
  --json nameWithOwner,description,stargazerCount,forkCount,watchers,primaryLanguage,url \
  > repo.json
```

## Usage

Create a maintainer brief:

```bash
oss-signal-kit brief \
  --issues issues.json \
  --prs prs.json \
  --repo repo.json \
  --out report.md \
  --json-out metrics.json
```

Create an application draft:

```bash
oss-signal-kit application \
  --profile examples/project-profile.json \
  --summary metrics.json \
  --out application-draft.md
```

Redact logs before sharing them publicly:

```bash
oss-signal-kit redact --input debug.log --out debug.redacted.log
```

## Example output

See [examples/report.md](examples/report.md) for a generated brief and
[docs/codex-for-oss-application-zh.md](docs/codex-for-oss-application-zh.md)
for a Chinese application preparation guide.

## Project status

This is an early project. The first public milestone is a stable local CLI that
helps maintainers prepare weekly triage summaries. The next milestones are:

- richer GitHub Actions examples;
- release-note drafting from merged PRs;
- optional OpenAI/Codex review hooks with explicit user consent;
- language packs for non-English maintainer reports.

## Contributing

Bug reports, fixtures from real projects, and small workflow improvements are
welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md) before opening a PR.

## License

MIT. See [LICENSE](LICENSE).

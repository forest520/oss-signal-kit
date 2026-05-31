# Contributing

Thanks for helping improve OSS Signal Kit.

## Good first contributions

- Add fixtures from public repositories.
- Improve the report wording for specific maintainer workflows.
- Add support for another export format.
- Improve stale-work heuristics.
- Expand tests around GitHub CLI edge cases.

## Development

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/oss-signal-kit.git
cd oss-signal-kit
python -m pip install -e .
python -m unittest discover -s tests
```

## Pull request checklist

- Keep the CLI dependency-free unless there is a strong maintainer reason.
- Add or update tests for behavior changes.
- Avoid collecting telemetry or sending repository data to third-party services.
- Keep generated application text truthful and clearly based on provided data.

## Maintainer workflow

The default review policy is small, focused PRs. Larger changes should start as
an issue so maintainers can discuss scope and migration risk before code review.

# Repository Instructions

- Keep the package dependency-free unless a new dependency removes substantial
  complexity.
- Prefer deterministic output so generated reports can be reviewed in pull
  requests.
- Do not add telemetry or network calls to the core CLI.
- Application-draft features must never fabricate stars, downloads, maintainer
  status, or adoption claims.
- Tests should run with `python -m unittest discover -s tests`.

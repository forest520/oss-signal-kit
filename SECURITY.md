# Security Policy

## Supported versions

Security fixes are currently provided for the latest release only.

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability. Use GitHub
private vulnerability reporting if it is enabled on the repository, or contact
the maintainer through the repository owner profile.

## Data handling

OSS Signal Kit is local-first. The CLI reads files from disk and writes reports
to disk. It does not call network services or upload issue, PR, or maintainer
data.

The `redact` command is a convenience filter, not a full data-loss prevention
tool. Review redacted logs manually before publishing them.

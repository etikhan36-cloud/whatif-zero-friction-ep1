# Security Policy

## Supported Versions
Only the latest `main` branch is actively maintained.

## Reporting a Vulnerability
Please **do not** open a public GitHub issue for security vulnerabilities (especially anything involving exposed tokens, unsafe path handling, or malicious notebook execution).

Instead, report vulnerabilities privately via GitHub's **Security → Advisories → Report a vulnerability** tab on:
https://github.com/etikhan36-cloud/whatif-zero-friction-ep1/security/advisories

You can expect an initial acknowledgment within **7 days**.

## Security Best Practices for Colab Users
- Never hardcode `GITHUB_TOKEN` or `HF_TOKEN` inside notebook cells. Use **Google Colab Secrets** (`userdata.get(...)`).
- Only run notebooks from trusted forks and review `subprocess` commands before executing.

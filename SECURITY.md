# Security

## Supported scope

This repository includes local analytics code, Streamlit applications and generated synthetic artifacts.
Security reports should include reproducible evidence and a minimal impact assessment.

## Reporting a vulnerability

Report suspected vulnerabilities privately to the project owner. Include:

- affected file or component;
- reproduction steps;
- expected and observed behavior;
- relevant logs, with secrets removed;
- suggested remediation, if available.

Do not publish sensitive details, credentials or exploit steps in an issue before the owner has reviewed the report.

## Secrets

- No secrets or API keys are required for normal local execution.
- Do not commit `.env` files, tokens, passwords or private keys.
- Use `.env.example` only for documented, non-secret configuration.
- Remove secrets from logs and screenshots before publication.

## Dependency review

The repository pins dependencies and runs `pip-audit` in CI. A successful scan is a point-in-time check,
not a guarantee of future security or regulatory compliance.

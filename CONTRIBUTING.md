# Contributing

Contributions to the Cryptographic Inventory & PQC Risk Assessment framework are welcome. The project prioritizes correctness, security, maintainability, extensibility, and reproducibility.

## Development Setup

Fork and clone the repository, then create a focused feature branch.

Install dependencies and Git hooks:

```bash
uv sync --locked
uv run --locked pre-commit install
```

## Engineering Guidelines

- Keep changes focused, cohesive, and independently testable.
- Respect architectural boundaries and established domain contracts.
- Avoid unnecessary dependencies, duplication, and complexity.
- Use clear naming, type annotations, and appropriate documentation.
- Validate inputs explicitly and handle failures transparently.
- Never commit credentials, private keys, or sensitive cryptographic evidence.
- Discuss significant architectural changes before implementation.

## Testing and Quality

Add or update tests for new functionality, behavioral changes, and bug fixes. Include invalid inputs and boundary conditions where appropriate.

Run the complete test suite:

```bash
uv run --locked pytest -q
```

Run automated quality checks:

```bash
uv run --locked pre-commit run --all-files
```

All applicable tests and quality checks should pass before submitting changes.

## Documentation

Update relevant documentation when changing public interfaces, architectural decisions, configuration, assessment policies, or application behavior.

## Pull Requests

Provide a concise description of the change, its rationale, and how it was verified. Identify relevant limitations, compatibility implications, or security considerations.

## Security

Report security vulnerabilities according to [SECURITY.md](SECURITY.md). Do not disclose sensitive information in public issues or pull requests.

## Collaboration

Maintain respectful, constructive, and professional communication.

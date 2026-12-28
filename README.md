# Cryptographic Inventory & PQC Risk Assessment

A Python framework for cryptographic asset discovery, evidence collection, security assessment, and post-quantum cryptography (PQC) migration planning.

**Status:** Active development
**Python:** 3.12+ (development: 3.15.2)
**License:** MIT

## Overview

Effective cryptographic modernization requires understanding where cryptography is used, how it is configured, and which dependencies require further investigation.

This project aims to provide an extensible foundation for cryptographic inventory, evidence-driven assessment, crypto-agility, and modernization planning.

## Capabilities

### Implemented

- TLS endpoint scanning and certificate metadata extraction.
- Structured evidence collection, validation, and JSON persistence.
- Extensible assessment policies and explainable findings.
- Markdown and HTML report generation.
- Configurable workspaces and automated assessment workflows.

### Under Development

- Domain-driven cryptographic asset and relationship modeling.
- Asset identifier normalization and identity resolution.
- Evidence provenance and inventory management.
- Expanded cryptographic discovery and assessment policies.
- Cryptographic Bill of Materials (CBOM) interoperability.
- PQC migration planning and continuous assurance.

## Architecture

The framework separates domain models, application services, evidence collection, assessment, persistence, and reporting.

The architecture is evolving toward a modular, domain-driven design that supports extensibility, testability, and cryptographic agility.

See the [architecture documentation](docs/architecture/) for design decisions and implementation direction.

## Getting Started

### Requirements

- Python 3.12 or later.
- [uv](https://docs.astral.sh/uv/) for dependency and environment management.
- OpenSSL for key-establishment evidence collection.

### Installation

```bash
git clone https://github.com/git-loa/cryptographic-inventory-pqc-risk-assessment.git
cd cryptographic-inventory-pqc-risk-assessment
uv sync --locked
```

The preferred development interpreter is specified in `.python-version`, and resolved dependencies are maintained in `uv.lock`.

## Usage

Display available commands:

```bash
uv run --locked pqc-assessment --help
```

List registered assessment policies:

```bash
uv run --locked pqc-assessment policies
```

Collect TLS evidence:

```bash
uv run --locked pqc-assessment scan --targets example.com
```

Assess collected evidence:

```bash
uv run --locked pqc-assessment assess --input pqc-assessment/evidence/tls_scans.json --policies A1
```

Generate an assessment report:

```bash
uv run --locked pqc-assessment report --input pqc-assessment/assessments/assessment_runs.json
```

Execute the complete workflow:

```bash
uv run --locked pqc-assessment run --targets example.com --policies A1 --all-formats
```

Use `<command> --help` for command-specific options.

### Workspace

The application initializes a configurable workspace automatically:

```text
pqc-assessment/
├── config/
├── evidence/
├── assessments/
├── reports/
└── logs/
```

## Assessment Methodology

The implemented policy, **A1 — TLS Configuration Quality**, evaluates:

- Negotiated TLS version.
- Negotiated cipher suite.
- Certificate public-key algorithm.
- Certificate signature algorithm.

Findings are classified as `acceptable`, `acceptable_with_review`, `unacceptable`, or `unknown`, according to implemented rules and available evidence.

See the [assessment methodology](docs/assessment/assessment-methodology.md) and [A1 policy](docs/policies/A1.md) for detailed rules and limitations.

## Development

Install Git hooks:

```bash
uv run --locked pre-commit install
```

Run tests:

```bash
uv run --locked pytest -q
```

Run quality checks:

```bash
uv run --locked pre-commit run --all-files
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## Documentation

- [Documentation index](docs/README.md)
- [Architecture](docs/architecture/)
- [Domain design](docs/architecture/domain/)
- [Assessment methodology](docs/assessment/)
- [Assessment policies](docs/policies/)
- [Standards and references](docs/standards/)

## Limitations and Responsible Use

This framework is under active development and is not a substitute for a comprehensive security audit or PQC readiness assessment.

- Findings are limited to collected evidence and implemented assessment rules.
- Certificate metadata extraction does not establish certificate trust or hostname validity.
- Key-establishment observations from separate handshakes may differ from the primary scan.
- Comprehensive cryptographic inventory and migration assessment remain under development.

Only scan systems you own or have explicit authorization to assess.

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

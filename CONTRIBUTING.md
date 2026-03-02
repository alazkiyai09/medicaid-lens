# Contributing to MedicaidLens

First off, thank you for considering contributing to MedicaidLens! It's people like you that make this tool better for everyone trying to understand public healthcare spending.

## Development Setup

1. Fork and clone the repository.
2. Ensure you have Python 3.12+ and Node.js 20+ installed.
3. Install dependencies:
   ```bash
   make setup
   ```
4. Generate development data:
   ```bash
   make data
   ```

## Workflow

1. Create a new branch for your feature or bugfix (`git checkout -b feature/your-feature-name`).
2. Make your changes.
3. Keep your commits clean and descriptive.
4. Ensure all tests pass.
   ```bash
   make test
   ```
5. Submit a Pull Request.

## Code Standards

**Backend (Python):**
- Use `ruff` for linting and formatting.
- Write unit tests for new API endpoints.
- Ensure type hints are used everywhere.

**Frontend (React/TypeScript):**
- Follow standard React Hooks patterns.
- Ensure strict TypeScript typing (avoid `any`).
- Use Tailwind classes for all styling.

## Reporting Bugs

When filing a bug report, please include:
- A description of the issue.
- Steps to reproduce it.
- Expected vs. actual behavior.
- Screenshots if applicable.

Thanks again for contributing!

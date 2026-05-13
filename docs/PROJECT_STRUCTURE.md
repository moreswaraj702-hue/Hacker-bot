# Project Structure

## Purpose

This scaffold separates code, data, configuration, automation, and tests so the project can grow cleanly.

## Folder Roles

- `app/`: Main application code.
- `app/api/`: HTTP or CLI-facing interfaces.
- `app/core/`: Settings, constants, shared setup.
- `app/models/`: Schemas, entities, and typed contracts.
- `app/pipelines/`: End-to-end workflows like ingest, parse, analyze, report.
- `app/services/`: Reusable service logic and third-party integrations.
- `app/utils/`: Small helper functions.
- `config/`: YAML or TOML configuration.
- `data/`: Local datasets and generated data assets.
- `data/external/books/`: External PDFs and reference books.
- `data/raw/text/`: Raw extracted text before cleanup or processing.
- `docs/`: Architecture and process notes.
- `docs/guides/`: Beginner-friendly supporting guides.
- `notebooks/`: Experiments and one-off analysis.
- `scripts/`: Setup and automation scripts.
- `scripts/setup/`: Setup-specific automation scripts.
- `tests/`: Unit and integration tests.

## Notes

- The existing `hackerbot/` folder appears to be a local virtual environment and is ignored.
- Source material has been moved into `data/external/books/`.

## File Guide

- `README.md`: Top-level overview of the project and its folder layout.
- `.gitignore`: Prevents local environment files, caches, logs, and generated data from being committed.
- `.env.example`: Template for environment variables such as API keys and app settings.
- `pyproject.toml`: Python project metadata and tool configuration.
- `requirements.txt`: Plain dependency list for installing project packages.
- `app/__init__.py`: Marks `app` as a Python package.
- `app/main.py`: Main entry point for starting or smoke-testing the app.
- `app/api/__init__.py`: Placeholder package for API or interface-related code.
- `app/core/__init__.py`: Placeholder package for shared core configuration and setup logic.
- `app/models/__init__.py`: Placeholder package for schemas, entities, and typed models.
- `app/pipelines/__init__.py`: Placeholder package for end-to-end workflows like ingest or analysis.
- `app/services/__init__.py`: Placeholder package for reusable business logic and integrations.
- `app/utils/__init__.py`: Placeholder package for helper functions and utilities.
- `config/settings.yaml`: Central app configuration for names, modes, and paths.
- `docs/PROJECT_STRUCTURE.md`: Documentation for the project layout and file purposes.
- `docs/guides/FILE_PURPOSES.md`: Beginner-friendly explanation of folders and files.
- `notebooks/README.md`: Notes for how to use the notebooks folder.
- `scripts/setup/bootstrap.ps1`: Starter automation script for setup tasks.
- `tests/__init__.py`: Marks the tests folder as a Python package.
- `tests/unit/test_smoke.py`: Basic test that checks the app entry point runs.
- `tests/integration/.gitkeep`: Keeps the empty integration-test folder in version control.
- `data/raw/.gitkeep`: Keeps the raw-data folder in version control.
- `data/raw/text/output.txt`: Raw extracted text from the source PDF.
- `data/interim/.gitkeep`: Keeps the interim-data folder in version control.
- `data/processed/.gitkeep`: Keeps the processed-data folder in version control.
- `data/external/.gitkeep`: Keeps the external-data folder in version control.
- `data/external/books/Network Basics for Hacker.pdf`: Original source PDF stored as external input data.

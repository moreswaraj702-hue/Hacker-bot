# File Purposes

This file explains the purpose of each main folder and file in simple language.

## Root Files

### `README.md`
This is the first file someone usually reads. It gives a quick overview of the project, the folder structure, and how to get started.

### `.gitignore`
This file tells Git which files and folders should not be tracked. We use it to ignore things like the local virtual environment, cache files, logs, and generated outputs.

### `.env.example`
This is a sample environment file. It shows which secret keys or settings the project may need, such as an API key.

### `pyproject.toml`
This is the main Python project configuration file. It stores project metadata like the project name, version, and test settings.

### `requirements.txt`
This file lists Python packages that the project needs. When we add libraries later, their names will go here.

### `docs/guides/FILE_PURPOSES.md`
This document explains what each important file and folder is used for.

## Main Application Folder

### `app/`
This folder contains the main source code for the project.

### `app/__init__.py`
This marks the `app` folder as a Python package so Python can import code from it.

### `app/main.py`
This is the main starting point of the application. When we want to run the project, this file can be used as the entry point.

### `app/api/`
This folder is for API-related code. If the project later uses FastAPI, Flask, or a command interface, that logic can be placed here.

### `app/api/__init__.py`
This marks the `api` folder as a package.

### `app/core/`
This folder is for core setup code, shared configuration, constants, and app-wide logic.

### `app/core/__init__.py`
This marks the `core` folder as a package.

### `app/models/`
This folder is for data models, schemas, or structured objects used across the project.

### `app/models/__init__.py`
This marks the `models` folder as a package.

### `app/pipelines/`
This folder is for end-to-end workflows. For example, reading PDFs, cleaning text, sending it to an AI model, and producing output can all be organized as pipelines.

### `app/pipelines/__init__.py`
This marks the `pipelines` folder as a package.

### `app/services/`
This folder is for reusable business logic. If the project talks to OpenAI, reads files, or processes documents, those services can live here.

### `app/services/__init__.py`
This marks the `services` folder as a package.

### `app/utils/`
This folder is for small helper functions that support the project.

### `app/utils/__init__.py`
This marks the `utils` folder as a package.

## Config Folder

### `config/`
This folder contains configuration files for the project.

### `config/settings.yaml`
This file stores app settings such as the app name, environment mode, debug status, and path locations.

## Data Folder

### `data/`
This folder stores datasets and project-generated data.

### `data/raw/`
This is where original input data should go. These files should stay unchanged as much as possible.

### `data/raw/text/`
This folder stores raw text files, such as extracted text from PDFs.

### `data/raw/text/output.txt`
This file contains raw extracted text from a source PDF. It can later be cleaned, chunked, summarized, or analyzed.

### `data/interim/`
This is for temporary or partially processed data.

### `data/processed/`
This is for cleaned or final data that is ready to use in the app.

### `data/external/`
This is for data that comes from outside sources.

### `data/external/books/`
This folder stores external books, PDFs, and other source reference files.

### `data/external/books/Network Basics for Hacker.pdf`
This is the original source PDF kept in the project as external input material.

### `.gitkeep` files inside `data/`
These files are tiny placeholders that keep empty folders saved in version control.

## Docs Folder

### `docs/`
This folder stores written documentation about the project.

### `docs/PROJECT_STRUCTURE.md`
This explains the project structure and gives a technical overview of how folders are organized.

### `docs/guides/`
This folder stores simpler, beginner-friendly guides that support the main documentation.

### `docs/guides/FILE_PURPOSES.md`
This guide explains the purpose of each important file and folder in plain language.

## Notebook Folder

### `notebooks/`
This folder is for experiments, rough ideas, analysis, and testing code interactively in Jupyter notebooks.

### `notebooks/README.md`
This explains how the notebooks folder should be used.

## Scripts Folder

### `scripts/`
This folder stores helper scripts for setup or automation.

### `scripts/setup/`
This folder stores setup-related scripts.

### `scripts/setup/bootstrap.ps1`
This is a PowerShell script placeholder. It can later be used to automate setup steps for Windows.

## Tests Folder

### `tests/`
This folder contains test code.

### `tests/__init__.py`
This marks the tests folder as a package.

### `tests/unit/`
This folder is for small tests that check one function or one feature at a time.

### `tests/unit/test_smoke.py`
This is a very basic test that checks whether the app entry point runs correctly.

### `tests/integration/`
This folder is for bigger tests that check how multiple parts of the system work together.

### `tests/integration/.gitkeep`
This keeps the empty integration folder in version control.

## Existing Folder in Your Workspace

### `hackerbot/`
This appears to be your local Python virtual environment. It contains installed packages, Python executables, Jupyter files, and supporting tools.

Important:
This folder is not the main project code. It is the local environment used to run the project.

### `books/`
This older folder has been replaced by `data/external/books/` so source material now follows the project structure.

## In Short

If you want the simplest mental model:

- `app/` = actual project code
- `config/` = settings
- `data/` = input and output data
- `docs/` = explanations
- `notebooks/` = experiments
- `scripts/` = automation helpers
- `tests/` = testing code
- `hackerbot/` = your virtual environment, not app logic

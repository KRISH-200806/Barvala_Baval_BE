---
tags:
    - vscode
---
# Recommended Configuration for VSCode

This document is a recommended configuration for Visual Studio Code (VSCode) when working
on the backend project.

## Plugins

- Python
- markdownlint
- DotEnv
- Docker
- TOML Language Support

## Settings

In `.vscode/settings.json`

```json
{
    "editor.rulers": [
        120
    ],
    "python.terminal.activateEnvironment": false,
    "python.testing.pytestArgs": [
        "src/tests"
    ],
    "python.testing.unittestEnabled": false,
    "python.testing.pytestEnabled": true,
    "markdownlint.config": {
        "MD007": {
            "indent": 4
        },
        "MD013": {
            "line_length": 88
        }
    }
}
```

## Launch

In `.vscode/launch.json`

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Django",
            "type": "python",
            "request": "launch",
            "cwd": "${workspaceFolder}/src",
            "program": "sabhaya_parivar/manage.py",
            "args": [
                "runserver"
            ],
            "django": true,
            "autoStartBrowser": false
        }
    ]
}

```

# Code of Conduct

## Coding Standards

All code in this repository must adhere to the coding standards and best practices described in the `docs/conventions/` folder. These conventions ensure code consistency, maintainability, and a smooth developer experience across the team.

Please review the following convention documents before contributing:

- [Python Conventions](conventions/01-python.md) - General Python patterns and import styles
- [Exception Handling](conventions/02-exceptions.md) - Error handling best practices
- [Django Conventions](conventions/03-django.md) - Django model/view patterns
- [Django REST Framework](conventions/04-django-rest-framework.md) - DRF serializer and view patterns
- [Logging](conventions/05-logging.md) - Logging best practices
- [Celery](conventions/06-celery.md) - Async task patterns
- [HTML Templates](conventions/07-html.md) - Template guidelines
- [Folder Structure](conventions/08-folder-structure.md) - Layered architecture
- [Testing](conventions/09-testing.md) - Test organization and patterns
- [Pull Requests](conventions/10-pull-requests.md) - PR submission guidelines
- [Emoji Shorthand](conventions/11-shorthand.md) - Commit message emojis
- [Terraform](conventions/12-terraform.md) - Infrastructure as code standards

**Before submitting any code, ensure you run the quality checks**:

```bash
inv format  # Auto-format code
inv lint    # Lint code
inv typing  # Type check
inv test    # Run tests
```

Adherence to these standards is not optional—it's a requirement for all contributions to maintain code quality and team productivity.

# Development workflow

1. Create a feature branch.
2. Add or update tests with each implementation.
3. Run `make check` before opening a pull request.
4. Do not commit raw competition data, generated indexes, model weights, or predictions.
5. Keep dataset-specific code behind adapters and domain interfaces.

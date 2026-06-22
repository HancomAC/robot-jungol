# Contributing

Contributions are welcome when they keep the public API small and compatible with existing Jungol judge environments.

## Development Setup

```sh
python -m pip install -e ".[dev]"
python -m unittest discover -s tests
```

## Compatibility Notes

- Keep `from robot import ...` working for existing problem statements.
- Keep `robot_judge` stable for judge runners that capture action logs.
- Prefer additive API changes unless a breaking change is unavoidable.
- Add or update tests for behavior changes.

## Release Checklist

1. Update `CHANGELOG.md`.
2. Run `python -m unittest discover -s tests`.
3. Run `python -m build` and inspect the generated distributions.

# SuomiAppi

Vocabulary training app with flashcards, writing and listening, for computers and
Android. It is at an early stage and cannot be used for practice yet. The plan is in
[docs/design.md](docs/design.md).

## Development

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync --all-groups             # create the environment
uv run pre-commit install        # check the code at every commit
uv run pytest --cov              # run the tests
uv run sphinx-build -W docs docs/_build/html
```

The Android test app is in [experiments/android_test](experiments/android_test).

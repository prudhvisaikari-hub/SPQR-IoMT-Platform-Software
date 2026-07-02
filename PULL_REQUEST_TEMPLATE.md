## Pull Request Checklist

Thank you for contributing to SPQR-IoMT! Please confirm the following before submitting:

### Code Quality
- [ ] Code follows the project style (passes `ruff check .` and `ruff format .`)
- [ ] Type hints added for all new public functions/methods
- [ ] `mypy` passes with no new errors

### Testing
- [ ] New tests added for new functionality
- [ ] All existing tests still pass (`pytest tests/ -m "not slow"`)
- [ ] Coverage is maintained or improved

### Documentation
- [ ] Docstrings added/updated for all public functions
- [ ] CHANGELOG.md updated with a description of changes under `[Unreleased]`
- [ ] README.md updated if the public interface changed

### Research Integrity
- [ ] Any new experiment outputs are reproducible with a fixed seed
- [ ] Benchmark results that changed are explained in the PR description
- [ ] No real patient data or proprietary datasets are committed

### Security
- [ ] `bandit` passes with no new HIGH severity issues
- [ ] No secrets, API keys, or credentials committed

---

### Description of Changes

<!-- Describe what you changed and why -->

### Related Issues

<!-- Closes #XXX -->

### Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Research experiment / benchmark
- [ ] Documentation update
- [ ] Refactoring
- [ ] CI/CD improvement

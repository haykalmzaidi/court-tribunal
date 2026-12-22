## Summary

<!-- What changes, and why? -->

## Type

- [ ] Bug fix
- [ ] Feature
- [ ] Documentation
- [ ] Refactor / cleanup
- [ ] Tooling / CI

## Test plan

```bash
python -m unittest discover -s tests -v
python -m py_compile ".opencode/skills/court/court.py" ".court/docket_gen.py" "install.py"
```

## Checklist

- [ ] Tests pass locally (and new tests were added for behavior changes).
- [ ] No third-party dependencies were added to the engine.
- [ ] No private trial records, case files, or generated dockets are included.
- [ ] Documentation updated where behavior changed.
- [ ] Upstream MIT attribution is preserved.

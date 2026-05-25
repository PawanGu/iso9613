# Contributing

Bug reports, feature requests, and pull requests are welcome.

## Reporting bugs

Open an issue with:

1. A minimal reproducible example (the smallest piece of code that
   triggers the problem).
2. The expected output and the actual output, including any traceback.
3. The output of `pip show iso9613` and `python --version`.

If the bug is a numerical disagreement with the standard, please cite
the specific equation or table you are comparing against.

## Setting up a development environment

```bash
git clone https://github.com/PawanGu/iso9613.git
cd iso9613
pip install -e ".[dev]"
pytest tests/
```

## Coding style

- Code follows PEP 8 with line lengths up to ~88 characters.
- Public functions and classes have docstrings in NumPy style.
- Constants are named in `UPPER_SNAKE_CASE`; everything else in
  `lower_snake_case` per PEP 8.
- Where the implementation transcribes an equation from the standard,
  the docstring cites the equation number (e.g. "eq. 5 of ISO 9613-1").

## Testing

All new code should come with tests. The existing suite is in
`tests/test_propagation.py` and uses pytest. A new function added to
the propagation module is expected to have at least:

- A check against any limiting case that has an analytic answer.
- A monotonicity or scaling check (e.g. doubling the distance, varying
  a parameter and confirming the right behaviour).
- Where applicable, a quantitative validation against a published
  reference value.

Run the tests before submitting a pull request:

```bash
pytest tests/ -v
```

## Adding a new propagation term

If you want to add support for a part of ISO 9613-2 that is not yet
implemented (e.g. A_misc, image-source reflections, double-diffraction
barriers), the steps are:

1. Open an issue first to discuss the scope and the input parameters.
2. Implement the term in its own module under `iso9613/`, following
   the pattern of `_ground.py` (private module with implementation,
   re-exported through `__init__.py` if it is part of the public API).
3. Cite the standard's equation numbers in the docstring.
4. Add tests covering at least one limiting case and one quantitative
   reference value (from the standard or from a peer-reviewed source).
5. Update `docs/limitations.md` to remove the item from the
   "not implemented" table and to summarise what was added.

## Pull request checklist

- [ ] Tests added or updated.
- [ ] `pytest tests/` passes.
- [ ] Docstrings cite the relevant standard sections.
- [ ] `docs/` updated where the change affects user-visible behaviour
      or scope.
- [ ] `CHANGELOG.md` updated under "Unreleased".

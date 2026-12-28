# Test suites

The suite directory names identify what is being tested:

| Suite                 | Owns                                                      | When it runs              |
| --------------------- | --------------------------------------------------------- | ------------------------- |
| `build/`              | Plugin definition and assembly code in `src/marketplace/` | Unmarked fast tests in commit; integration-marked tests in hosted CI |
| `repository/`         | This repository's own command and validation tools        | Unmarked fast tests in commit; integration-marked tests in hosted CI |
| `shipping/`           | Built plugins as installable packages                     | Hosted exact-head CI and explicit complete local `ci`       |
| `evaluation-harness/` | Shared pressure-campaign runner and scanner               | When that harness changes |

Skill code, instruction behavior, and pressure cases belong to the skill under `skills/<skill-id>/tests/`. Run the changed skill's tests explicitly. The builder copies ship-ready tests with that skill and excludes `tests/evaluator-only/`, caches, and run results.

The canonical lanes are `tests-fast`, `tests-integration`, and `tests-shipping`. `tests-build` and `tests-repository` remain focused compatibility suites. Default pytest discovery covers the build, repository, and shipping directories only; it does not collect every test file in the repository.

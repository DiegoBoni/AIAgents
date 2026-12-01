---
description: Validate implementation against spec acceptance criteria.
arguments: (optional) Path to spec directory. If omitted, reads from .ai/current.
output: specs/<type>/<slug>/review.md
---

## User Input

```text
$ARGUMENTS
```

## Steps

1. Resolve spec directory from arguments or `.ai/current`.
2. Read acceptance criteria from `spec.md`.
3. Get changed files via `git diff --name-only HEAD`, plus new untracked files via `git ls-files --others --exclude-standard` (they do not appear in `git diff`).
4. Read changed files relevant to this spec's domains.
5. For each criterion (by its `AC` ID): check implementation and test coverage.
   - ✅ green: implemented + tested
   - ⚠️ amber: implemented, no test
   - ❌ red: not found
6. Check quality gates from `plan.md`.
7. Save `review.md` in the spec directory. Start it with `<!-- verdict: green | amber | red -->` (the worst status) and give one row per criterion: ID, status, evidence (`file:line`, test name).
8. Return verdict and gaps.

## Rules

- Load only domain sections matching the spec's tasks.
- Do not run tests — check test file coverage.
- Save review.md even when all green.
- A criterion that no task covers is a gap: report it, and mark it ❌ if the code does not implement it.

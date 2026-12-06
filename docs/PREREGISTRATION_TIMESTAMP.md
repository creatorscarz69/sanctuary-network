# Pre-registration timestamp

PREREGISTRATION.md was locked as **version 1.0 on 2026-12-06 (America/New_York)**. Timestamp of record = the hash of the git commit that first contains the line `**Status: LOCKED**` (owner decision: GitHub commit hash instead of OSF, ADR-0017).

- **Lock commit (timestamp of record): `266ecd055a491ddfcbfc9840e06fd0f176a1ce4a`** (2026-12-06, America/New_York), https://github.com/creatorscarz69/sanctuary-network/commit/266ecd055a491ddfcbfc9840e06fd0f176a1ce4a. Recorded here by the following commit, because a commit cannot contain its own hash.
- Git tag: `preregistration-v1.0` points at the lock commit.
- Check: `git log --diff-filter=M -S"Status: LOCKED" --format=%H -- PREREGISTRATION.md | tail -1` prints it.
- A commit is a public timestamp only once pushed to https://github.com/creatorscarz69/sanctuary-network. GitHub's own record of the push time is the corroboration; commit dates inside git can be set by the committer.

# A merge blocked by a failing required check

On 2026-12-17 a failing required status check refused a merge on this
repository, and `proof/merge-gate-transcript.json` holds what the GitHub API
said while it happened. The sentence the whole repository exists for:

```
PUT /repos/fkberthold/drill-merge-gate/pulls/5/merge
HTTP 405
{
  "message": "Required status check \"gate\" is failing.",
  "documentation_url": "https://docs.github.com/articles/about-protected-branches"
}
```

Pull request [#5](https://github.com/fkberthold/drill-merge-gate/pull/5) is
still there to read.

## Why one blocked pull request is not evidence

`mergeable_state: blocked` says a pull request cannot be merged. It does not say
why. A review rule, a draft, or a branch behind its base all read the same way,
so a screenshot of the word "blocked" proves nothing about the check.

So the same failing check ran three times against the same repository, and only
the requirement changed.

| run | `gate` | required? | `mergeable_state` | the merge |
|---|---|---|---|---|
| [#4](https://github.com/fkberthold/drill-merge-gate/pull/4) control | failure | no | `unstable` | HTTP 200, merged |
| [#5](https://github.com/fkberthold/drill-merge-gate/pull/5) subject | failure | yes | `blocked` | **HTTP 405, refused** |
| #5 again, fixed | success | yes | `clean` | HTTP 200, merged |

One check, three outcomes. The middle row is the claim and the other two are
what make it readable. The control merged a pull request whose tests were
failing, which is the thing a merge gate exists to stop, and it went through
because nothing required the check.

## Over a matrix, which is where gates usually break

A matrix names one check per leg, so requiring `test` requires nothing and
requiring `test (3.11)` pins you to one interpreter. The fix is a second job
that reads the legs' result and reports under a single name.

Pull request [#6](https://github.com/fkberthold/drill-merge-gate/pull/6) broke
the 3.11 leg alone, by removing the `itertools.batched` fallback that only 3.11
needs:

| check | conclusion |
|---|---|
| `test (3.11)` | failure |
| `test (3.12)` | success |
| `test (3.13)` | success |
| `gate` | failure |

`gate` went red, the other two legs stayed green, and the merge came back
HTTP 405 again. The protection was never edited between #5 and #6. It still
required exactly `["gate"]`, which is the point of collapsing the legs.

`fail-fast: false` is load bearing. With it on, the 3.11 failure cancels the
other two legs and they report as cancelled instead of green.

## The configuration

```json
{
  "required_status_checks": { "strict": false, "contexts": ["gate"] },
  "enforce_admins": true,
  "required_pull_request_reviews": null,
  "restrictions": null
}
```

Three of those four values matter and the fourth is a formality.

- `contexts` matches on the name the job reports, not on the job id, not on the
  workflow name. A matrix leg reports `test (3.11)`.
- `strict: false` so that `blocked` can only mean the check. With `strict: true`
  a pull request behind its base is also blocked, and then the reading is
  ambiguous.
- `enforce_admins: true` because the account running this owns the repository.
  Left at its default of false, the owner merges straight past the rule and the
  proof shows nothing about anybody else.
- All four keys have to be present. The API rejects a body that leaves one out,
  even to say `null`.

## Two things that cost real time

**A private repository on the Free plan does not enforce any of this.** The
rules can be configured and they do not bite, so the merge is never blocked and
the whole exercise reports a false green. Public works on every plan, and a
public repository showing the refusal is itself the evidence.

**`mergeable: true` and `mergeable_state: blocked` come back together.** They
answer different questions. `mergeable` is about conflicts and `mergeable_state`
is about whether the merge is allowed. Reading the first one is how you convince
yourself a gate is broken when it's working.

## What's in here

| path | what it is |
|---|---|
| `.github/workflows/gate.yml` | the gate, over 3.11, 3.12 and 3.13, collapsed to one name |
| `src/depot/` | a small package, so the gate has something honest to gate |
| `tests/` | six tests, one of which the proof breaks on purpose |
| `proof/merge-gate-transcript.json` | every API response, with timestamps |

The package is deliberately boring. `rates.quote` bills at a one kilogram floor,
and dropping that floor fails one test out of six on every interpreter.
`manifest.pallets` carries a 3.11 fallback for `itertools.batched`, and dropping
that fails one leg out of three. Each mutation was proved to break what it claims
before the run, on all three interpreters.

## Reproducing it

The run is scripted, in `gate_proof.py` in a separate repository, and it records
rather than asserts. Measured on 2026-12-17:

- The whole sequence took **3 minutes 12 seconds** and **60 API calls**.
- Branch protection was live **0.3 seconds** after the `PUT`, on the first poll.
- `gate` first reported **19.6 seconds** after the pull request opened.
- `mergeable_state` reached `blocked` **0.5 seconds** after the check went red.

The ordering in that script is not arbitrary. A check that has never reported
does not appear in the settings search, so the pull request is opened first and
the requirement is added second.

One honest note on the record. An earlier run of the same script, pull requests
#1 to #3, reported a refusal that read `Required status check "gate" is in
progress.` rather than `is failing.` A read of the pull request's head raced the
push, so the wait for the check settled on the previous commit, already green.
The run looked clean and proved something weaker. The transcript here is the run
after that was fixed, and the fix is a wait on the API agreeing which commit is
the head.

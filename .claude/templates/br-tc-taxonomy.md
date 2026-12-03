# BR → Test-Case Taxonomy

Canonical classification for `/expand-test-coverage` case design. Load this file. Do not restate a smaller rule in a local prompt.

One case per FR/BR is not enough. For each in-scope rule, write a separate case for every distinct situation the statement names. Do not stop after the happy path.

## What to author

| Situation named in the source | Case |
|-------------------------------|------|
| The success path | Positive |
| Each invalid value, missing field, or error code | Negative, using that code and field |
| Each boundary the statement states (min, max, empty, null, zero, length) | Boundary case |
| Each actor or state gate (authorized / not, open / closed, role) | One case per side of the gate |
| Guideline, purpose, or entry criteria with no reject path | Positive only |
| Blocked rule | One documentation case. Not an executable happy path |

Unlisted types follow the same table. If a reject path is implied but the statement does not name the code, field, or limit, open `DQ-nnn` and still write the cases the statement does support. Do not invent the missing parenthetical.

## Do not invent

- Do not add a business rule, error code, field, or limit that the source does not state.
- Do not skip a situation the source does state because another case already cites the same FR/BR.
- Keyword `"validation"` inside a sentence does not by itself create an error code. Use only the code the source gives.

## Incomplete statements

Flag truncated statements (`must match ()`, `values ().`, empty parentheses) as `DQ-nnn` before authoring. Do not fill the blank. Steps may use data from a cited test or domain method; record that path as `source_path`.

## Blocked rules

- `Automated`: `NONE (Blocked)`
- One case that records the owner, the DQ id, and what must not be claimed
- Steps are not an executable path that pretends the rule is implemented

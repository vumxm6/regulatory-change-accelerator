# Stack conventions (Java or Python API + Next.js)

`/implement-api --java` renders `java_master_templates/` and `java_test_templates/`.
`/implement-api --python` renders `python_master_templates/` and `python_test_templates/`.

Both languages persist `artifacts/templates/<resource>-vars.yaml` and must PASS:

```bash
python3 tools/templates/render_check.py --lang java --vars artifacts/templates/<resource>-vars.yaml --check both
python3 tools/templates/render_check.py --lang python --vars artifacts/templates/<resource>-vars.yaml --check both
```

Stop on `# AMBIGUITY`. Cited domain logic stays inside `AGENT-OWNED DOMAIN` markers. Do not rewrite template-owned routes, annotations, or DTO fields.

## Spring Boot (`modules/api`, `--java`)

```
controller/ → REST endpoints, validation, ResponseEntity
service/ → business logic, transactions
repository/ → JPA repositories
dto/ → request/response DTOs
entity/ → JPA entities
db/migration/ → Flyway versioned SQL
```

- OpenAPI is source of truth for API shape (`contracts/openapi/`).
- DTO field names must match OpenAPI schemas.
- No secrets in code or logs.

## FastAPI (`modules/api`, `--python`)

```
router.py → APIRouter prefix /api/{version}/{resource}
service.py → cited domain logic inside AGENT-OWNED DOMAIN
schema.py → pydantic request/response models
repository.py → persistence method signatures
tests/ → pytest registry tests
```

- Typed public functions. Validate at the schema boundary.
- No secrets in source or tests.

## Next.js (`modules/ui`)

```
app/ → App Router pages
components/ → presentational + container components
lib/api/ → typed client from OpenAPI
```

- Wiring gate: every UI action traces to OpenAPI operation + story AC.
- Use typed fetch client; no invented API fields.

## Tests

- `--java`: JUnit 5 registry tests. Forbidden: `Thread.sleep()`, `new Random()`, `LocalDateTime.now()`, `UUID.randomUUID()`.
- `--python`: pytest registry tests. Forbidden: `time.sleep()`, `random.Random()`, `datetime.now()`, `uuid.uuid4()`.
- Cite `docs/test-cases.md` case IDs.
- Vitest for UI units; Playwright for E2E journeys.
- br-coverage-validator PASS before test scripts.

## Audit note

Record the selected `--lang`, render_check PASS path, layering, OpenAPI alignment, and cited case IDs in the implement audit.

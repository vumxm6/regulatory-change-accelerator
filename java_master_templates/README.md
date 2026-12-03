# Sample Java templates (starter kit)

Generic Spring Boot 3 slices for `/implement-api --java`. Structure is checked by `tools/templates/render_check.py --lang java`.

These are kit samples, not a product domain. Agents fill `artifacts/templates/<resource>-vars.yaml` from the approved story or OpenAPI. Stop on `# AMBIGUITY`.

- Templates own packages, annotations, CRUD signatures, and DTO fields taken from vars.
- Cited domain logic belongs inside the service `AGENT-OWNED DOMAIN` markers.
- Registry: `template-registry.v1.yaml` (`profile: kit-sample`).

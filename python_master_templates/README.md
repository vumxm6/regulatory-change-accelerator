# Sample Python templates (starter kit)

Generic FastAPI slices for `/implement-api --python`. Structure is checked by `tools/templates/render_check.py --lang python`.

These are kit samples, not a product domain. Agents fill `artifacts/templates/<resource>-vars.yaml` from the approved story or OpenAPI. Stop on `# AMBIGUITY`.

- Templates own the router prefix, pydantic models, and repository method signatures.
- Cited domain logic belongs inside the service `AGENT-OWNED DOMAIN` markers.
- Registry: `template-registry.v1.yaml` (`profile: kit-sample`).

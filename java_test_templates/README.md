# Sample Java test templates

Registry tests for `/implement-api --java`. `tools/templates/render_check.py --lang java --check test` fails on `Thread.sleep(`, `new Random(`, `LocalDateTime.now(`, or `UUID.randomUUID(`.

Variable contract: `test-variable-schema.yaml`. Required test key is `situations`, one item per cited situation. Each controller or service item becomes one test method. The assertion stays in `AGENT-OWNED TEST`.

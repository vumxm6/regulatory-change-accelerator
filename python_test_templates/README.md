# Sample Python test templates

Registry tests for `/implement-api --python`. `tools/templates/render_check.py --lang python --check test` fails on `time.sleep(`, `random.Random(`, `datetime.now(`, or `uuid.uuid4(`.

Variable contract: `test-variable-schema.yaml`. Required test key is `situations`, one item per cited situation. Each controller or service item becomes one test function. The assertion stays in `AGENT-OWNED TEST`.

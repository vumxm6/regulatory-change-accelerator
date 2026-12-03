#!/usr/bin/env python3
"""Read-only Jinja2 render + fail-if-drift for factory templates.

Product tool (not a catalog generator). Does not overwrite product sources.

  python tools/templates/render_check.py \\
    --lang java \\
    --vars artifacts/templates/<resource>-vars.yaml \\
    --check both

  python tools/templates/render_check.py --lang python --vars <yaml> --check both
  python tools/templates/render_check.py --self-test
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from collections.abc import Iterable
from datetime import date
from difflib import unified_diff
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

AGENT_OWNED_DOMAIN = re.compile(
    r"// === AGENT-OWNED DOMAIN \(cited only\) ===.*?// === END AGENT-OWNED DOMAIN ===",
    re.S,
)
AGENT_OWNED_TEST = re.compile(
    r"// === AGENT-OWNED TEST ===.*?// === END AGENT-OWNED TEST ===",
    re.S,
)
AGENT_OWNED_METHOD = re.compile(
    r"[ \t]*@[Aa]gentOwned\b[^\n]*\n(?:[ \t]*@[^\n]+\n)*[ \t][^\n]*\{(?:[^{}]|\{[^{}]*\})*\}",
    re.S,
)
AGENT_OWNED_DOMAIN_PY = re.compile(
    r"# === AGENT-OWNED DOMAIN \(cited only\) ===.*?# === END AGENT-OWNED DOMAIN ===",
    re.S,
)
AGENT_OWNED_TEST_PY = re.compile(
    r"# === AGENT-OWNED TEST ===.*?# === END AGENT-OWNED TEST ===",
    re.S,
)
AMBIGUITY = "# AMBIGUITY"
FORBIDDEN_TEST = (
    "Thread.sleep(",
    "new Random(",
    "LocalDateTime.now(",
    "UUID.randomUUID(",
)
PYTHON_FORBIDDEN = (
    "time.sleep(",
    "random.Random(",
    "datetime.now(",
    "uuid.uuid4(",
)


def _require_deps() -> tuple[object, object]:
    try:
        import yaml  # type: ignore
        from jinja2 import Environment, FileSystemLoader, StrictUndefined  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependency. Install with: pip install -r tools/templates/requirements.txt"
        ) from exc
    return yaml, (Environment, FileSystemLoader, StrictUndefined)


def walk_strings(value: object) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)


def load_yaml(path: Path) -> dict:
    yaml, _ = _require_deps()
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: expected a YAML mapping")
    return data


def reject_ambiguity(vars_data: dict, source: Path) -> None:
    for text in walk_strings(vars_data):
        if AMBIGUITY in text:
            raise SystemExit(f"{source}: contains {AMBIGUITY} — do not invent; register Open DQ")


FIELD_DEFAULTS = {
    "json": False,
    "not_blank": False,
    "not_null": False,
    "primary_key": False,
    "auto_increment": False,
    "patch_excluded": False,
    "lookup_by": False,
}


def prepare_vars(vars_data: dict) -> dict:
    ctx = dict(vars_data)
    package_base = ctx.get("package_base", "")
    if not ctx.get("package_path") and package_base:
        ctx["package_path"] = str(package_base).replace(".", "/")
    fields = ctx.get("fields")
    if isinstance(fields, list):
        normalized = []
        for field in fields:
            if isinstance(field, dict):
                row = dict(FIELD_DEFAULTS)
                row.update(field)
                normalized.append(row)
            else:
                normalized.append(field)
        ctx["fields"] = normalized
    if not ctx.get("ir_hash"):
        canonical = json.dumps(ctx, sort_keys=True, default=str)
        ctx["ir_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    ctx.setdefault("render_mapper_mode", "create")
    ctx["render_mapper_mode_create"] = ctx.get("render_mapper_mode") == "create"
    return ctx


def load_registry(path: Path) -> list[dict]:
    data = load_yaml(path)
    mappings = data.get("mappings")
    if not isinstance(mappings, list):
        raise SystemExit(f"{path}: missing mappings list")
    return mappings


def flag_enabled(ctx: dict, flag: str | None) -> bool:
    if not flag:
        return True
    value = ctx.get(flag)
    if isinstance(value, bool):
        return value
    return bool(value)


def jinja_env(template_dir: Path):
    _, (Environment, FileSystemLoader, StrictUndefined) = _require_deps()
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        trim_blocks=False,
        lstrip_blocks=False,
    )


def render_mapping(env, mapping: dict, ctx: dict) -> tuple[Path, str] | None:
    if not flag_enabled(ctx, mapping.get("requires_flag")):
        return None
    template = env.get_template(mapping["template"])
    rendered = template.render(**ctx)
    out_tpl = jinja_env(Path(".")).from_string(mapping["output"])
    rel = Path(out_tpl.render(**ctx))
    return rel, rendered


def strip_agent_owned(text: str) -> str:
    text = AGENT_OWNED_DOMAIN.sub(
        "// === AGENT-OWNED DOMAIN (cited only) ===\n// === END AGENT-OWNED DOMAIN ===",
        text,
    )
    text = AGENT_OWNED_TEST.sub(
        "// === AGENT-OWNED TEST ===\n// === END AGENT-OWNED TEST ===",
        text,
    )
    text = AGENT_OWNED_DOMAIN_PY.sub(
        "# === AGENT-OWNED DOMAIN (cited only) ===\n# === END AGENT-OWNED DOMAIN ===",
        text,
    )
    text = AGENT_OWNED_TEST_PY.sub(
        "# === AGENT-OWNED TEST ===\n# === END AGENT-OWNED TEST ===",
        text,
    )
    text = AGENT_OWNED_METHOD.sub("", text)
    return text


def normalize(text: str, compare: str) -> str:
    if compare == "strip_agent_owned":
        text = strip_agent_owned(text)
    elif compare == "full":
        text = strip_agent_owned(text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def forbidden_hits(text: str, tokens: tuple[str, ...] = FORBIDDEN_TEST) -> list[str]:
    return [token for token in tokens if token in text]


def template_pair(lang: str) -> tuple[Path, Path]:
    if lang == "java":
        master = ROOT / "java_master_templates"
        tests = ROOT / "java_test_templates"
    elif lang == "python":
        master = ROOT / "python_master_templates"
        tests = ROOT / "python_test_templates"
    else:
        raise SystemExit(f"unsupported --lang {lang}")
    if not (master / "template-registry.v1.yaml").is_file():
        raise SystemExit(f"missing template registry: {master / 'template-registry.v1.yaml'}")
    if not (tests / "template-registry.v1.yaml").is_file():
        raise SystemExit(f"missing template registry: {tests / 'template-registry.v1.yaml'}")
    return master, tests


def _master_profile() -> str:
    path = ROOT / "java_master_templates" / "template-registry.v1.yaml"
    if not path.is_file():
        return "factory"
    return str(load_yaml(path).get("profile", "factory"))


def check_layer(
    *,
    name: str,
    registry: list[dict],
    template_dir: Path,
    ctx: dict,
    module_root: Path,
    scan_forbidden: bool,
    forbidden_tokens: tuple[str, ...] = FORBIDDEN_TEST,
) -> list[str]:
    errors: list[str] = []
    env = jinja_env(template_dir)
    for mapping in registry:
        compare = mapping.get("compare", "full")
        if compare == "skip":
            continue
        rendered = render_mapping(env, mapping, ctx)
        if rendered is None:
            continue
        rel, expected = rendered
        # Registry output already includes implementation_module_root.
        on_disk = ROOT / rel if not rel.is_absolute() else rel
        if ctx.get("_fixture_root"):
            fixture_root = Path(ctx["_fixture_root"])
            impl = ctx.get("implementation_module_root", "")
            suffix = str(rel)
            if impl and suffix.startswith(f"{impl}/"):
                suffix = suffix[len(impl) + 1 :]
            on_disk = fixture_root / suffix
        elif module_root:
            impl = ctx.get("implementation_module_root", "")
            suffix = str(rel)
            if impl and (suffix.startswith(f"{impl}/") or suffix.startswith(f"{impl}\\")):
                suffix = suffix[len(impl) + 1 :]
            on_disk = module_root / suffix
        if not on_disk.is_file():
            errors.append(f"{name}/{mapping['layer']}: missing {on_disk}")
            continue
        actual = on_disk.read_text(encoding="utf-8")
        if scan_forbidden:
            hits = forbidden_hits(actual, forbidden_tokens)
            if hits:
                errors.append(f"{name}/{mapping['layer']}: forbidden {hits} in {on_disk}")
        left = normalize(expected, compare)
        right = normalize(actual, compare)
        if left != right:
            diff = "\n".join(
                unified_diff(
                    left.splitlines(),
                    right.splitlines(),
                    fromfile=f"rendered/{mapping['layer']}",
                    tofile=str(on_disk),
                    lineterm="",
                )
            )
            errors.append(f"{name}/{mapping['layer']}: template-owned drift\n{diff}")
    return errors


def write_report(path: Path, errors: list[str], vars_path: Path, check: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    status = "PASS" if not errors else "FAIL"
    lines = [
        f"# Template render check — {status}",
        "",
        f"- Date: {date.today().isoformat()}",
        f"- Vars: `{vars_path}`",
        f"- Check: {check}",
        "",
    ]
    if errors:
        lines.append("## Findings")
        for err in errors:
            lines.append(f"- {err}")
    else:
        lines.append("No template-owned drift. Agent-owned regions were stripped before compare.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_check(
    vars_path: Path,
    check: str,
    module_root: Path | None,
    report: Path | None,
    lang: str = "java",
) -> int:
    ctx = prepare_vars(load_yaml(vars_path))
    reject_ambiguity(ctx, vars_path)
    if module_root is None:
        impl = ctx.get("implementation_module_root")
        module_root = ROOT / impl if impl else ROOT
    master_dir, test_dir = template_pair(lang)
    tokens = PYTHON_FORBIDDEN if lang == "python" else FORBIDDEN_TEST
    errors: list[str] = []
    if check in {"master", "both"}:
        errors.extend(
            check_layer(
                name="master",
                registry=load_registry(master_dir / "template-registry.v1.yaml"),
                template_dir=master_dir,
                ctx=ctx,
                module_root=module_root,
                scan_forbidden=False,
                forbidden_tokens=tokens,
            )
        )
    if check in {"test", "both"}:
        errors.extend(
            check_layer(
                name="test",
                registry=load_registry(test_dir / "template-registry.v1.yaml"),
                template_dir=test_dir,
                ctx=ctx,
                module_root=module_root,
                scan_forbidden=True,
                forbidden_tokens=tokens,
            )
        )
    if report is None:
        report = ROOT / "artifacts" / "templates" / f"{date.today().isoformat()}-render-check.md"
    write_report(report, errors, vars_path, check)
    if errors:
        print(f"FAIL ({len(errors)}) — see {report}", file=sys.stderr)
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print(f"PASS — {report}")
    return 0


def _write_tree(root: Path, files: dict[Path, str]) -> None:
    for rel, text in files.items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")


def render_all(check: str, ctx: dict, lang: str = "java") -> dict[Path, str]:
    out: dict[Path, str] = {}
    master_dir, test_dir = template_pair(lang)
    specs = []
    if check in {"master", "both"}:
        specs.append((load_registry(master_dir / "template-registry.v1.yaml"), master_dir))
    if check in {"test", "both"}:
        specs.append((load_registry(test_dir / "template-registry.v1.yaml"), test_dir))
    impl = ctx.get("implementation_module_root", "")
    for registry, template_dir in specs:
        env = jinja_env(template_dir)
        for mapping in registry:
            rendered = render_mapping(env, mapping, ctx)
            if rendered is None:
                continue
            rel, text = rendered
            suffix = str(rel)
            if impl and suffix.startswith(f"{impl}/"):
                suffix = suffix[len(impl) + 1 :]
            out[Path(suffix)] = text
    return out


def _sample_self_test(lang: str) -> list[str]:
    fixture = Path(__file__).resolve().parent / "fixtures" / f"sample-{lang}-vars.yaml"
    if not fixture.is_file():
        return [f"{lang}: missing fixture {fixture}"]
    ctx = prepare_vars(load_yaml(fixture))
    reject_ambiguity(ctx, fixture)
    master_dir, test_dir = template_pair(lang)
    tokens = PYTHON_FORBIDDEN if lang == "python" else FORBIDDEN_TEST
    failures: list[str] = []

    def check_tree(files: dict[Path, str], expect_ok: bool, label: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_tree(root, files)
            ctx_local = dict(ctx)
            ctx_local["_fixture_root"] = str(root)
            errors: list[str] = []
            errors.extend(
                check_layer(
                    name="master",
                    registry=load_registry(master_dir / "template-registry.v1.yaml"),
                    template_dir=master_dir,
                    ctx=ctx_local,
                    module_root=root,
                    scan_forbidden=False,
                    forbidden_tokens=tokens,
                )
            )
            errors.extend(
                check_layer(
                    name="test",
                    registry=load_registry(test_dir / "template-registry.v1.yaml"),
                    template_dir=test_dir,
                    ctx=ctx_local,
                    module_root=root,
                    scan_forbidden=True,
                    forbidden_tokens=tokens,
                )
            )
            ok = not errors
            if ok != expect_ok:
                detail = "\n".join(errors) if errors else "unexpected PASS"
                failures.append(f"{label}: expected {'PASS' if expect_ok else 'FAIL'}\n{detail}")

    golden = render_all("both", ctx, lang)
    check_tree(golden, True, f"{lang} golden")

    drifted = dict(golden)
    if lang == "java":
        ctrl = next(p for p in drifted if str(p).endswith("Controller.java"))
        drifted[ctrl] = drifted[ctrl].replace(
            '@RequestMapping("/api/v1/widgets")',
            '@RequestMapping("/api/v2/widgets")',
        )
        service_suffix = "Service.java"
        end_marker = "// === END AGENT-OWNED DOMAIN ==="
        cited = "    // cited rule\n    // === END AGENT-OWNED DOMAIN ==="
        class_anchor = "public class WidgetController {"
        extra = "public class WidgetController {\n    public void freestyle() {}\n"
        test_suffix = "ControllerTest.java"
        sleepy_old = "@Test"
        sleepy_new = "@Test\n    void bad() { Thread.sleep(1); }\n    @Test"
    else:
        ctrl = next(p for p in drifted if str(p).endswith("router.py"))
        drifted[ctrl] = drifted[ctrl].replace(
            'prefix="/api/v1/widgets"',
            'prefix="/api/v2/widgets"',
        )
        service_suffix = "service.py"
        end_marker = "# === END AGENT-OWNED DOMAIN ==="
        cited = "    # cited rule\n    # === END AGENT-OWNED DOMAIN ==="
        class_anchor = 'router = APIRouter(prefix="/api/v1/widgets")'
        extra = class_anchor + "\n\ndef freestyle() -> None:\n    return None\n"
        test_suffix = "test_widgets_router.py"
        sleepy_old = "def test_list_widgets"
        sleepy_new = "def test_list_widgets():\n    time.sleep(1)\n\ndef test_list_widgets"
    check_tree(drifted, False, f"{lang} route rewrite")

    owned = dict(golden)
    svc = next(p for p in owned if str(p).endswith(service_suffix))
    owned[svc] = owned[svc].replace(end_marker, cited)
    check_tree(owned, True, f"{lang} cited service hook")

    extra_ctrl = dict(golden)
    extra_ctrl[ctrl] = extra_ctrl[ctrl].replace(class_anchor, extra)
    check_tree(extra_ctrl, False, f"{lang} extra surface")

    sleepy = dict(golden)
    testf = next(p for p in sleepy if str(p).endswith(test_suffix))
    sleepy[testf] = sleepy[testf].replace(sleepy_old, sleepy_new, 1)
    check_tree(sleepy, False, f"{lang} forbidden in registry test")
    return failures


def self_test(lang: str | None = None) -> int:
    if _master_profile() == "kit-sample":
        selected = [lang] if lang else ["java", "python"]
        failures: list[str] = []
        for item in selected:
            failures.extend(_sample_self_test(item))
        if failures:
            print("SELF-TEST FAIL", file=sys.stderr)
            for item in failures:
                print(item, file=sys.stderr)
            return 1
        print("SELF-TEST PASS")
        return 0
    if lang not in (None, "java"):
        print(
            "This factory root ships Java templates. Python samples live in the starter kits.",
            file=sys.stderr,
        )
        return 1
    vars_path = Path(__file__).resolve().parent / "fixtures" / "widget-vars.yaml"
    ctx = prepare_vars(load_yaml(vars_path))
    reject_ambiguity(ctx, vars_path)
    failures: list[str] = []

    def check_tree(files: dict[Path, str], expect_ok: bool, label: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_tree(root, files)
            ctx_local = dict(ctx)
            ctx_local["_fixture_root"] = str(root)
            errors: list[str] = []
            errors.extend(
                check_layer(
                    name="master",
                    registry=load_registry(ROOT / "java_master_templates" / "template-registry.v1.yaml"),
                    template_dir=ROOT / "java_master_templates",
                    ctx=ctx_local,
                    module_root=root,
                    scan_forbidden=False,
                )
            )
            errors.extend(
                check_layer(
                    name="test",
                    registry=load_registry(ROOT / "java_test_templates" / "template-registry.v1.yaml"),
                    template_dir=ROOT / "java_test_templates",
                    ctx=ctx_local,
                    module_root=root,
                    scan_forbidden=True,
                )
            )
            ok = not errors
            if ok != expect_ok:
                detail = "\n".join(errors) if errors else "unexpected PASS"
                failures.append(f"{label}: expected {'PASS' if expect_ok else 'FAIL'}\n{detail}")

    golden = render_all("both", ctx)
    check_tree(golden, True, "golden match")

    drifted = dict(golden)
    ctrl = next(p for p in drifted if str(p).endswith("WidgetController.java"))
    drifted[ctrl] = drifted[ctrl].replace(
        '@RequestMapping("/api/v1/widgets")',
        '@RequestMapping("/api/v2/widgets")',
    )
    check_tree(drifted, False, "controller rewrite")

    owned = dict(golden)
    svc = next(p for p in owned if str(p).endswith("WidgetService.java"))
    owned[svc] = owned[svc].replace(
        "// === END AGENT-OWNED DOMAIN ===",
        "    public void applyCitedRule() {}\n    // === END AGENT-OWNED DOMAIN ===",
    )
    check_tree(owned, True, "cited service hook")

    extra_ctrl = dict(golden)
    extra_ctrl[ctrl] = extra_ctrl[ctrl].replace(
        "public class WidgetController {",
        "public class WidgetController {\n    public void freestyle() {}\n",
    )
    check_tree(extra_ctrl, False, "controller extra method")

    sleepy = dict(golden)
    testf = next(p for p in sleepy if str(p).endswith("WidgetControllerTest.java"))
    sleepy[testf] = sleepy[testf].replace(
        "@Test",
        "@Test\n    void bad() { Thread.sleep(1); }\n    @Test",
        1,
    )
    check_tree(sleepy, False, "forbidden in registry test")

    if failures:
        print("SELF-TEST FAIL", file=sys.stderr)
        for item in failures:
            print(item, file=sys.stderr)
        return 1
    print("SELF-TEST PASS")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only Jinja2 render + fail-if-drift")
    parser.add_argument("--lang", choices=("java", "python"), default=None)
    parser.add_argument("--vars", type=Path, help="Extracted template vars YAML")
    parser.add_argument("--check", choices=("master", "test", "both"), default="both")
    parser.add_argument("--module-root", type=Path, help="Override implementation module root")
    parser.add_argument("--report", type=Path, help="Markdown report path")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test(args.lang)
    if args.vars is None:
        parser.error("--vars is required unless --self-test")
    return run_check(args.vars, args.check, args.module_root, args.report, args.lang or "java")


if __name__ == "__main__":
    raise SystemExit(main())

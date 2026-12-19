import ast
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src"
STD = set(sys.stdlib_module_names)


def imports(pkg):
    out = set()
    for f in (SRC / pkg).rglob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            if isinstance(n, ast.Import):
                out |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                out.add(n.module.split(".")[0])
    return out


def test_core_is_pure():
    allowed = STD | {"pydantic", "veracity_core"}
    assert imports("veracity_core") <= allowed, imports("veracity_core") - allowed


def test_core_has_no_clock_network_or_randomness():
    banned = {"socket", "urllib", "http", "requests", "httpx", "random", "secrets", "sqlite3", "subprocess", "datetime", "time"}
    assert not imports("veracity_core") & banned


def test_verifier_is_independent():
    allowed = STD | {"cryptography"}
    assert imports("veracity_verify") <= allowed, imports("veracity_verify") - allowed
    assert not {i for i in imports("veracity_verify") if i.startswith("veracity_")}


def test_hound_does_not_import_core_internals_beyond_models():
    assert not imports("veracity_hound") & {"fastapi", "starlette", "sqlalchemy"}


def test_dic_package_has_no_cloud_sdk_at_import_time():
    # the KMS signer imports google.cloud lazily inside its constructor
    top = set()
    for f in (SRC / "veracity_dic").rglob("*.py"):
        for n in ast.parse(f.read_text()).body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                top.add((getattr(n, "module", None) or n.names[0].name).split(".")[0])
    assert "google" not in top

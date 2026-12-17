from pathlib import Path

def test_app_file_exists():
    assert (Path(__file__).resolve().parents[1] / "app.py").exists()

def test_spec_loads():
    from src.spec import SPEC
    assert SPEC["title"]

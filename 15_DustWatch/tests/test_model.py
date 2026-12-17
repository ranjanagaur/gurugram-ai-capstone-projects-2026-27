import json
from pathlib import Path

def test_metrics_file_is_honest_json():
    path = Path(__file__).resolve().parents[1] / "models" / "metrics.json"
    if not path.exists():
        return
    metrics = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(metrics, dict)
    if "test_r2" in metrics:
        assert metrics["test_r2"] < 0.999
    if "precision_at_5_same_first_subject" in metrics and metrics["precision_at_5_same_first_subject"] is not None:
        assert 0 <= metrics["precision_at_5_same_first_subject"] <= 1

"""Keep the evaluator-facing Streamlit entry point syntactically valid in CI."""
import ast
from pathlib import Path


def test_public_dashboard_parses():
    source = Path(__file__).resolve().parents[1] / "public_dashboard.py"
    ast.parse(source.read_text(encoding="utf-8"), filename=str(source))

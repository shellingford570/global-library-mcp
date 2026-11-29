"""b12 Stage 2 tests (sections 15-17): real-model NLI backend.

These tests NEVER require the real model: the ONNX backend is
exercised with an injected fake session/tokenizer, manifest
verification with temporary directories, and the factory with the
env var unset.  Real-model evaluation lives in the local-only
script eval/b12_nli_eval.py (explicit SKIP when unconfigured).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from global_library_mcp import service as _LS  # noqa: F401,E402
import pytest  # noqa: E402

from global_library_mcp import nli_backend as nb  # noqa: E402
from global_library_mcp.nli_backend import (  # noqa: E402
    NLINotAvailable, OnnxNLIBackend, UnavailableNLIBackend,
    get_nli_backend, reset_nli_backend_cache, shadow_assess,
    verify_nli_model_dir)


class _Enc:
    ids = [1, 10, 2, 20, 2]
    attention_mask = [1, 1, 1, 1, 1]
    type_ids = [0, 0, 0, 1, 1]


class _FakeTokenizer:
    def encode(self, premise, hypothesis):
        return _Enc()


class _FakeSession:
    """Logits favour entailment (class 0)."""

    def get_inputs(self):
        return []

    def run(self, _outs, feeds):
        assert set(feeds) == {"input_ids", "attention_mask"}
        # Plain lists, not numpy: numpy is not a declared
        # dependency and must not be required by these
        # model-free unit tests (b12 Stage 6 CI finding).
        return [[[3.0, 0.0, -1.0]]]


def _backend(tmp_path):
    return OnnxNLIBackend(tmp_path, verify=False,
                          _session=_FakeSession(),
                          _tokenizer=_FakeTokenizer())


def test_onnx_backend_label_mapping_and_scores(tmp_path):
    out = _backend(tmp_path).predict("premise", "hypothesis")
    assert out["label"] == "entailment"  # id 0 = entailment
    assert out["backend_kind"] == "onnx_local"
    assert out["model_id"] == nb.NLI_MODEL_ID
    assert out["model_revision"] == nb.NLI_MODEL_REVISION
    assert abs(sum(out["scores"].values()) - 1.0) < 1e-5
    assert out["scores"]["entailment"] > out["scores"]["neutral"]


def test_onnx_backend_status_is_shadow(tmp_path):
    assert _backend(tmp_path).status() == "shadow_evaluated"


def test_onnx_backend_empty_input_is_insufficient_context(tmp_path):
    b = _backend(tmp_path)
    assert b.predict("", "h")["label"] == "insufficient_context"
    assert b.predict("p", "  ")["label"] == "insufficient_context"


def test_shadow_with_real_backend_never_promotes(tmp_path):
    b = _backend(tmp_path)
    for status in ("rejected", "insufficient_evidence"):
        rec = shadow_assess(rule_based_status=status, premise="p",
                            hypothesis="h", backend=b)
        assert rec["rule_based_status"] == status
        assert rec["nli_status"] == "shadow_evaluated"
        assert rec["nli_relation"] == "entailment"


def test_verify_missing_dir_raises(tmp_path):
    with pytest.raises(NLINotAvailable):
        verify_nli_model_dir(tmp_path / "nope")


def test_verify_tampered_file_raises(tmp_path):
    (tmp_path / "onnx").mkdir()
    for rel in nb.NLI_MODEL_MANIFEST["files"]:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"tampered")
    with pytest.raises(NLINotAvailable):
        verify_nli_model_dir(tmp_path)


def test_factory_defaults_to_unavailable(monkeypatch):
    monkeypatch.delenv(nb.NLI_ENV_VAR, raising=False)
    reset_nli_backend_cache()
    b = get_nli_backend()
    assert isinstance(b, UnavailableNLIBackend)
    assert b.status() == "unavailable"
    assert nb.nli_backend_unavailable_reason()


def test_factory_bad_dir_falls_back_to_unavailable(monkeypatch, tmp_path):
    monkeypatch.setenv(nb.NLI_ENV_VAR, str(tmp_path / "missing"))
    reset_nli_backend_cache()
    try:
        b = get_nli_backend()
        assert isinstance(b, UnavailableNLIBackend)
        with pytest.raises(NLINotAvailable):
            b.predict("p", "h")
    finally:
        reset_nli_backend_cache()


def test_manifest_totals_within_acquisition_cap():
    total = sum(s["bytes"] for s in nb.NLI_MODEL_MANIFEST["files"].values())
    extra = 23 + 286 + 1256  # added_tokens/special_tokens/tokenizer_config
    assert total + extra == nb.NLI_MODEL_MANIFEST["total_bytes"] == 359_318_185
    assert nb.NLI_MODEL_MANIFEST["total_bytes"] <= 400 * 1024 * 1024


def test_eval_script_skips_explicitly_without_model(monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))
    monkeypatch.delenv(nb.NLI_ENV_VAR, raising=False)
    import b12_nli_eval as ev
    assert ev.main.__module__ == "b12_nli_eval"
    import io, contextlib
    buf = io.StringIO()
    argv = sys.argv
    sys.argv = ["b12_nli_eval.py"]
    try:
        with contextlib.redirect_stdout(buf):
            rc = ev.main()
    finally:
        sys.argv = argv
    assert rc == 0
    assert "SKIP" in buf.getvalue()

"""Local NLI backend interface for b11 (sections 23-30).

b11 does NOT download any NLI model.  This module defines the
backend interface, an unavailable backend (the production
default) and a deterministic SYNTHETIC backend used only for
tests and proxy evaluation.  Every result carries ``nli_status``:

- ``unavailable``      - no real model configured/approved;
- ``synthetic_test``   - produced by SyntheticNLIBackend;
- ``shadow_evaluated`` - produced by a real local model running
  in shadow mode (b12 Stage 2: OnnxNLIBackend, acquired under the
  conditions in docs/b12-stage2-nli.md; only active when
  GLM_NLI_MODEL_DIR is explicitly set).

Shadow contract (section 27): NLI output is recorded ALONGSIDE
the rule-based status, never instead of it.  ``shadow_assess``
returns the rule-based status unchanged in every code path: NLI
cannot promote a gate-rejected candidate, cannot confirm a
contradiction, and cannot turn insufficient evidence into
support.  Model scores are signals, not probabilities of truth.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

NLI_STATUSES = ("unavailable", "synthetic_test", "shadow_evaluated")
NLI_LABELS = ("entailment", "contradiction", "neutral", "not_checked")


class LocalNLIBackend(ABC):
    """Interface a future approved local NLI model must satisfy."""

    backend_kind: str = "abstract"
    model_id: str | None = None
    model_revision: str | None = None

    @abstractmethod
    def status(self) -> str:
        """One of NLI_STATUSES."""

    @abstractmethod
    def predict(self, premise: str, hypothesis: str) -> dict[str, Any]:
        """Return {label, scores{entailment, contradiction, neutral},
        model_id, model_revision, backend_kind}.  Implementations
        must be local-only, bounded (premise/hypothesis truncated
        by the caller contract) and deterministic about failure:
        raise NLINotAvailable rather than guessing."""


class NLINotAvailable(RuntimeError):
    pass


class UnavailableNLIBackend(LocalNLIBackend):
    backend_kind = "unavailable"

    def status(self) -> str:
        return "unavailable"

    def predict(self, premise: str, hypothesis: str) -> dict[str, Any]:
        raise NLINotAvailable(
            "no NLI model configured for this backend; the real "
            "model runs only via OnnxNLIBackend with "
            "GLM_NLI_MODEL_DIR set (see docs/b12-stage2-nli.md)")


_TOKEN_RE = re.compile(r"[0-9]+(?:\.[0-9]+)?|[a-zA-Z]+|[\u3040-\u30ff\u4e00-\u9fff]+")
_NEGATIONS = ("not", "no", "never", "ない", "なかった", "ず", "nicht",
              "kein", "keine", "pas", "ne", "ei")


def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall((text or "").lower())


class SyntheticNLIBackend(LocalNLIBackend):
    """Deterministic lexical-overlap stand-in for tests/proxy eval.

    This is NOT a model: it scores shared content tokens, shared
    numbers and negation asymmetry.  Its outputs exist so the
    shadow plumbing, status separation and evaluation harness can
    be verified before any real model is approved.  Results must
    never be presented as model quality.
    """

    backend_kind = "synthetic"
    model_id = "synthetic-lexical-overlap-v1"
    model_revision = "b11"

    def status(self) -> str:
        return "synthetic_test"

    def predict(self, premise: str, hypothesis: str) -> dict[str, Any]:
        p, h = _tokens(premise), _tokens(hypothesis)
        if not p or not h:
            return {"label": "not_checked",
                    "scores": {"entailment": 0.0, "contradiction": 0.0,
                               "neutral": 1.0},
                    "model_id": self.model_id,
                    "model_revision": self.model_revision,
                    "backend_kind": self.backend_kind}
        pset, hset = set(p), set(h)
        overlap = len(pset & hset) / max(1, len(hset))
        pnums = {t for t in pset if t[0].isdigit()}
        hnums = {t for t in hset if t[0].isdigit()}
        num_conflict = bool(hnums) and hnums != (pnums & hnums) and \
            bool(pnums) and not hnums <= pnums
        pneg = any(t in _NEGATIONS for t in pset)
        hneg = any(t in _NEGATIONS for t in hset)
        if num_conflict or (pneg != hneg and overlap > 0.5):
            label = "contradiction"
            scores = {"entailment": 0.05, "contradiction": 0.9,
                      "neutral": 0.05}
        elif overlap >= 0.6:
            label = "entailment"
            scores = {"entailment": round(overlap, 3),
                      "contradiction": 0.05,
                      "neutral": round(1 - overlap - 0.05, 3)}
        else:
            label = "neutral"
            scores = {"entailment": round(overlap / 2, 3),
                      "contradiction": 0.05,
                      "neutral": round(1 - overlap / 2 - 0.05, 3)}
        return {"label": label, "scores": scores,
                "model_id": self.model_id,
                "model_revision": self.model_revision,
                "backend_kind": self.backend_kind}


# ---------------------------------------------------------------------------
# b12 Stage 2 (sections 15-17): real local model backend.
#
# Acquisition (2026-11-29): ONLY the files in NLI_MODEL_MANIFEST
# were fetched individually from the official Hugging Face repo at
# the pinned revision; every file's byte count and SHA-256 (LFS
# files) / git blob id (small files) were verified against the HF
# API metadata recorded in docs/b11-nli-model-selection.md.  The
# full repo (~2.59 GB) was NOT downloaded.  Total: 359,318,185
# bytes (<= 400 MiB).  The model lives OUTSIDE the repo (default
# ~/workspace/glm-models/nli-mdeberta, selected explicitly via
# GLM_NLI_MODEL_DIR) and is never committed.
#
# KNOWN LIMITATION (stated here and in docs/b12-stage2-nli.md):
# the NLI fine-tuning data (MultiNLI + XNLI) does NOT include
# Japanese or Finnish teacher signal - XNLI covers 15 languages,
# ja/fi are not among them.  The base encoder is multilingual, but
# ja/fi shadow quality must not be assumed; NLI stays a shadow /
# reference signal only and the production default remains the
# unavailable backend unless GLM_NLI_MODEL_DIR is set.
NLI_MODEL_ID = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
NLI_MODEL_REVISION = "8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c"
NLI_ENV_VAR = "GLM_NLI_MODEL_DIR"
NLI_MAX_TOKENS = 512
# config.json id2label at the pinned revision.
NLI_ID2LABEL = {0: "entailment", 1: "neutral", 2: "contradiction"}
NLI_MODEL_MANIFEST: dict[str, Any] = {
    "model_id": NLI_MODEL_ID,
    "revision": NLI_MODEL_REVISION,
    "license": "MIT",
    "files": {
        "onnx/model_quantized.onnx": {
            "bytes": 338_679_133,
            "sha256": "27c39e884c14b03cf46cfc5485971b6db70ff330"
                      "220d93dfe729c63fde43af0e"},
        "tokenizer.json": {
            "bytes": 16_331_396,
            "sha256": "3aca3ce69a0a35aeb144a52c4f1d41c4246b8785"
                      "f8f398315cc8fb6b24057810"},
        "spm.model": {
            "bytes": 4_305_025,
            "sha256": "13c8d666d62a7bc4ac8f040aab68e942c861f933"
                      "03156cc28f5c7e885d86d6e3"},
        "config.json": {
            "bytes": 1_066,
            "sha256": "4e4430c95100d613df80fa01276f231931e1b53"
                      "5557cf62fbb3cc50323e50cca"},
    },
    "total_bytes": 359_318_185,
    "providers": ["CPUExecutionProvider"],
}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_nli_model_dir(model_dir: str | Path) -> dict[str, Any]:
    """Verify an NLI model directory against the fixed manifest.

    Byte counts and SHA-256 are checked BEFORE any session is
    constructed; symlinks are refused.  No network access."""
    root = Path(model_dir)
    if not root.is_dir():
        raise NLINotAvailable(f"nli model dir missing: {root}")
    report: dict[str, Any] = {"model_id": NLI_MODEL_ID,
                              "revision": NLI_MODEL_REVISION,
                              "files": {}}
    for rel, spec in NLI_MODEL_MANIFEST["files"].items():
        path = root / rel
        if not path.exists():
            raise NLINotAvailable(f"nli model file missing: {rel}")
        if path.is_symlink():
            raise NLINotAvailable(f"nli model file is a symlink: {rel}")
        size = path.stat().st_size
        if size != spec["bytes"]:
            raise NLINotAvailable(
                f"nli model file size mismatch: {rel} "
                f"({size} != {spec['bytes']})")
        digest = _sha256_file(path)
        if digest != spec["sha256"]:
            raise NLINotAvailable(f"nli model file hash mismatch: {rel}")
        report["files"][rel] = {"sha256": digest, "bytes": size}
    cfg = json.loads((root / "config.json").read_text())
    id2label = {int(k): v for k, v in (cfg.get("id2label") or {}).items()}
    if id2label != NLI_ID2LABEL:
        raise NLINotAvailable(
            f"nli label mapping mismatch: {id2label} != {NLI_ID2LABEL}")
    report["id2label"] = id2label
    return report


def _softmax(logits: list[float]) -> list[float]:
    if not logits or not all(math.isfinite(v) for v in logits):
        raise NLINotAvailable("nli model output contains NaN or Infinity")
    peak = max(logits)
    exps = [math.exp(v - peak) for v in logits]
    total = sum(exps)
    return [v / total for v in exps]


class OnnxNLIBackend(LocalNLIBackend):
    """Real local NLI model: quantized ONNX + fast tokenizer.

    CPU-only ONNX Runtime, no remote code (standard
    DeBERTa-v2 ONNX graph + tokenizers library only).  Inference
    goes through the SAME process-wide gate as the MiniLM
    semantic backend (cap 2 concurrent / queue 8 / 5 s acquire),
    so Web + MCP + semantic + NLI combined cannot exceed it.
    ``predict`` is synchronous; a caller that runs it in an
    executor keeps the gate reservation until the thread actually
    finishes, exactly like the semantic backend.

    Verdicts: entailment / neutral / contradiction from the
    argmax class (scores always included); empty input yields
    ``insufficient_context``; any load/inference failure raises
    NLINotAvailable (surfaced as ``unavailable`` upstream) rather
    than guessing.
    """

    backend_kind = "onnx_local"
    model_id = NLI_MODEL_ID
    model_revision = NLI_MODEL_REVISION

    def __init__(self, model_dir: str | Path, *, verify: bool = True,
                 _session: Any = None, _tokenizer: Any = None):
        self.model_dir = Path(model_dir)
        self.manifest_report = (verify_nli_model_dir(self.model_dir)
                                if verify else None)
        if _session is not None and _tokenizer is not None:
            self._session, self._tokenizer = _session, _tokenizer
            return
        try:
            import onnxruntime as ort
            from tokenizers import Tokenizer
        except Exception as exc:
            raise NLINotAvailable(
                f"onnx runtime unavailable: {exc}") from exc
        self._tokenizer = Tokenizer.from_file(
            str(self.model_dir / "tokenizer.json"))
        self._tokenizer.enable_truncation(max_length=NLI_MAX_TOKENS)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        try:
            self._session = ort.InferenceSession(
                str(self.model_dir / "onnx" / "model_quantized.onnx"),
                sess_options=options,
                providers=["CPUExecutionProvider"])
        except Exception as exc:
            raise NLINotAvailable(
                f"invalid ONNX model: {type(exc).__name__}") from exc
        self._input_names = {i.name for i in self._session.get_inputs()}

    def status(self) -> str:
        return "shadow_evaluated"

    def predict(self, premise: str, hypothesis: str) -> dict[str, Any]:
        if not (premise or "").strip() or not (hypothesis or "").strip():
            return {"label": "insufficient_context",
                    "scores": {"entailment": 0.0, "contradiction": 0.0,
                               "neutral": 0.0},
                    "model_id": self.model_id,
                    "model_revision": self.model_revision,
                    "backend_kind": self.backend_kind}
        from .semantic_local import _process_gate

        gate = _process_gate()
        if not gate.begin_wait():
            raise NLINotAvailable("nli inference queue full")
        try:
            got = gate.sem.acquire(timeout=5.0)
            if not got:
                raise NLINotAvailable("nli inference queue deadline exceeded")
            try:
                scores = self._infer(premise, hypothesis)
            finally:
                gate.sem.release()
        finally:
            gate.end_wait()
        label = max(scores, key=lambda k: scores[k])
        return {"label": label, "scores": scores,
                "model_id": self.model_id,
                "model_revision": self.model_revision,
                "backend_kind": self.backend_kind}

    def _infer(self, premise: str, hypothesis: str) -> dict[str, float]:
        # numpy arrives with onnxruntime in a real deployment,
        # but it is NOT a declared dependency of this package:
        # the backend must not hard-fail at import time in a
        # clean install (b12 Stage 6 CI finding). With numpy
        # present the feeds are int64 arrays as ORT expects;
        # without it, plain lists are used (only reachable with
        # injected/fake sessions - a real ORT session cannot
        # exist without numpy installed alongside it).
        try:
            import numpy as np
        except ImportError:
            np = None  # type: ignore[assignment]

        enc = self._tokenizer.encode(premise, hypothesis)
        if np is not None:
            feeds: dict[str, Any] = {
                "input_ids": np.array([enc.ids], dtype=np.int64),
                "attention_mask": np.array([enc.attention_mask],
                                           dtype=np.int64)}
            if "token_type_ids" in getattr(self, "_input_names", set()):
                feeds["token_type_ids"] = np.array([enc.type_ids],
                                                   dtype=np.int64)
        else:
            feeds = {"input_ids": [list(enc.ids)],
                     "attention_mask": [list(enc.attention_mask)]}
            if "token_type_ids" in getattr(self, "_input_names", set()):
                feeds["token_type_ids"] = [list(enc.type_ids)]
        try:
            outputs = self._session.run(None, feeds)
        except Exception as exc:
            raise NLINotAvailable(
                f"nli inference failed: {type(exc).__name__}") from exc
        logits = [float(v) for v in outputs[0][0]]
        if len(logits) != 3:
            raise NLINotAvailable(
                "unexpected nli output shape "
                f"{getattr(outputs[0], 'shape', (1, len(logits)))}")
        probs = _softmax(logits)
        return {NLI_ID2LABEL[i]: round(probs[i], 6) for i in range(3)}


_nli_singleton: OnnxNLIBackend | None = None
_nli_singleton_dir: str | None = None
_nli_last_error: str | None = None


def get_nli_backend() -> LocalNLIBackend:
    """The configured NLI backend (process-wide singleton).

    Returns OnnxNLIBackend when GLM_NLI_MODEL_DIR points at a
    verified model directory; otherwise UnavailableNLIBackend
    (the production default).  Never raises."""
    global _nli_singleton, _nli_singleton_dir, _nli_last_error
    model_dir = os.getenv(NLI_ENV_VAR)
    if not model_dir:
        _nli_last_error = ("nli model not configured "
                           f"({NLI_ENV_VAR} unset); default is shadow-off")
        return UnavailableNLIBackend()
    if _nli_singleton is not None and _nli_singleton_dir == model_dir:
        return _nli_singleton
    try:
        _nli_singleton = OnnxNLIBackend(model_dir)
        _nli_singleton_dir = model_dir
        _nli_last_error = None
        return _nli_singleton
    except NLINotAvailable as exc:
        _nli_last_error = str(exc)
        _nli_singleton = None
        _nli_singleton_dir = None
        return UnavailableNLIBackend()


def nli_backend_unavailable_reason() -> str | None:
    if _nli_singleton is not None:
        return None
    return _nli_last_error or "nli model not configured"


def reset_nli_backend_cache() -> None:
    """Test hook: drop the singleton."""
    global _nli_singleton, _nli_singleton_dir, _nli_last_error
    _nli_singleton = None
    _nli_singleton_dir = None
    _nli_last_error = None


def shadow_assess(*, rule_based_status: str, premise: str,
                  hypothesis: str,
                  backend: LocalNLIBackend) -> dict[str, Any]:
    """Record an NLI shadow verdict next to the rule-based status.

    The returned ``rule_based_status`` is ALWAYS the input value;
    there is no code path here that promotes, demotes or confirms
    anything.  ``nli_relation`` uses ``candidate`` wording for
    contradiction so a shadow signal is never displayed as a
    confirmed contradiction.
    """
    record: dict[str, Any] = {
        "rule_based_status": rule_based_status,
        "nli_status": backend.status(),
        "nli_relation": "not_checked",
        "nli_scores": None,
        "nli_model_id": backend.model_id,
        "nli_model_revision": backend.model_revision,
        "nli_backend_kind": backend.backend_kind,
        "note": "shadow only: NLI never changes the governing status",
    }
    try:
        out = backend.predict(premise, hypothesis)
    except NLINotAvailable as exc:
        record["nli_reason"] = str(exc)[:200]
        return record
    label = out.get("label")
    if label == "contradiction":
        record["nli_relation"] = "contradiction_candidate"
    elif label in ("entailment", "neutral", "insufficient_context"):
        record["nli_relation"] = label
    record["nli_scores"] = out.get("scores")
    return record

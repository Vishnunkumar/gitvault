"""
CLIP ONNX Engine
Exports openai/clip-vit-base-patch32 to ONNX once, then runs inference
with onnxruntime only (no torch at runtime).
"""
import io
import logging
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image
from transformers import CLIPImageProcessor, CLIPTokenizerFast

log = logging.getLogger(__name__)

MODEL_ID  = "openai/clip-vit-base-patch32"
MODEL_DIR = Path("/app/models/onnx")


def _export():
    """One-time export of CLIP → ONNX. Skipped if files already exist."""
    if (MODEL_DIR / "text.onnx").exists() and (MODEL_DIR / "vision.onnx").exists():
        log.info("ONNX models already exist, skipping export.")
        return

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    log.info("Exporting CLIP to ONNX (one-time, ~1 min)…")

    import torch
    from transformers import CLIPModel

    m = CLIPModel.from_pretrained(MODEL_ID).eval()

    # Text encoder
    torch.onnx.export(
        m.text_model,
        (torch.zeros(1, 77, dtype=torch.long), torch.ones(1, 77, dtype=torch.long)),
        str(MODEL_DIR / "text.onnx"),
        input_names=["input_ids", "attention_mask"],
        output_names=["last_hidden_state", "pooler_output"],
        dynamic_axes={"input_ids": {0: "batch"}, "attention_mask": {0: "batch"}},
        opset_version=14,
    )

    # Vision encoder
    torch.onnx.export(
        m.vision_model,
        (torch.zeros(1, 3, 224, 224),),
        str(MODEL_DIR / "vision.onnx"),
        input_names=["pixel_values"],
        output_names=["last_hidden_state", "pooler_output"],
        dynamic_axes={"pixel_values": {0: "batch"}},
        opset_version=14,
    )

    # Projection weights (needed to map to shared 512-dim space)
    np.save(str(MODEL_DIR / "text_proj.npy"),   m.text_projection.weight.detach().numpy())
    np.save(str(MODEL_DIR / "vision_proj.npy"), m.visual_projection.weight.detach().numpy())
    log.info("CLIP ONNX export done.")


class CLIPEngine:
    def __init__(self):
        _export()
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        self._text   = ort.InferenceSession(str(MODEL_DIR / "text.onnx"),   sess_options=opts)
        self._vision = ort.InferenceSession(str(MODEL_DIR / "vision.onnx"), sess_options=opts)
        self._tp     = np.load(str(MODEL_DIR / "text_proj.npy"))    # (512, 512)
        self._vp     = np.load(str(MODEL_DIR / "vision_proj.npy"))  # (512, 768)

        self.tokenizer = CLIPTokenizerFast.from_pretrained(MODEL_ID)
        self.processor = CLIPImageProcessor.from_pretrained(MODEL_ID)
        log.info("CLIPEngine ready.")

    def encode_text(self, text: str) -> np.ndarray:
        tok = self.tokenizer(text, return_tensors="np",
                             padding="max_length", max_length=77, truncation=True)
        ids  = tok["input_ids"].astype(np.int64)
        mask = tok["attention_mask"].astype(np.int64)
        out  = self._text.run(None, {"input_ids": ids, "attention_mask": mask})
        eos  = int(mask.sum(-1)[0]) - 1
        emb  = out[0][0, eos, :] @ self._tp.T
        return self._norm(emb)

    def encode_image(self, image_bytes: bytes) -> np.ndarray:
        img    = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        pixels = self.processor(images=img, return_tensors="np")["pixel_values"].astype(np.float32)
        out    = self._vision.run(None, {"pixel_values": pixels})
        emb    = out[0][0, 0, :] @ self._vp.T   # CLS token → projected
        return self._norm(emb)

    @staticmethod
    def _norm(v: np.ndarray) -> np.ndarray:
        return v / (np.linalg.norm(v) + 1e-8)

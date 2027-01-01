import json
import logging
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from app.core.config import Settings
from app.ml.preprocessing import preprocess

logger = logging.getLogger(__name__)


def load_classes(path: str) -> list[dict]:
    classes = json.loads(Path(path).read_text(encoding="utf-8-sig"))["classes"]
    classes = sorted(classes, key=lambda c: c["class_index"])
    if [c["class_index"] for c in classes] != list(range(len(classes))):
        raise ValueError("class_index ต้องเรียงจาก 0 โดยไม่ขาดหรือซ้ำ")
    if len({c["food_id"] for c in classes}) != len(classes):
        raise ValueError("food_id ซ้ำ")
    return classes


class Classifier:
    def __init__(self, model_path: str, classes_path: str, config_path: str):
        self.classes = load_classes(classes_path)
        self.config = json.loads(Path(config_path).read_text(encoding="utf-8-sig"))
        if self.config["output_type"] not in ("logits", "probabilities"):
            raise ValueError("output_type ต้องเป็น logits หรือ probabilities")
        self.session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        # ทดลองรันหนึ่งครั้งเพื่อตรวจว่า shape และจำนวนคลาสตรงกัน
        self.predict(Image.new("RGB", (self.config["crop_size"],) * 2))

    def predict(self, image: Image.Image) -> list[tuple[int, float]]:
        """คืน (food_id, confidence) จำนวน 3 อันดับ"""
        tensor = preprocess(image, self.config)
        output = self.session.run(None, {self.input_name: tensor})[0][0]
        if len(output) != len(self.classes):
            raise ValueError("จำนวน output ของโมเดลไม่ตรงกับ food_classes.json")
        if self.config["output_type"] == "logits":
            exp = np.exp(output - output.max())
            output = exp / exp.sum()
        top = np.argsort(output)[::-1][:3]
        return [(self.classes[i]["food_id"], float(np.clip(output[i], 0, 1))) for i in top]


def load_classifier(settings: Settings) -> Classifier | None:
    paths = (settings.model_path, settings.food_classes_path, settings.preprocessing_config_path)
    missing = [p for p in paths if not Path(p).is_file()]
    if missing:
        logger.warning("Model not loaded, missing files: %s", ", ".join(missing))
        return None
    try:
        return Classifier(*paths)
    except Exception:
        logger.exception("Model loading failed")
        return None

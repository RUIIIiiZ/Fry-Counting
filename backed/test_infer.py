import numpy as np
import cv2
from app import model

def test_model_loaded():
    assert model is not None

def test_infer_output_format(tmp_path):
    img = np.zeros((320, 320, 3), dtype=np.uint8)
    p = tmp_path / "blank.jpg"
    cv2.imwrite(str(p), img)

    results = model(str(p))
    det = results.xyxy[0].cpu().numpy()

    assert det.ndim == 2
    assert det.shape[1] == 6  # x1 y1 x2 y2 conf cls

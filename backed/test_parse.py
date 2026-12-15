import numpy as np

def parse_detections(detections):
    fry_count = 0
    boxes = []
    for x1, y1, x2, y2, conf, cls in detections:
        if int(cls) == 0:
            fry_count += 1
            boxes.append({
                "x1": int(x1), "y1": int(y1),
                "x2": int(x2), "y2": int(y2),
                "confidence": round(float(conf), 3)
            })
    return fry_count, boxes

def test_parse_detections():
    det = np.array([
        [10.2, 20.7, 50.9, 60.1, 0.87654, 0],  # fry
        [15,   25,   55,   65,   0.12345, 1],  # other
        [100,  120,  140,  160,  0.99991, 0],  # fry
    ], dtype=float)

    fry_count, boxes = parse_detections(det)

    assert fry_count == 2
    assert len(boxes) == 2
    assert boxes[0]["confidence"] == 0.877
    assert isinstance(boxes[0]["x1"], int)
    assert boxes[0]["x2"] > boxes[0]["x1"]

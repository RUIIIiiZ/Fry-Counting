import numpy as np
import cv2

def draw_boxes(img, boxes):
    out = img.copy()
    for b in boxes:
        x1,y1,x2,y2 = b["x1"], b["y1"], b["x2"], b["y2"]
        conf = b["confidence"]
        cv2.rectangle(out, (x1,y1), (x2,y2), (0,255,0), 2)
        cv2.putText(out, f"fry {conf}", (x1, max(0,y1-6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
    return out

def test_draw_changes_pixels():
    img = np.zeros((200, 200, 3), dtype=np.uint8)
    boxes = [{"x1":10,"y1":10,"x2":60,"y2":60,"confidence":0.9}]
    out = draw_boxes(img, boxes)

    assert out.shape == img.shape
    assert np.any(out != img)  # 画完框必然有像素变化

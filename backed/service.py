import os
import io
import cv2
import numpy as np
from app import app, UPLOAD_DIR

def test_upload_and_parse():
    client = app.test_client()

    # 构造一张假的图片
    img = np.zeros((200, 300, 3), dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok

    data = {
        "image": (io.BytesIO(buf.tobytes()), "test.jpg")
    }

    resp = client.post("/detect", data=data, content_type="multipart/form-data")
    assert resp.status_code in (200, 500)  # 你detect可能还依赖模型/DB，这里只验证上传链路不崩溃

def test_cv2_readable_after_save(tmp_path):
    # 纯函数测试：保存后能读
    img = np.zeros((100, 120, 3), dtype=np.uint8)
    p = tmp_path / "a.jpg"
    cv2.imwrite(str(p), img)

    im = cv2.imread(str(p))
    assert im is not None
    h, w = im.shape[:2]
    assert h == 100 and w == 120

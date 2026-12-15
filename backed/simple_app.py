from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import uuid

# ================= Flask =================
app = Flask(__name__)
CORS(app)

UPLOAD_DIR = "uploads"
RESULT_DIR = "static"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# 简单的检测接口，返回固定结果
@app.route("/detect", methods=["POST"])
def detect():
    if "image" not in request.files:
        return jsonify({"code": 1, "msg": "no image"}), 400

    # 保存原图
    file = request.files["image"]
    filename = f"{uuid.uuid4().hex}.jpg"
    img_path = os.path.join(UPLOAD_DIR, filename)
    file.save(img_path)

    # 模拟检测结果（实际应用中应该替换为真实的模型推理）
    fry_count = 5  # 模拟检测到5条鱼苗
    boxes = [
        {"x1": 100, "y1": 100, "x2": 200, "y2": 200, "confidence": 0.95},
        {"x1": 300, "y1": 150, "x2": 400, "y2": 250, "confidence": 0.92},
        {"x1": 50, "y1": 300, "x2": 150, "y2": 400, "confidence": 0.88},
        {"x1": 250, "y1": 350, "x2": 350, "y2": 450, "confidence": 0.85},
        {"x1": 400, "y1": 250, "x2": 500, "y2": 350, "confidence": 0.80}
    ]

    # 返回结果
    return jsonify({
        "code": 0,
        "msg": "success",
        "data": {
            "image_id": 1,
            "fry_count": fry_count,
            "result_image": f"/static/{filename}",
            "boxes": boxes
        }
    })

# 静态文件路由
@app.route("/uploads/<filename>")
def get_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)

@app.route("/static/<filename>")
def get_result(filename):
    return send_from_directory(RESULT_DIR, filename)

# ================= 启动 =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
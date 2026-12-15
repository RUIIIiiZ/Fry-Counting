from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, uuid, torch, pymysql, cv2
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
CORS(app)

UPLOAD_DIR = str(BASE_DIR / "uploads")
RESULT_DIR = str(BASE_DIR / "static")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# ================= MySQL =================
DB_ENABLED = os.getenv("FRY_DB_ENABLED", "0") == "1"
DB_CONFIG = {
    "host": os.getenv("FRY_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("FRY_DB_PORT", "3306")),
    "user": os.getenv("FRY_DB_USER", "fry_app"),
    "password": os.getenv("FRY_DB_PASSWORD", ""),
    "database": os.getenv("FRY_DB_NAME", "yolov5_detect"),
    "charset": "utf8mb4"
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

# ================= YOLOv5 =================
MODEL_PATH = os.getenv("FRY_MODEL_PATH", str(BASE_DIR / "weights" / "best.pt"))
model = torch.hub.load(str(BASE_DIR / "yolov5"), "custom", path=MODEL_PATH, source="local")
model.conf = 0.25
model.iou = 0.45

# ================= 接口 =================
@app.route("/detect", methods=["POST"])
def detect():
    if "image" not in request.files:
        return jsonify({"code": 1, "msg": "no image"}), 400

    file = request.files["image"]
    filename = f"{uuid.uuid4().hex}.jpg"
    img_path = os.path.join(UPLOAD_DIR, filename)
    file.save(img_path)

    img = cv2.imread(img_path)
    if img is None:
        os.remove(img_path)
        return jsonify({"code": 1, "msg": "invalid image"}), 400
    h, w = img.shape[:2]

    results = model(img_path)
    detections = results.xyxy[0].cpu().numpy()

    fry_count = 0
    boxes = []
    image_id = None  # 默认不开数据库时就是 None

    for x1, y1, x2, y2, conf, cls in detections:
        if int(cls) == 0:  # fry
            fry_count += 1
            x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
            conf = round(float(conf), 3)
            boxes.append({
                "x1": x1, "y1": y1,
                "x2": x2, "y2": y2,
                "confidence": conf
            })
            cv2.rectangle(img, (x1, y1), (x2, y2), (0,255,0), 2)
            cv2.putText(img, f"fry {conf}", (x1, y1-6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

    result_name = "result_" + filename
    result_path = os.path.join(RESULT_DIR, result_name)
    cv2.imwrite(result_path, img)

    # ============ 写数据库 ============
    if DB_ENABLED:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO image (filename, width, height, model_name, fry_count, origin_path, result_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (filename, w, h, "my_fry_model", fry_count,
              f"/uploads/{filename}", f"/static/{result_name}"))

        image_id = cursor.lastrowid

        for box in boxes:
            cursor.execute("""
                INSERT INTO detection (image_id, label, confidence, x1, y1, x2, y2)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (image_id, "fry", box["confidence"],
                  box["x1"], box["y1"], box["x2"], box["y2"]))

        conn.commit()
        cursor.close()
        conn.close()
    # ==============================

    return jsonify({
        "code": 0,
        "msg": "success",
        "data": {
            "image_id": image_id,
            "fry_count": fry_count,
            "result_image": f"/static/{result_name}",
            "boxes": boxes
        }
    })

# ================= 静态文件 =================
@app.route("/uploads/<filename>")
def get_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)

@app.route("/static/<filename>")
def get_result(filename):
    return send_from_directory(RESULT_DIR, filename)

# ================= 启动 =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

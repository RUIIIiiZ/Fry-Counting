# 基于 YOLOv5 的鱼苗自动识别与计数系统

**YOLOv5-Based Fish Fry Detection and Counting System**

![Python](https://img.shields.io/badge/Python-3.10-blue) ![YOLOv5](https://img.shields.io/badge/Model-YOLOv5-orange) ![Flask](https://img.shields.io/badge/Backend-Flask-green) ![WeChat](https://img.shields.io/badge/Frontend-WeChat%20Mini%20Program-07C160)

面向水产养殖场景的鱼苗图像检测与计数原型。用户通过微信小程序拍照或选择图片，Flask 后端调用训练好的 YOLOv5 模型识别鱼苗，返回预测数量、检测框和置信度，并生成可视化结果。支持本地历史记录、统计分析及可选的 MySQL 数据持久化。

## 检测效果 / Detection Examples

以下图片来自原项目保存的历史检测记录，左侧为输入图像，右侧为实际保存的检测结果（绿色边界框及置信度）。并非重新推理得到的结果，也不代表独立测试集上的精度评估。

| 场景 | 输入图像 | 检测结果 |
| :--- | :---: | :---: |
| 01 · 多目标鱼苗 | <img src="docs/examples/sample-01-input.jpg" width="300" alt="Sample 01 input"> | <img src="docs/examples/sample-01-result.jpg" width="300" alt="Sample 01 detection"> |
| 02 · 蓝色背景 | <img src="docs/examples/sample-02-input.jpg" width="300" alt="Sample 02 input"> | <img src="docs/examples/sample-02-result.jpg" width="300" alt="Sample 02 detection"> |
| 03 · 浅色容器 | <img src="docs/examples/sample-03-input.jpg" width="300" alt="Sample 03 input"> | <img src="docs/examples/sample-03-result.jpg" width="300" alt="Sample 03 detection"> |
| 04 · 彩色鱼苗 | <img src="docs/examples/sample-04-input.jpg" width="300" alt="Sample 04 input"> | <img src="docs/examples/sample-04-result.jpg" width="300" alt="Sample 04 detection"> |

## 系统功能

- **自动识别与计数**：YOLOv5 单类别 `fry` 检测，统计预测框数量。
- **结果可视化**：OpenCV 绘制边界框和预测置信度。
- **微信小程序**：图片选择与上传、检测结果详情、历史记录、按日统计。
- **数据存储**：支持 MySQL 保存图像元数据、检测数量和检测框；默认无需数据库即可推理。

## 系统架构

```mermaid
flowchart LR
    A[微信小程序] -->|POST /detect| B[Flask API]
    B --> C[YOLOv5 模型推理]
    C --> D[检测框与鱼苗计数]
    D --> E[OpenCV 结果图像]
    D -. 可选 .-> F[(MySQL)]
    E --> B
    B -->|JSON 与结果图像路径| A
    A --> G[本地历史与统计]
```

## 模型训练

原始训练记录使用 YOLOv5s 预训练权重，单类别 `fry`，输入分辨率 640，训练 100 个 epoch，batch size 8，优化器 SGD。下表是 `my_fry_model` 训练日志最后一个 epoch（索引 99）的验证指标，不是独立测试集结果，也不等同于计数准确率或当前 `best.pt` 的重新验证结果。

| Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
| :---: | :---: | :---: | :---: |
| 0.78627 | 0.70136 | 0.74697 | 0.27172 |

![原始训练曲线](docs/training/results.png)

完整历史记录见 [results.csv](docs/training/results.csv)、[训练参数](docs/training/opt.yaml) 和 [PR 曲线](docs/training/PR_curve.png)。

## 项目结构

```text
Fry-Counting/
├── backed/                 # Flask 后端（沿用原目录名）
│   ├── app.py              # 实际检测 API
│   ├── simple_app.py       # 固定结果的早期模拟接口，不用于实际检测
│   ├── weights/best.pt     # 鱼苗检测训练权重
│   ├── yolov5/             # 原项目使用的 YOLOv5 源码快照
│   └── test_*.py           # 原项目测试
├── miniprogram/            # 微信小程序
├── docs/
│   ├── examples/           # 原图与历史结果图
│   └── training/           # 历史训练记录
├── yolov5_detect.sql        # 可选数据库初始化脚本
├── requirements.txt
├── environment.yml
└── README.md
```

## 快速开始

### 1. 创建 Python 环境

推荐 Python 3.10；以下命令为 CPU 安装方案，在项目根目录运行。原项目的 Windows 专属环境导出和本机文件路径已清理。

```bash
conda create -n yolo python=3.10 -y
conda activate yolo
python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

也可尝试 `conda env create -f environment.yml`。GPU 环境请根据设备选择对应 PyTorch 构建。

### 2. 启动后端

```bash
cd backed
python app.py
```

默认服务地址：`http://127.0.0.1:5000`。模型使用 `backed/weights/best.pt`，上传目录与结果目录自动创建。默认关闭数据库写入。

在另一终端从项目根目录请求检测接口（Windows PowerShell 可使用 `curl.exe`）：

```bash
curl -X POST -F "image=@docs/examples/sample-03-input.jpg" http://127.0.0.1:5000/detect
```

### 3. 运行微信小程序

打开微信开发者工具，导入 `miniprogram/`，使用测试号或自己的 AppID，检查 `miniprogram/app.js` 中的 `backendUrl`。模拟器本地调试可使用 `http://127.0.0.1:5000`；真机不能用该地址访问电脑上的后端，需要配置可访问的服务地址并满足小程序网络域名规则。仅本地开发调试时按需关闭合法域名校验。

### 4. 可选 MySQL 数据库

在 MySQL 客户端执行 `yolov5_detect.sql`，创建数据库及 `image`、`detection` 表。为应用创建专用账户并授予所需读写权限，不建议使用 root。通过环境变量配置，密码只保存在本机，不提交到仓库。

| 环境变量 | 默认值 |
| --- | --- |
| `FRY_DB_ENABLED` | `0`（设为 `1` 启用） |
| `FRY_DB_HOST` | `127.0.0.1` |
| `FRY_DB_PORT` | `3306` |
| `FRY_DB_USER` | `fry_app` |
| `FRY_DB_PASSWORD` | 空（启用数据库时自行设置） |
| `FRY_DB_NAME` | `yolov5_detect` |

## API

`POST /detect`，请求类型 `multipart/form-data`，文件字段 `image`。

示例响应结构（数值仅用于说明接口格式）：

```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "image_id": null,
    "fry_count": 1,
    "result_image": "/static/result_example.jpg",
    "boxes": [
      {"x1": 120, "y1": 80, "x2": 200, "y2": 150, "confidence": 0.86}
    ]
  }
}
```

`GET /static/<filename>` 获取结果图，`GET /uploads/<filename>` 获取原图。此系统为本地演示原型，尚无生产环境所需的鉴权及文件访问控制，不应直接暴露在公网。

## 训练数据与限制

完整训练数据未随发布包分发，训练配置 `backed/yolov5/mydata.yaml` 已保留。若拥有合法的数据及标注，可按 `mydata/images/{train,val}` 和 `mydata/labels/{train,val}` 目录组织数据，再在 `backed/yolov5/` 下使用 `train.py` 训练。原始图片授权及独立测试集尚未核实；高密度遮挡、小目标、复杂背景下可能漏检或重复检测，预测数量不能直接视为真实数量。

## 第三方代码与发布说明

本项目使用 [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5)，保留其 [AGPL-3.0 许可证](backed/yolov5/LICENSE) 和源文件声明，详见 [THIRD_PARTY.md](THIRD_PARTY.md)。公开发布前需确认项目成员授权、数据和权重的再分发权限，以及整体项目的许可证合规性。

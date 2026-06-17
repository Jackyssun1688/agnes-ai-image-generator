"""
Agnes AI Image Generator — Flask 后端
从 .env 读取配置，代理图像生成 API 调用
"""

import os
import base64
import logging
from io import BytesIO
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, send_file

# ── 日志 ────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# ── 加载 .env ──────────────────────────────────────
dotenv_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path)

BASE_URL = os.getenv("BASE_URL", "https://apihub.agnes-ai.com/v1").rstrip("/")
MODEL = os.getenv("MODEL", "agnes-image-2.0-flash")
API_KEY = os.getenv("API_KEY", "")

log.info("BASE_URL = %s", BASE_URL)
log.info("MODEL    = %s", MODEL)
log.info("API_KEY  = %s", API_KEY[:8] + "…" if API_KEY else "(empty)")

# ── Flask app ───────────────────────────────────────
app = Flask(__name__)

# 生成历史记录（内存，会话级）
history: list[dict] = []


# ── 首页 ────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html", model=MODEL)


# ── 配置 API（提供当前配置给前端）──────────────────
@app.route("/api/config")
def get_config():
    return jsonify({
        "base_url": BASE_URL,
        "model": MODEL,
        "has_api_key": bool(API_KEY),
    })


# ── 图像生成 API ────────────────────────────────────
@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(force=True)
    prompt = (data.get("prompt") or "").strip()
    n = data.get("n", 1)
    size = data.get("size", "1024x1024")

    if not prompt:
        return jsonify({"error": "请输入提示词"}), 400

    if not API_KEY:
        return jsonify({"error": "API_KEY 未配置，请在 .env 中填写"}), 400

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "n": min(int(n), 4),       # 最多 4 张
        "size": size,
    }

    log.info("Generating: prompt=%s n=%s size=%s", prompt[:60], n, size)
    log.debug("Payload: %s", payload)

    try:
        resp = requests.post(
            f"{BASE_URL}/images/generations",
            json=payload,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            timeout=120,
        )
        resp.raise_for_status()
        result = resp.json()
    except requests.exceptions.Timeout:
        return jsonify({"error": "请求超时，请稍后重试"}), 504
    except requests.exceptions.HTTPError as e:
        detail = ""
        try:
            detail = e.response.json().get("error", {}).get("message", str(e))
        except Exception:
            detail = str(e)
        return jsonify({"error": f"API 错误: {detail}"}), e.response.status_code
    except Exception as e:
        log.exception("Unexpected error")
        return jsonify({"error": f"请求失败: {str(e)}"}), 500

    images = []
    for item in result.get("data", []):
        # 优先 URL，否则解码 base64
        url = item.get("url")
        b64 = item.get("b64_json")
        if url:
            images.append({"type": "url", "data": url})
        elif b64:
            images.append({"type": "b64", "data": b64})
        else:
            continue

    # 存入历史
    entry = {
        "prompt": prompt,
        "images": images,
    }
    history.append(entry)
    # 最多保留 20 组
    if len(history) > 20:
        history.pop(0)

    return jsonify({
        "images": images,
        "created": result.get("created"),
    })


# ── 代理下载（从 base64 或 URL 提供图片）───────────
@app.route("/api/image/<int:idx>")
def serve_image(idx):
    total = sum(len(e["images"]) for e in history)
    if idx < 0 or idx >= total:
        return jsonify({"error": "index out of range"}), 404

    # 扁平化查找
    flat = []
    for e in history:
        flat.extend(e["images"])
    img = flat[idx]

    try:
        if img["type"] == "url":
            r = requests.get(img["data"], timeout=30)
            r.raise_for_status()
            data = BytesIO(r.content)
        else:
            raw = base64.b64decode(img["data"])
            data = BytesIO(raw)

        return send_file(
            data,
            mimetype="image/png",
            as_attachment=True,
            download_name=f"agnes_{idx}.png",
        )
    except Exception as e:
        return jsonify({"error": f"下载失败: {str(e)}"}), 500


# ── 历史记录 ────────────────────────────────────────
@app.route("/api/history")
def get_history():
    return jsonify(history)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"\n  🎨 Agnes AI 图像生成器已启动")
    print(f"  🌐 打开浏览器访问: http://127.0.0.1:{port}")
    print(f"  📝 模型: {MODEL}")
    print(f"  🔑 API 密钥: {'已配置 ✓' if API_KEY else '未配置 ✗'}")
    print()
    app.run(host="127.0.0.1", port=port, debug=True)

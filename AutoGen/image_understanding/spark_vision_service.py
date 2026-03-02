from flask import Flask, request, jsonify
import websocket
import base64
import hashlib
import hmac
import json
from urllib.parse import urlparse, urlencode
import ssl
from datetime import datetime
from time import mktime
from wsgiref.handlers import format_date_time
import threading

# --- 讯飞API配置 ---
# 强烈建议通过环境变量设置，这里为了演示方便直接写入

APPID = "81f41c1f"    #填写控制台中获取的 APPID 信息
API_SECRET = "ZjM5YzAxYmVlYmI5YjNjZjE0NmJlN2Fl"   #填写控制台中获取的 APISecret 信息
API_KEY = "14cdfdd0b7ce12df254a4b7af427ca8a"    #填写控制台中获取的 APIKey 信息
IMAGE_UNDERSTANDING_URL = "wss://spark-api.cn-huabei-1.xf-yun.com/v2.1/image"

# --- 全局变量用于在WebSocket线程间传递结果 ---
ws_response = ""
ws_error = ""
ws_finished = threading.Event()

# --- 将您提供的WebSocket客户端代码封装成类和函数 ---

class SparkWsParam:
    def __init__(self, appid, apikey, apisecret, ws_url):
        self.APPID = appid
        self.APIKey = apikey
        self.APISecret = apisecret
        self.host = urlparse(ws_url).netloc
        self.path = urlparse(ws_url).path
        self.ImageUnderstanding_url = ws_url

    def create_url(self):
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))
        signature_origin = f"host: {self.host}\n"
        signature_origin += f"date: {date}\n"
        signature_origin += f"GET {self.path} HTTP/1.1"
        signature_sha = hmac.new(self.APISecret.encode('utf-8'), signature_origin.encode('utf-8'), digestmod=hashlib.sha256).digest()
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        authorization_origin = f'api_key="{self.APIKey}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        v = {"authorization": authorization, "date": date, "host": self.host}
        return self.ImageUnderstanding_url + '?' + urlencode(v)

def on_message(ws, message):
    global ws_response
    data = json.loads(message)
    code = data['header']['code']
    if code != 0:
        global ws_error
        ws_error = f"请求错误: code={code}, message={data['header']['message']}"
        ws.close()
    else:
        choices = data["payload"]["choices"]
        status = choices["status"]
        content = choices["text"][0]["content"]
        ws_response += content
        if status == 2:
            ws.close()

def on_error(ws, error):
    global ws_error
    ws_error = str(error)

def on_close(ws, close_status_code, close_msg):
    ws_finished.set()

def on_open(ws):
    def run(*args):
        data = json.dumps(gen_params(appid=ws.appid, question=ws.question))
        ws.send(data)
    threading.Thread(target=run).start()

def gen_params(appid, question):
    return {
        "header": {"app_id": appid},
        "parameter": {"chat": {"domain": "imagev3", "temperature": 0.5, "max_tokens": 2048}},
        "payload": {"message": {"text": question}}
    }

# --- Flask App ---
app = Flask(__name__)

@app.route('/analyze_image', methods=['POST'])
def analyze_image():
    global ws_response, ws_error, ws_finished
    
    # 获取POST请求中的图片base64和文本
    data = request.json
    base64_image = data.get('base64_image')
    text_prompt = data.get('prompt', "请详细、客观地描述这张图片的内容。")

    if not base64_image:
        return jsonify({"error": "缺少 'base64_image' 字段"}), 400

    # 重置全局状态
    ws_response = ""
    ws_error = ""
    ws_finished.clear()
    
    # 构建讯飞需要的输入格式
    question = [
        {"role": "user", "content": base64_image, "content_type": "image"},
        {"role": "user", "content": text_prompt, "content_type": "text"}
    ]

    # 启动WebSocket客户端
    wsParam = SparkWsParam(APPID, API_KEY, API_SECRET, IMAGE_UNDERSTANDING_URL)
    wsUrl = wsParam.create_url()
    ws = websocket.WebSocketApp(wsUrl, on_message=on_message, on_error=on_error, on_close=on_close, on_open=on_open)
    ws.appid = APPID
    ws.question = question
    
    # 在后台线程中运行WebSocket客户端
    wst = threading.Thread(target=ws.run_forever, kwargs={"sslopt": {"cert_reqs": ssl.CERT_NONE}})
    wst.daemon = True
    wst.start()
    
    # 等待WebSocket处理完成（设置超时）
    finished = ws_finished.wait(timeout=60)

    if not finished:
        ws.close()
        return jsonify({"error": "讯飞API处理超时"}), 504
    
    if ws_error:
        return jsonify({"error": f"讯飞API错误: {ws_error}"}), 500

    return jsonify({"description": ws_response})

if __name__ == '__main__':
    # 默认运行在 5001 端口，避免与您的DKG服务冲突
    app.run(host='0.0.0.0', port=5001)
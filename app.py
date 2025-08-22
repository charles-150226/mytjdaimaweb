
import http.server
import socketserver
import sqlite3
import datetime
import os
import hashlib
import json
import urllib.parse
from http import HTTPStatus

# 配置
DATABASE = 'code_submissions.db'
ADMIN_PASSWORD_HASH = hashlib.sha256('code2023'.encode()).hexdigest()  # 默认密码: code2023
PORT = 8000

# 确保数据库文件存在
def init_db():
    if not os.path.exists(DATABASE):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                content TEXT NOT NULL,
                language TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

# 初始化数据库
init_db()

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

class CodeSubmissionHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-type', 'text/html')
            self.end_headers()

            # 读取并返回index.html内容
            try:
                with open('index.html', 'r', encoding='utf-8') as f:
                    self.wfile.write(f.read().encode('utf-8'))
            except FileNotFoundError:
                self.send_error(HTTPStatus.NOT_FOUND, "File not found")
        elif self.path == '/api/submissions':
            self.handle_get_submissions()
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/submit':
            self.handle_submit_code()
        elif self.path == '/api/login':
            self.handle_admin_login()
        else:
            self.send_error(HTTPStatus.NOT_FOUND, "API endpoint not found")

    def handle_submit_code(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)

        try:
            data = json.loads(post_data.decode('utf-8'))

            # 验证必填字段
            if not data.get('author') or not data.get('title') or not data.get('content'):
                response = {"success": False, "message": "缺少必填字段"}
                self.send_json_response(response, HTTPStatus.BAD_REQUEST)
                return

            # 连接数据库并插入数据
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO submissions (author, title, description, content, language, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data.get('author'),
                data.get('title'),
                data.get('description', ''),
                data.get('content'),
                data.get('language', 'other'),
                data.get('timestamp', datetime.datetime.now().isoformat())
            ))
            conn.commit()
            conn.close()

            response = {"success": True, "message": "代码提交成功"}
            self.send_json_response(response, HTTPStatus.OK)
        except Exception as e:
            response = {"success": False, "message": str(e)}
            self.send_json_response(response, HTTPStatus.INTERNAL_SERVER_ERROR)

    def handle_admin_login(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)

        try:
            data = json.loads(post_data.decode('utf-8'))
            password = data.get('password', '')
            password_hash = hashlib.sha256(password.encode()).hexdigest()

            if password_hash == ADMIN_PASSWORD_HASH:
                response = {"success": True}
                self.send_json_response(response, HTTPStatus.OK)
            else:
                response = {"success": False, "message": "密码错误"}
                self.send_json_response(response, HTTPStatus.UNAUTHORIZED)
        except Exception as e:
            response = {"success": False, "message": str(e)}
            self.send_json_response(response, HTTPStatus.INTERNAL_SERVER_ERROR)

    def handle_get_submissions(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM submissions ORDER BY timestamp DESC")
            submissions = cursor.fetchall()
            conn.close()

            # 将查询结果转换为字典列表
            submissions_list = []
            for submission in submissions:
                submissions_list.append({
                    "id": submission['id'],
                    "author": submission['author'],
                    "title": submission['title'],
                    "description": submission['description'],
                    "content": submission['content'],
                    "language": submission['language'],
                    "timestamp": submission['timestamp']
                })

            response = {"submissions": submissions_list}
            self.send_json_response(response, HTTPStatus.OK)
        except Exception as e:
            response = {"success": False, "message": str(e)}
            self.send_json_response(response, HTTPStatus.INTERNAL_SERVER_ERROR)

    def send_json_response(self, data, status_code):
        response = json.dumps(data)
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response.encode('utf-8'))

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), CodeSubmissionHandler) as httpd:
        print(f"服务器运行在端口 {PORT}")
        httpd.serve_forever()

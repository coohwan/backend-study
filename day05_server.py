# 5일차 6번: 파이썬 기본 모듈(http.server)로 만든 아주 작은 서버
# 실행: 터미널에서  python day05_server.py   (끄기: Ctrl + C)
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

posts = [{"id": 1, "title": "첫 글", "views": 0}]   # 아직 DB가 없으니 메모리에 저장


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)                                  # 상태 줄
        self.send_header("Content-Type", "application/json; charset=utf-8")  # 헤더
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()                                          # 빈 줄
        self.wfile.write(body)                                      # 바디

    def do_GET(self):   # GET 요청이 오면 실행
        if self.path == "/hello":
            self.send_json(200, {"message": "안녕하세요"})
        elif self.path == "/posts":
            self.send_json(200, posts)
        else:
            self.send_json(404, {"error": "없는 경로입니다"})

    def do_POST(self):  # POST 요청이 오면 실행
        if self.path == "/posts":
            length = int(self.headers["Content-Length"])   # 바디가 몇 바이트인지
            data = json.loads(self.rfile.read(length))     # 바디 읽기 → 딕셔너리
            post = {"id": len(posts) + 1, "title": data["title"], "views": 0}
            posts.append(post)
            self.send_json(201, post)                      # 201 Created
        else:
            self.send_json(404, {"error": "없는 경로입니다"})


print("서버 시작: http://localhost:8000")
# ThreadingHTTPServer: 요청마다 스레드를 따로 써서, 한 연결이 붙잡고 있어도 다른 요청을 처리한다
# (그냥 HTTPServer는 한 번에 하나만 처리해서, 브라우저가 연결을 열어두면 다른 요청이 멈춘다)
ThreadingHTTPServer(("localhost", 8000), Handler).serve_forever()

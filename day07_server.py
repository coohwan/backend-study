# 7일차: 6일차 서버(SQLite)를 FastAPI로 바꾼 것
# 실행: VS Code ▶ 버튼  또는  터미널에서  fastapi dev day07_server.py   (끄기: Ctrl + C)
# 문서: http://localhost:8000/docs
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_PATH = Path(__file__).parent / "posts.db"   # 6일차와 같은 DB 파일 → 6일차 글이 그대로 보인다

conn = sqlite3.connect(DB_PATH)
conn.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id    INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        views INTEGER DEFAULT 0
    )
""")
conn.close()

app = FastAPI()


class PostCreate(BaseModel):    # POST 바디 모양: {"title": "..."}
    title: str


@app.get("/hello")
def hello():
    return {"message": "안녕하세요"}


@app.get("/posts")
def list_posts():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM posts").fetchall()
    conn.close()
    return [dict(r) for r in rows]          # 리스트를 return하면 JSON 배열로 응답


@app.get("/posts/{post_id}")
def get_post(post_id: int):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="없는 글입니다")
    return dict(row)


@app.post("/posts", status_code=201)
def create_post(post: PostCreate):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("INSERT INTO posts (title) VALUES (?)", (post.title,))
    conn.commit()
    conn.close()
    return {"id": cur.lastrowid, "title": post.title, "views": 0}


# 직접 해보기: DELETE /posts/{post_id}, PUT /posts/{post_id} 를 여기에 추가
@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        raise HTTPException(404, detail="없는  id 입니다.")
    return {"deleted": post_id}


@app.put("/posts/{post_id}")
def update(post: PostCreate, post_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("UPDATE posts SET title=? WHERE id = ?", (post.title, post_id))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        raise HTTPException(404, detail="없는  id 입니다.")
    return {"id": post_id, "title": post.title}


if __name__ == "__main__":      # ▶ 버튼(python day07_server.py)으로 실행할 때만
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)

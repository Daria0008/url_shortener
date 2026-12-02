import os
import sqlite3
import string, random
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel


app = FastAPI(title="My URL shortener with Sqlite3")


class URLItem(BaseModel):
    url: str


class URLShort(BaseModel):
    url: str
    short_url: str
    clicks: int


conn = sqlite3.connect(
    '/data/urls.db',
    check_same_thread=False,
)

cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS urls (
    short_url TEXT PRIMARY KEY,
    full_url TEXT NOT NULL,
    clicks INTEGER DEFAULT 0
)
"""
)

conn.commit()


def generate_short_url(length=6):

    chars = string.ascii_letters + string.digits

    while True:
        short_id = ''.join(random.choice(chars) for _ in range(length))
        cur.execute("SELECT 1 FROM urls WHERE short_url = ?", (short_id,))
        if cur.fetchone() is None:
            return short_id


@app.post("/shorten")
def return_short_url(item: URLItem):

    short_url = generate_short_url()

    cur.execute(
        "INSERT INTO urls (short_url, full_url, clicks) VALUES (?, ?, ?)",
        (short_url, item.url, 0)
    )
    conn.commit()

    return {"short_url": f"http://127.0.0.1:8000/{short_url}"}


@app.get("/stats/short_url")
def return_full_url():
    pass


@app.get("/{short_url}")
def redirect_to_full_url(short_url: str):
    cur.execute(
        ""
    )

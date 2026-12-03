import sqlite3
import string, random
from fastapi import FastAPI, HTTPException, Request, status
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
    "urls.db",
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


@app.post(
    "/shorten",
    status_code=status.HTTP_201_CREATED,
)
def return_short_url(
    item: URLItem,
    request: Request,
    ):
    short_url = generate_short_url()
    cur.execute(
        "INSERT INTO urls (short_url, full_url, clicks) VALUES (?, ?, ?)",
        (short_url, item.url, 0)
    )
    conn.commit()

    return {"short_url": f"{request.base_url}{short_url}"}


@app.get(
    "/stats/{short_url}",
    status_code=status.HTTP_200_OK,
    response_model=URLShort,
)
def return_full_url(short_url: str):
    cur.execute(
        "SELECT full_url, short_url, clicks FROM urls WHERE short_url = ?",
        (short_url,)
    )
    row = cur.fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Такой ссылки нет",
        )

    return URLShort(url=row[0], short_url=row[1], clicks=row[2])


@app.get(        
    "/{short_url}",
    status_code=status.HTTP_302_FOUND,
)
def redirect_to_full_url(short_url: str):
    cur.execute(
        "SELECT full_url FROM urls WHERE short_url = ?",
        (short_url,)
    )
    row = cur.fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Такой ссылки нет",
        )
    cur.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_url = ?",
        (short_url,)
    )
    conn.commit()

    return RedirectResponse(url=row[0])

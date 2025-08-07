import aiosqlite
import asyncio as aio
import contextlib
import json
import pickle as pkl
import secrets
from typing import Any, AsyncGenerator, Literal
from fastapi import FastAPI, File, Form, Query, UploadFile

from backend import *
from backend.engines import *

__all__: list[str] = []


@contextlib.asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncGenerator[None, None]:
    async with aiosqlite.connect(DB, autocommit=True) as db:
        # sql = "DROP TABLE IF EXISTS ocr_task"
        # await db.execute(sql)
        sql = """
            CREATE TABLE IF NOT EXISTS ocr_task (
                ocr_id     TEXT PRIMARY KEY,
                ocr_engine TEXT NOT NULL,
                file       BLOB NOT NULL,
                file_name  TEXT NOT NULL,
                file_type  TEXT NOT NULL,
                t0         REAL,
                t1         REAL,
                score      REAL,
                texts      TEXT,
                exception  BLOB
            )
        """
        await db.execute(sql)
    yield
    await que.join()


app: FastAPI = FastAPI(lifespan=lifespan)

session_state: dict[str, Any] = {}
session_state["que"] = que = aio.Queue()
session_state["que_set"] = que_set = set()
session_state["engines"] = engines = {}


async def consumer() -> None:
    while True:
        ocr_id = await que.get()
        que_set.remove(ocr_id)
        async with aiosqlite.connect(DB, autocommit=True) as db:
            async with db.execute(
                "SELECT ocr_engine, file, file_name, file_type"
                " FROM ocr_task"
                " WHERE ocr_id = ?",
                parameters=(ocr_id,),
            ) as cursor:
                async for row in cursor:
                    ocr_engine, file, file_name, file_type = row
        engines[ocr_id] = eval(ocr_engine)(ocr_id, file, file_name, file_type)
        await engines[ocr_id].ocr()
        engine = engines.pop(ocr_id)
        async with aiosqlite.connect(DB, autocommit=True) as db:
            await db.execute(
                "UPDATE ocr_task"
                " SET t0 = ?, t1 = ?, score = ?, texts = ?, exception = ?"
                " WHERE ocr_id = ?",
                parameters=(
                    engine.t0,
                    engine.t1,
                    engine.score,
                    json.dumps(engine.texts),
                    pkl.dumps(engine.exception),
                    ocr_id,
                ),
            )
        que.task_done()


consumers = [aio.create_task(consumer()) for _ in range(NUM_CONSUMERS)]


@app.post("/ocr")
async def ocr(
    file: UploadFile = File(),
    file_name: str = Form(),
    file_type: Literal["png", "jpg", "jpeg", "pdf"] = Form(),
    ocr_engine: Literal["PaddleocrEngine", "EasyocrEngine"] = Form(),
):
    file = await file.read()
    ocr_id = secrets.token_urlsafe(32)
    async with aiosqlite.connect(DB, autocommit=True) as db:
        await db.execute(
            "INSERT INTO ocr_task (ocr_id, ocr_engine, file, file_name, file_type)"
            " VALUES (?, ?, ?, ?, ?)",
            parameters=(ocr_id, ocr_engine, file, file_name, file_type),
        )
    await que.put(ocr_id)
    que_set.add(ocr_id)
    return {"ocr_id": ocr_id}


@app.get("/check/{ocr_id}")
async def check(
    ocr_id: str,
):
    async with aiosqlite.connect(DB, autocommit=True) as db:
        async with db.execute(
            "SELECT ocr_id, ocr_engine, file, file_name, file_type, t0, t1, score, texts, exception"
            " FROM ocr_task"
            " WHERE ocr_id = ?",
            parameters=(ocr_id,),
        ) as cursor:
            async for row in cursor:
                (
                    ocr_id,
                    ocr_engine,
                    file,
                    file_name,
                    file_type,
                    t0,
                    t1,
                    score,
                    texts,
                    exception,
                ) = row
    file_size = len(file)
    texts = None if texts is None else json.loads(texts)
    exception = None if exception is None else repr(pkl.loads(exception))
    return {
        "ocr_id": ocr_id,
        "ocr_engine": ocr_engine,
        "file_size": file_size,
        "file_name": file_name,
        "file_type": file_type,
        "t0": t0,
        "t1": t1,
        "score": score,
        "texts": texts,
        "exception": exception,
    }


@app.get("/search")
async def search(
    s: str | None = Query(default=None),
):
    results = []
    async with aiosqlite.connect(DB, autocommit=True) as db:
        if s is None:
            cursor = db.execute(
                "SELECT ocr_id, ocr_engine, file, file_name, file_type, t0, t1, score, texts, exception"
                " FROM ocr_task"
            )
        else:
            cursor = db.execute(
                "SELECT ocr_id, ocr_engine, file, file_name, file_type, t0, t1, score, texts, exception"
                " FROM ocr_task"
                " WHERE texts LIKE ?",
                parameters=(f"%{s}%",),
            )
        async with cursor as cursor:
            async for row in cursor:
                (
                    ocr_id,
                    ocr_engine,
                    file,
                    file_name,
                    file_type,
                    t0,
                    t1,
                    score,
                    texts,
                    exception,
                ) = row
                file_size = len(file)
                texts = None if texts is None else json.loads(texts)
                exception = None if exception is None else repr(pkl.loads(exception))
                results.append(
                    {
                        "ocr_id": ocr_id,
                        "ocr_engine": ocr_engine,
                        "file_size": file_size,
                        "file_name": file_name,
                        "file_type": file_type,
                        "t0": t0,
                        "t1": t1,
                        "score": score,
                        "texts": texts,
                        "exception": exception,
                    },
                )
    return results

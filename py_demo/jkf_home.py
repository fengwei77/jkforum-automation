import sys
from typing import Optional
import uvicorn
from fastapi import FastAPI, BackgroundTasks, Request
from pydantic import BaseModel
import json
import requests
import os
import time
import importlib
from loguru import logger
from typing import List, Dict
from Config.settings import TEMP_FILES, USER_FILES, USER_SESSIONS, PY_REFRESH_THREAD, MACHINE_ID, N8N_WEBHOOK_URL
from Modules.login import Login
from celery import Celery
from pydantic import BaseModel
from typing import List
import asyncio
from concurrent.futures import ThreadPoolExecutor
import concurrent.futures
from functools import partial
from typing import Union, Dict
import psutil
import gc
import logging

local_time = time.localtime()
time_ymd = time.strftime('%Y_%m_%d_%H_%M', local_time)
logger.remove()  # Remove the default handler to avoid double logging 
logger.add(f"logs/file_{time_ymd}.log", rotation="1 day", retention="30 days", compression="zip", encoding="utf-8", level="INFO")

# import tracemalloc
#
# tracemalloc.start()
# 用於存儲任務的佇列
tasks_queue = []
futures = []
watch_tasks = []

# 用於控制執行緒數量
MAX_WORKERS = 1
executor = concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS)

# 判斷資料匣存不存在
if not os.path.exists(TEMP_FILES):
    os.makedirs(TEMP_FILES, 0o777)
    print(f'TEMP_FILES is done')
if not os.path.exists(USER_SESSIONS):
    os.makedirs(USER_SESSIONS, 0o777)
    print(f'USER_SESSIONS is done')
if not os.path.exists(USER_FILES):
    os.makedirs(USER_FILES, 0o777)
    print(f'USER_FILES is done')

# 測試
POST_URL = "https://www.jkforum.net/p/thread-6118594-1-1.html"
POST_ACC = "joshjkf"
POST_PWD = "Jash!@#$5678"

celery_app = Celery("tasks", broker="pyamqp://guest@localhost//")

app = FastAPI()


# airtable 任務內容
class Task(BaseModel):
    TASK_ID: Union[str, int] | None = None
    TASK_PRIORITY: Union[str, int] | None = None
    TIME_REQUESTED: str | None = None
    POST_KEY: Union[str, int] | None = None
    POST_URL: str | None = None
    POST_ACC: str | None = None
    POST_PWD: str | None = None
    # POST_OWNER: int | None = None
    # IDLE: int | None = None


class Tasks(BaseModel):
    TASKS: List[Task]


@app.get('/test_n8n_hook')
async def test_n8n_hook():
    print(POST_ACC)
    login = Login(POST_URL, POST_ACC, POST_PWD)
    refresh_bot = await asyncio.wait_for(login.run(), timeout=300)
    print(refresh_bot)
    if refresh_bot is not None:
        RESP_JSON = {
            "TASK_ID": "task.TASK_ID",
            "STATE_CODE": 2301,
            "POST_KEY": "task.POST_KEY",
            "POST_EXPIRED": refresh_bot[2],
            "POST_PUBLISHED": refresh_bot[5],
            "POST_THUMBNAIL": refresh_bot[3],
            # "POST_OWNER": 'task.POST_OWNER',
            # "IDLE": 'task.IDLE',
        }
        resp_json_string = json.dumps(RESP_JSON)
        print(resp_json_string)
        time.sleep(1)
        print(N8N_WEBHOOK_URL)
        response = requests.post(N8N_WEBHOOK_URL, json=resp_json_string)
        print(response)

        del login
        logger.info(f"刷新完畢清掉物件")
        # return response


@app.get("/")
async def read_root():
    return {"描述": "提供API對接機器人專用服務"}


@app.get('/getCurrentTasks')
async def getCurrentTasks(background_tasks: BackgroundTasks):
    background_tasks.add_task(check_queue, watch_tasks)
    # background_tasks.add_task(check_futures, futures)
    return {"watch_tasks": watch_tasks}


@app.delete("/delTask/{post_key}")
async def delTask(post_key: str, background_tasks: BackgroundTasks):
    global watch_tasks
    background_tasks.add_task(check_queue, watch_tasks)
    watch_tasks = [task for task in watch_tasks if task.POST_KEY != post_key]
    return {"message": f"Tasks with POST_KEY {post_key} have been deleted."}


def check_queue(watch_tasks):
    # 在這裡檢查 tasks_queue 並回傳結果
    return watch_tasks


@app.post('/applyRefresh')
async def applyRefresh(tasks: Tasks, request: Request):
    client_ip = request.client.host
    logger.info(f"Received applyRefresh request from IP: {client_ip}")
    for task in tasks.TASKS:
        if task.POST_ACC != "" and task.POST_PWD != "":
            if not any(t.POST_URL == task.POST_URL for t in tasks_queue):
                print(f"加入隊列: {task.POST_ACC}")
                tasks_queue.append(task)
    tasks_queue.sort(key=lambda t: t.TASK_PRIORITY, reverse=True)
    print(f"applyRefresh tasks_queue length: {len(tasks_queue)}")
    return {"message": "Tasks received successfully!"}

semaphore = asyncio.Semaphore(1)
session = requests.Session() 

async def execute_task(task: Task):
    async with semaphore:
        try:
            print(f"Executing task: {task.TASK_ID}")
            login = Login(task.POST_URL, task.POST_ACC, task.POST_PWD)
            refresh_bot = None

            retry_count = 0
            max_retry_count = 1

            while refresh_bot is None and retry_count < max_retry_count:
                try:
                    refresh_bot = await asyncio.wait_for(login.run(), timeout=300)
                    if refresh_bot[4] == "302":
                        retry_count += 1
                        refresh_bot = None
                    elif refresh_bot[4] == "303":
                        retry_303_count = 0
                        while refresh_bot[4] == "303" and retry_303_count < 3:
                            retry_303_count += 1
                            print(f"Retrying login.run() due to error 303, attempt: {retry_303_count}")
                            refresh_bot = await asyncio.wait_for(login.run(), timeout=300)
                    else:
                        break
                except asyncio.TimeoutError:
                    retry_count += 1
                    logger.debug(f"Timeout error occurred. Retry {retry_count}/{max_retry_count}...")
                    continue

            if refresh_bot is None:
                logger.debug("Error: Login failed after multiple retries.")
            else:
                _STATE_CODE = "2301"
                if refresh_bot[4] == "305":
                    _STATE_CODE = "2305"
                elif refresh_bot[4] == "303":
                    _STATE_CODE = "2303"
                elif refresh_bot[4] == "302":
                    _STATE_CODE = "2302"
                elif refresh_bot[4] == "309":
                    _STATE_CODE = "2309"    
                elif refresh_bot[2] == 0:
                    _STATE_CODE = "2304"

                RESP_JSON = {
                    "TASK_ID": task.TASK_ID,
                    "STATE_CODE": _STATE_CODE,
                    "POST_KEY": task.POST_KEY,
                    "POST_EXPIRED": refresh_bot[2],
                    "POST_PUBLISHED": refresh_bot[5],
                    "POST_THUMBNAIL": refresh_bot[3],
                }
                headers = {'Content-Type': 'application/json'}
                response = session.post(N8N_WEBHOOK_URL, json=RESP_JSON, headers=headers)
                response.close()

            del login
            gc.collect()
        except Exception as e:
            print(f"Error in task {task.TASK_ID}: {e}")
            gc.collect()
        finally:
            if task in tasks_queue:
                tasks_queue.remove(task)
            logger.info(f"Updated tasks_queue length: {len(tasks_queue)}")
            
# 全域定義一個鎖
queue_lock = asyncio.Lock()

async def execute_tasks():
    while True:
        if len(tasks_queue) > 0:
            async with queue_lock:
                task = tasks_queue.pop(0)  # 保護對 tasks_queue 的操作
            asyncio.create_task(execute_task(task))
        await asyncio.sleep(1)


@app.on_event("startup")
async def startup_event():
    print("Application startup")
    asyncio.create_task(execute_tasks())

@app.on_event("shutdown")
async def shutdown_event():
    print("Application shutdown")

# uvicorn.run(app, host="py_app2.running-jack.com", port=8088)
uvicorn.run(app, host="0.0.0.0", port=8088)
#uvicorn.run(app, host="127.0.0.1", port=8000)

# snapshot = tracemalloc.take_snapshot()
# top_stats = snapshot.statistics('lineno')
#
# print("[ Top 10 ]")
# for stat in top_stats[:10]:
#     print(stat)

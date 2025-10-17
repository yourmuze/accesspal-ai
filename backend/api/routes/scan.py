from fastapi import APIRouter, HTTPException
from workers.tasks import scan_website_task

router = APIRouter(prefix="/scan", tags=["Scan"])

@router.post("/start")
async def start_scan(url: str):
    """
    Создаёт фоновую задачу аудита сайта.
    Возвращает task_id.
    """
    if not url.startswith("http"):
        url = "https://" + url

    task = scan_website_task.delay(url)
    return {"task_id": task.id}

@router.get("/status/{task_id}")
async def get_status(task_id: str):
    """
    Проверяет статус выполнения задачи.
    """
    task = scan_website_task.AsyncResult(task_id)
    return {"task_id": task_id, "status": task.status}

@router.get("/result/{task_id}")
async def get_result(task_id: str):
    """
    Возвращает результат задачи после завершения.
    """
    task = scan_website_task.AsyncResult(task_id)
    if not task.ready():
        raise HTTPException(status_code=404, detail="Задача ещё выполняется")
    return task.result

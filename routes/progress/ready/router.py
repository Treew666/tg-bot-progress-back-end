from fastapi import APIRouter
from fastapi.responses import JSONResponse

from functions.processing_json import (
    add_ready_user_progress,
    delete_ready_user_progress,
    is_progress_in_user_id,
    is_user_id_in_vault,
)
from routes.types import ProgressRequest

router = APIRouter()


# Текста возращаемых деталей
USER_NOT_FOUND = "the user, {user_id}, not found"
USER_HAVE_NOT_PROGRESS = "the user, {user_id}, has no progress, {progress_name}"
SUCCESSFUL_ADD = (
    "successful add today date, {today}, in progress, {progress_name}, for user, {user_id}"
)
SUCCESSFUL_DELETE = (
    "successful delete today date, {today}, in progress, {progress_name}, for user, {user_id}"
)


@router.post(
    "/{user_id}",
    status_code=200,
    responses={
        200: {
            "description": "Успешно отметил выполнение",
            "content": {"application/json": {"example": {"detail": SUCCESSFUL_ADD}}},
        },
        404: {
            "description": "Пользователь не найден, или у него не найден этот прогресс",
            "content": {
                "application/json": {
                    "examples": {
                        "user_not_found": {
                            "summary": "Пользователь не найден",
                            "value": {"detail": USER_NOT_FOUND},
                        },
                        "user_have_not_progress": {
                            "summary": "Прогресс не найден у пользователя",
                            "value": {"detail": USER_HAVE_NOT_PROGRESS},
                        },
                    }
                }
            },
        },
        422: {
            "description": "Тело запроса пустое или некоректнок",
            "content": {
                "application/json": {"example": {"detail": "Тело запроса пустое или некоректнок"}}
            },
        },
        500: {
            "description": "Неизвестна ошибка",
            "content": {"application/json": {"example": {"detail": "Описание ошибки"}}},
        },
    },
)
async def ready_progress(user_id: str, body: ProgressRequest) -> JSONResponse:
    """Добавление отметки (дату) выполнения прогресса"""
    try:
        progress_name = body.progress_name
        if not is_user_id_in_vault(user_id=user_id):
            return JSONResponse(
                status_code=404, content={"detail": USER_NOT_FOUND.format(user_id=user_id)}
            )

        if not is_progress_in_user_id(user_id=user_id, progress_name=progress_name):
            return JSONResponse(
                status_code=404,
                content={
                    "detail": USER_HAVE_NOT_PROGRESS.format(
                        user_id=user_id, progress_name=progress_name
                    )
                },
            )

        today = add_ready_user_progress(user_id=user_id, progress_name=progress_name)
        return JSONResponse(
            status_code=200,
            content={
                "detail": SUCCESSFUL_ADD.format(
                    today=today, progress_name=progress_name, user_id=user_id
                )
            },
        )

    except ValueError as valueError:
        return JSONResponse(status_code=500, content={"detail": f"{valueError}"})


@router.delete(
    "/{user_id}/{progress_name}",
    status_code=200,
    responses={
        200: {
            "desciption": "Успешно удалил ответку выполнения",
            "content": {"application/json": {"example": {"detail": SUCCESSFUL_DELETE}}},
        },
        404: {
            "description": "Пользователь не найден, или у него не найден этот прогресс",
            "content": {
                "applecation/json": {
                    "examples": {
                        "user_not_found": {
                            "summary": "Пользователь не найден",
                            "value": {"detail": USER_NOT_FOUND},
                        },
                        "user_have_not_progress": {
                            "summary": "Прогресс не найден у пользователя",
                            "value": {"detail": USER_HAVE_NOT_PROGRESS},
                        },
                    }
                }
            },
        },
        422: {
            "description": "Тело запроса пустое или некоректнок",
            "content": {
                "application/json": {"example": {"detail": "Тело запроса пустое или некоректнок"}}
            },
        },
        500: {
            "description": "Неизвестна ошибка",
            "content": {"application/json": {"example": {"detail": "Описание ошибки"}}},
        },
    },
)
async def delete_ready_progress(user_id: str, progress_name: str) -> JSONResponse:
    """Удаления отметки (даты) выполнения прогресса"""
    try:
        if not is_user_id_in_vault(user_id=user_id):
            return JSONResponse(status_code=404, content=USER_NOT_FOUND.format(user_id=user_id))
        if not is_progress_in_user_id(user_id=user_id, progress_name=progress_name):
            return JSONResponse(
                status_code=404,
                content={
                    "detail": USER_HAVE_NOT_PROGRESS.format(
                        user_id=user_id, progress_name=progress_name
                    )
                },
            )

        today = delete_ready_user_progress(user_id=user_id, progress_name=progress_name)
        return JSONResponse(
            status_code=200,
            content={
                "detail": SUCCESSFUL_DELETE.format(
                    today=today, progress_name=progress_name, user_id=user_id
                )
            },
        )
    except ValueError as valueError:
        return JSONResponse(status_code=500, content={"detail": f"{valueError}"})

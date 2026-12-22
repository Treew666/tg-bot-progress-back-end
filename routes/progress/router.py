from fastapi import APIRouter
from fastapi.responses import JSONResponse

from functions.processing_json import (
    add_progress_user,
    delete_progress_user,
    is_progress_in_user_id,
    is_user_id_in_vault,
)
from routes.types import ProgressRequest

router = APIRouter()

SUCCESSFUL_ADD_USER_AND_PROGRESS = "successful add progress, {progress_name}, for user, {user_id}"
SUCCESSFUL_ADD_USERS_PROGRESS = "successful add user, {user_id}, and progress, {progress_name}"
SUCCESSFUL_DELETE_PROGRESS = "succesful delete progress, {progress_name}, for user, {user_id}"
USER_NOT_FOUND = "the user, {user_id}, not found"
USER_HAVE_NOT_PROGRESS = "the user, {user_id}, has no progress, {progress_name}"


@router.post(
    "/{user_id}",
    status_code=200,
    responses={
        200: {
            "description": "Успешное создание пользователя и добавление прогресса или только добавлени прогресса к уже существующему пользователю",
            "content": {
                "application/json": {
                    "examples": {
                        "add_user_and_progress": {
                            "summary": "Пользователь и прогресс добавлены",
                            "value": SUCCESSFUL_ADD_USER_AND_PROGRESS,
                        },
                        "add_users_progress": {
                            "summary": "Прогресс для пользователя добавлен",
                            "value": SUCCESSFUL_ADD_USERS_PROGRESS,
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
async def add_progress(user_id: str, body: ProgressRequest) -> JSONResponse:
    """Добавление прогресса"""
    progress_name = body.progress_name
    try:
        if is_user_id_in_vault(user_id=user_id):
            text_info = SUCCESSFUL_ADD_USER_AND_PROGRESS.format(
                progress_name=progress_name, user_id=user_id
            )
        else:
            text_info = SUCCESSFUL_ADD_USERS_PROGRESS.format(
                progress_name=progress_name, user_id=user_id
            )

        add_progress_user(user_id=user_id, progress_name=progress_name)
        return JSONResponse(status_code=200, content={"detail": text_info})

    except ValueError as valueError:
        return JSONResponse(status_code=500, content={"detail": f"{valueError}"})


@router.delete(
    "/{user_id}/{progress_name}",
    status_code=200,
    responses={
        200: {
            "description": "Усешное удаление прогресса у пользователя",
            "content": {"application/json": {"example": {"detail": SUCCESSFUL_DELETE_PROGRESS}}},
        },
        404: {
            "description": "Пользователь не найден или у него не найден этот прогресс",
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
async def delete_progress(user_id: str, progress_name: str) -> JSONResponse:
    """Удаление прогресса"""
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
        delete_progress_user(user_id=user_id, progress_name=progress_name)
        return JSONResponse(
            status_code=200,
            content={
                "detail": SUCCESSFUL_DELETE_PROGRESS.format(
                    progress_name=progress_name, user_id=user_id
                )
            },
        )
    except ValueError as valueError:
        return JSONResponse(status_code=500, content={"datail": f"{valueError}"})

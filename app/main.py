# Учебные подробные комментарии: они объясняют не только действие строки, но и зачем она нужна в архитектуре лабораторной.
# Импортируем FastAPI — главный класс фреймворка. Через него создается приложение, к которому потом подключаются middleware, роутеры и служебные обработчики запуска/остановки.
from fastapi import FastAPI
# Подключаем нужный модуль проекта или библиотеку. По импорту видно, с каким слоем работает файл: HTTP, база данных, кеш, безопасность или MinIO.
from fastapi.responses import HTMLResponse
# Подключаем нужный модуль проекта или библиотеку. По импорту видно, с каким слоем работает файл: HTTP, база данных, кеш, безопасность или MinIO.
from fastapi.middleware.cors import CORSMiddleware
# Подключаем роутер из отдельного контроллера. Так приложение остается модульным: auth, files, profile и parts живут в разных файлах, но собираются в main.py.
from app.controllers.part_controller import router as parts_router
# Подключаем роутер из отдельного контроллера. Так приложение остается модульным: auth, files, profile и parts живут в разных файлах, но собираются в main.py.
from app.controllers.auth_controller import router as auth_router
# Подключаем роутер из отдельного контроллера. Так приложение остается модульным: auth, files, profile и parts живут в разных файлах, но собираются в main.py.
from app.controllers.profile_controller import router as profile_router
# Подключаем роутер из отдельного контроллера. Так приложение остается модульным: auth, files, profile и parts живут в разных файлах, но собираются в main.py.
from app.controllers.storage_controller import router as files_router
# Подключаем middleware авторизации. Оно срабатывает до endpoint-ов, читает JWT из cookie и подготавливает request.state.user_id для защищенных маршрутов.
from app.middleware.auth import AuthMiddleware
# Подключаем нужный модуль проекта или библиотеку. По импорту видно, с каким слоем работает файл: HTTP, база данных, кеш, безопасность или MinIO.
from app.config import settings
# Подключаем нужный модуль проекта или библиотеку. По импорту видно, с каким слоем работает файл: HTTP, база данных, кеш, безопасность или MinIO.
from app.services.cache_service import cache_service
# Подключаем общий экземпляр StorageService. Он отвечает за работу с MinIO: создание bucket, загрузку, скачивание и удаление файлов.
from app.services.storage_service import storage_service
# Подключаем нужный модуль проекта или библиотеку. По импорту видно, с каким слоем работает файл: HTTP, база данных, кеш, безопасность или MinIO.
from app.database import close_database, init_database

# Создаем приложение
# Создаем объект FastAPI-приложения. Это центральная точка backend-а: все маршруты, middleware, Swagger и события жизненного цикла привязываются к этому объекту.
app = FastAPI(
    # title отображается в Swagger UI и помогает понять, какое приложение открыто в документации API.
    title="Auto Parts API",
    # description раскрывает назначение проекта: CRUD автозапчастей, авторизация, кеш Redis, MongoDB и хранение файлов через MinIO.
    description="API для управления запчастями с JWT/OAuth-аутентификацией, Redis, MongoDB и хранением файлов в MinIO",
    # version показывает версию API. Здесь 7.0.0 подчеркивает, что это седьмая лабораторная с добавленным Storage/MinIO.
    version="7.0.0"
# Закрываем многострочный вызов функции. Все параметры выше уже переданы, и Python завершает эту инструкцию.
)

# Разбираем строку CORS_ORIGINS из .env в список адресов. Это нужно, чтобы FastAPI понимал, каким frontend-страницам разрешено обращаться к API из браузера.
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]

# CORS middleware
# Вызываем app.add_middleware и открываем многострочную настройку middleware. Ниже перечисляются класс middleware и его параметры.
app.add_middleware(
    # Передаем сам класс CORSMiddleware в FastAPI. Ниже идут его настройки: origins, credentials, methods и headers.
    CORSMiddleware,
    # Разрешаем запросы только с адресов из cors_origins. Это защита браузерного уровня от нежелательных сторонних сайтов.
    allow_origins=cors_origins,
    # Разрешаем браузеру отправлять cookies. Это важно, потому что access_token и refresh_token в проекте хранятся именно в HttpOnly cookies.
    allow_credentials=True,
    # Разрешаем все HTTP-методы: GET, POST, PUT, PATCH, DELETE. Проект использует их для чтения, создания, обновления и удаления ресурсов.
    allow_methods=["*"],
    # Разрешаем любые заголовки запроса, чтобы Swagger/test_ui и возможный frontend могли отправлять Content-Type и другие служебные заголовки.
    allow_headers=["*"],
# Закрываем многострочный вызов функции. Все параметры выше уже переданы, и Python завершает эту инструкцию.
)

# Auth middleware (проверка JWT токенов)
# Подключаем собственную авторизацию глобально. После этой строки каждый запрос сначала проходит проверку access_token из cookies.
app.add_middleware(AuthMiddleware)

# Подключаем роутеры
# Подключаем маршруты авторизации: регистрация, вход, refresh, logout, OAuth и whoami. Префикс /auth уже задан внутри auth_controller.py.
app.include_router(auth_router)  # Auth endpoints (префикс /auth уже в роутере)
# Подключаем маршруты файлов. Благодаря этому API получает endpoint-ы /files для загрузки, скачивания и удаления объектов из MinIO.
app.include_router(files_router)
# Подключаем маршруты профиля. Они нужны, чтобы пользователь мог получить профиль и привязать avatar_file_id к загруженному файлу.
app.include_router(profile_router)
# Подключаем CRUD автозапчастей с внешним префиксом /api/v1. Версионирование API помогает развивать проект без поломки старых клиентов.
app.include_router(parts_router, prefix="/api/v1")  # Parts endpoints


# Регистрируем обработчик запуска приложения. FastAPI выполнит следующую функцию один раз при старте сервера, до обработки пользовательских запросов.
@app.on_event("startup")
# Функция запуска подготавливает инфраструктуру: подключает MongoDB и убеждается, что bucket в MinIO существует.
async def startup_event():
    # Инициализируем MongoDB и Beanie-модели. Без этого приложение не сможет читать пользователей, запчасти, токены и метаданные файлов.
    await init_database()
    # Проверяем bucket в MinIO и создаем его при необходимости. Это делает запуск воспроизводимым: не нужно вручную создавать хранилище перед тестами.
    await storage_service.ensure_bucket()


# Регистрируем обработчик остановки приложения. Он нужен, чтобы аккуратно закрыть соединения и не оставлять открытые сетевые ресурсы.
@app.on_event("shutdown")
# Функция остановки освобождает подключения к Redis и MongoDB, когда сервер завершается.
async def shutdown_event():
    # Закрываем Redis-клиент. Это корректное завершение работы кеша и сетевого соединения.
    await cache_service.close()
    # Закрываем соединение с MongoDB, чтобы приложение завершилось чисто и без зависших подключений.
    await close_database()


# Описываем корневой endpoint. Он полезен для быстрой проверки, что API запущен и какие основные разделы доступны.
@app.get("/")
# Объявляем отдельную функцию. Она выделяет самостоятельный шаг бизнес-логики, чтобы код можно было переиспользовать и тестировать.
async def root():
    # Формируем словарь ответа. Обычно сюда попадают только публичные поля, без секретов и внутренних ключей.
    return {
        # Задаем структуру данных, параметр или поле с типом. Типы помогают Pydantic и IDE понимать ожидаемый формат.
        "message": "Auto Parts API v7.0 with MongoDB, Redis and MinIO",
        # Задаем структуру данных, параметр или поле с типом. Типы помогают Pydantic и IDE понимать ожидаемый формат.
        "docs": "/docs",
        # Задаем структуру данных, параметр или поле с типом. Типы помогают Pydantic и IDE понимать ожидаемый формат.
        "auth": "/auth/whoami",
        # Задаем структуру данных, параметр или поле с типом. Типы помогают Pydantic и IDE понимать ожидаемый формат.
        "files": "/files",
        # Задаем структуру данных, параметр или поле с типом. Типы помогают Pydantic и IDE понимать ожидаемый формат.
        "profile": "/profile",
    # Закрываем словарь. Он собрал связанные параметры или данные ответа в одну структуру.
    }


# Описываем healthcheck endpoint. Его используют Docker, разработчик или мониторинг, чтобы понять, жив ли сервис.
@app.get("/health")
# Объявляем отдельную функцию. Она выделяет самостоятельный шаг бизнес-логики, чтобы код можно было переиспользовать и тестировать.
async def health_check():
    # Формируем словарь ответа. Обычно сюда попадают только публичные поля, без секретов и внутренних ключей.
    return {"status": "healthy"}


# Кастомная Swagger UI страница
# Декоратор сообщает фреймворку или Pydantic, как использовать следующую функцию или класс: как endpoint, валидатор или lifecycle-hook.
@app.get("/docs", response_class=HTMLResponse)
# Объявляем отдельную функцию. Она выделяет самостоятельный шаг бизнес-логики, чтобы код можно было переиспользовать и тестировать.
async def custom_docs():
    return HTMLResponse(content="""
<!DOCTYPE html>
<html>
<head>
    <title>Auto Parts API - Swagger UI</title>
    <meta charset="utf-8"/>
    <link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui.css">
    <link rel="shortcut icon" href="https://fastapi.tiangolo.com/img/favicon.png"/>
    <style>
        .auto-fill-btn {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            margin-left: 10px;
            font-size: 12px;
            display: inline-block;
        }
        .auto-fill-btn:hover { background: #45a049; }
        .auto-fill-info {
            background: #e3f2fd;
            padding: 10px;
            border-radius: 4px;
            margin: 10px 0;
            font-size: 13px;
            border-left: 4px solid #2196F3;
        }
        .auto-fill-error {
            background: #ffebee;
            border-left-color: #f44336;
        }
        .part-preview {
            background: #f5f5f5;
            padding: 10px;
            border-radius: 4px;
            margin-top: 10px;
            font-family: monospace;
            font-size: 12px;
            white-space: pre-wrap;
            word-break: break-all;
        }
        .auth-status {
            background: #fff3cd;
            padding: 10px;
            border-radius: 4px;
            margin: 10px 0;
            font-size: 13px;
            border-left: 4px solid #ffc107;
        }
        .auth-status.authenticated {
            background: #d4edda;
            border-left-color: #28a745;
        }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js"></script>
    <script>
        const ui = SwaggerUIBundle({
            url: '/openapi.json',
            dom_id: '#swagger-ui',
            layout: 'BaseLayout',
            deepLinking: true,
            showExtensions: true,
            showCommonExtensions: true,
            tryItOutEnabled: true,
            presets: [
                SwaggerUIBundle.presets.apis,
                SwaggerUIBundle.SwaggerUIStandalonePreset
            ],
            onComplete: function() {
                console.log('Swagger UI loaded!');
                
                // Добавляем индикатор статуса аутентификации
                function updateAuthStatus() {
                    const hasAuthCookie = document.cookie.split(';').some(c => c.trim().startsWith('access_token='));
                    
                    const topBar = document.querySelector('.topbar');
                    if (topBar) {
                        let statusDiv = document.querySelector('.auth-status-indicator');
                        if (!statusDiv) {
                            statusDiv = document.createElement('div');
                            statusDiv.className = 'auth-status-indicator';
                            statusDiv.style.cssText = 'position: fixed; top: 10px; right: 10px; z-index: 9999;';
                            topBar.parentNode.insertBefore(statusDiv, topBar.nextSibling);
                        }
                        
                        if (hasAuthCookie) {
                            statusDiv.innerHTML = '<div class="auth-status authenticated">Авторизован</div>';
                        } else {
                            statusDiv.innerHTML = '<div class="auth-status">Не авторизован</div>';
                        }
                    }
                }
                
                // Обновляем статус при загрузке и при изменениях
                updateAuthStatus();
                setInterval(updateAuthStatus, 2000);
            }
        });
    </script>
</body>
</html>
""")




from os import environ
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from common.auth import COOKIE_SECURE
from routers.api.user_routers import user_router
from routers.web.web_product_routers import web_product_router
from routers.web.web_user_routers import web_user_router

load_dotenv()
app = FastAPI(title='SmartLogix', version='0.1.0')

app.add_middleware(SessionMiddleware, secret_key=environ['SESSION_SECRET'], https_only=COOKIE_SECURE)

app.mount('/static', StaticFiles(directory='static'), name='static')

app.include_router(user_router)
app.include_router(web_user_router)
app.include_router(web_product_router)



if __name__ == '__main__':
    uvicorn.run('main:app', host='127.0.0.1', port=8000, reload=True)
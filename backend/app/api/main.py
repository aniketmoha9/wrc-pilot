from fastapi import APIRouter
from app.api.routes import login, users, utils, agent, rally, news, polls, drivers, cars, telemetry, stages, seasons


api_router = APIRouter()
api_router.include_router(login.router, tags=["Login"])

api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(utils.router, prefix="/utils", tags=["Utils"])

api_router.include_router(agent.router, prefix="/agent-builder", tags=["Rally Coach"])

api_router.include_router(news.router, tags=["News"])
api_router.include_router(polls.router, tags=["Fan Poll"])

api_router.include_router(seasons.router, tags=["Seasons"])
api_router.include_router(rally.router, tags=["Rallies"])
api_router.include_router(drivers.router, tags=["Drivers"])
api_router.include_router(cars.router, tags=["Cars"])
api_router.include_router(telemetry.router, tags=["Telemetry"])
api_router.include_router(stages.router, tags=["Stages"])


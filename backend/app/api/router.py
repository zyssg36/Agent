from fastapi import APIRouter

from app.api.endpoints import analysis, auth, config_center, reports, screener, stocks, system, trading, users, watchlist


api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(analysis.router)
api_router.include_router(config_center.router)
api_router.include_router(screener.router)
api_router.include_router(watchlist.router)
api_router.include_router(stocks.router)
api_router.include_router(trading.router)
api_router.include_router(reports.router)
api_router.include_router(system.router)
api_router.include_router(users.router)

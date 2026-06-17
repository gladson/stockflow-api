"""Aggregator router — includes all domain routers."""

from fastapi import APIRouter

from inventory.infrastructure.web.api.health_router import router as health_router
from inventory.infrastructure.web.api.product_router import router as product_router
from inventory.infrastructure.web.api.stock_router import router as stock_router
from inventory.infrastructure.web.api.category_router import router as category_router
from inventory.infrastructure.web.api.supplier_router import router as supplier_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(product_router)
api_router.include_router(stock_router)
api_router.include_router(category_router)
api_router.include_router(supplier_router)

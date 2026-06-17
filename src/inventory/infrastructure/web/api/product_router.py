"""Product REST endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query

from inventory.infrastructure.web.dependencies import get_product_repo, get_uow
from inventory.infrastructure.web.schemas.product_schema import ProductCreateRequest, ProductUpdateRequest
from inventory.application.dto.product_dto import (
    CreateProductInputDTO, UpdateProductInputDTO, GetProductInputDTO,
)
from inventory.application.use_cases.product.create_product import CreateProductUseCase
from inventory.application.use_cases.product.get_product import GetProductUseCase
from inventory.application.use_cases.product.list_products import ListProductsUseCase
from inventory.application.use_cases.product.update_product import UpdateProductUseCase
from inventory.application.use_cases.product.delete_product import DeleteProductUseCase

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", status_code=201)
def create_product(body: ProductCreateRequest, product_repo=Depends(get_product_repo), uow=Depends(get_uow)):
    uc = CreateProductUseCase(product_repo, uow)
    result = uc.execute(CreateProductInputDTO(
        sku=body.sku, name=body.name, description=body.description,
        category_id=body.category_id, unit_of_measure=body.unit_of_measure,
        cost_price=body.cost_price, selling_price=body.selling_price,
    ))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return {"id": str(result.id), "sku": result.sku, "name": result.name,
            "description": result.description, "category_id": str(result.category_id) if result.category_id else None,
            "unit_of_measure": result.unit_of_measure, "cost_price": str(result.cost_price),
            "selling_price": str(result.selling_price), "is_active": result.is_active,
            "created_at": result.created_at.isoformat() if result.created_at else None,
            "updated_at": result.updated_at.isoformat() if result.updated_at else None}


@router.get("")
def list_products(
    active_only: bool = Query(True),
    category_id: uuid.UUID | None = Query(None),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    product_repo=Depends(get_product_repo),
):
    uc = ListProductsUseCase(product_repo)
    return uc.execute({
        "active_only": active_only, "category_id": category_id,
        "search": search, "page": page, "limit": limit,
    })


@router.get("/{product_id}")
def get_product(product_id: uuid.UUID, product_repo=Depends(get_product_repo)):
    uc = GetProductUseCase(product_repo)
    result = uc.execute(GetProductInputDTO(id=product_id))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(404, detail=result.errors)
    return {"id": str(result.id), "sku": result.sku, "name": result.name,
            "description": result.description, "category_id": str(result.category_id) if result.category_id else None,
            "unit_of_measure": result.unit_of_measure, "cost_price": str(result.cost_price),
            "selling_price": str(result.selling_price), "is_active": result.is_active,
            "created_at": result.created_at.isoformat() if result.created_at else None,
            "updated_at": result.updated_at.isoformat() if result.updated_at else None}


@router.put("/{product_id}")
def update_product(product_id: uuid.UUID, body: ProductUpdateRequest,
                   product_repo=Depends(get_product_repo), uow=Depends(get_uow)):
    uc = UpdateProductUseCase(product_repo, uow)
    result = uc.execute(UpdateProductInputDTO(
        id=product_id, name=body.name, description=body.description,
        category_id=body.category_id, unit_of_measure=body.unit_of_measure,
        cost_price=body.cost_price, selling_price=body.selling_price, is_active=body.is_active,
    ))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return {"id": str(result.id), "sku": result.sku, "name": result.name,
            "description": result.description, "category_id": str(result.category_id) if result.category_id else None,
            "unit_of_measure": result.unit_of_measure, "cost_price": str(result.cost_price),
            "selling_price": str(result.selling_price), "is_active": result.is_active,
            "created_at": result.created_at.isoformat() if result.created_at else None,
            "updated_at": result.updated_at.isoformat() if result.updated_at else None}


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: uuid.UUID, product_repo=Depends(get_product_repo), uow=Depends(get_uow)):
    uc = DeleteProductUseCase(product_repo, uow)
    result = uc.execute(GetProductInputDTO(id=product_id))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)

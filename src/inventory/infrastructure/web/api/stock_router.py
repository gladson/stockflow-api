"""Stock REST endpoints with pagination."""

import uuid

from fastapi import APIRouter, Depends, Query

from inventory.infrastructure.web.dependencies import get_stock_repo, get_product_repo, get_movement_repo, get_uow
from inventory.application.dto.stock_dto import AddStockInputDTO, RemoveStockInputDTO, GetStockLevelInputDTO
from inventory.application.use_cases.stock.add_stock import AddStockUseCase
from inventory.application.use_cases.stock.remove_stock import RemoveStockUseCase
from inventory.application.use_cases.stock.get_stock_level import GetStockLevelUseCase
from inventory.application.use_cases.stock.list_low_stock import ListLowStockUseCase
from inventory.application.use_cases.stock.get_movement_history import GetMovementHistoryUseCase

router = APIRouter(prefix="/stock", tags=["stock"])


@router.get("")
def list_stock(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    stock_repo=Depends(get_stock_repo),
):
    total = stock_repo.count_all()
    from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
    params = PaginationParams(page=page, limit=limit)
    items = stock_repo.list_all(skip=params.offset, limit=params.limit)
    return PaginatedOutput.from_results(
        docs=[{"id": str(s.id), "product_id": str(s.product_id),
               "quantity": s.quantity, "min_stock": s.threshold.min_stock,
               "ideal_stock": s.threshold.ideal_stock, "location": s.location}
              for s in items],
        total=total, params=params,
    )


@router.get("/low")
def list_low_stock(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    stock_repo=Depends(get_stock_repo),
    product_repo=Depends(get_product_repo),
):
    uc = ListLowStockUseCase(stock_repo, product_repo)
    return uc.execute({"page": page, "limit": limit})


@router.get("/{product_id}")
def get_stock_level(product_id: uuid.UUID, stock_repo=Depends(get_stock_repo), product_repo=Depends(get_product_repo)):
    uc = GetStockLevelUseCase(stock_repo, product_repo)
    result = uc.execute(GetStockLevelInputDTO(product_id=product_id))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(404, detail=result.errors)
    return {"id": str(result.id) if result.id else None, "product_id": str(result.product_id or product_id),
            "product_name": result.product_name, "product_sku": result.product_sku,
            "quantity": result.quantity, "min_stock": result.min_stock,
            "ideal_stock": result.ideal_stock, "location": result.location,
            "last_movement_at": result.last_movement_at.isoformat() if result.last_movement_at else None}


@router.post("/add", status_code=201)
def add_stock(body, stock_repo=Depends(get_stock_repo), product_repo=Depends(get_product_repo),
              movement_repo=Depends(get_movement_repo), uow=Depends(get_uow)):
    from inventory.infrastructure.web.schemas.stock_schema import StockAddRequest
    if not isinstance(body, StockAddRequest):
        body = StockAddRequest(**body) if isinstance(body, dict) else body
    uc = AddStockUseCase(stock_repo, product_repo, movement_repo, uow)
    result = uc.execute(AddStockInputDTO(
        product_id=body.product_id, quantity=body.quantity,
        unit_price=body.unit_price, reason=body.reason, supplier_id=body.supplier_id,
    ))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return result


@router.post("/remove", status_code=201)
def remove_stock(body, stock_repo=Depends(get_stock_repo), product_repo=Depends(get_product_repo),
                 movement_repo=Depends(get_movement_repo), uow=Depends(get_uow)):
    from inventory.infrastructure.web.schemas.stock_schema import StockRemoveRequest
    if not isinstance(body, StockRemoveRequest):
        body = StockRemoveRequest(**body) if isinstance(body, dict) else body
    uc = RemoveStockUseCase(stock_repo, product_repo, movement_repo, uow)
    result = uc.execute(RemoveStockInputDTO(product_id=body.product_id, quantity=body.quantity, reason=body.reason))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return result


@router.post("/adjust", status_code=201)
def adjust_stock(body, stock_repo=Depends(get_stock_repo), product_repo=Depends(get_product_repo),
                 movement_repo=Depends(get_movement_repo), uow=Depends(get_uow)):
    from inventory.infrastructure.web.schemas.stock_schema import StockAdjustRequest
    from inventory.domain.entities.stock_movement import StockMovement
    from inventory.domain.entities.stock_item import StockItem
    from inventory.domain.exceptions.domain_exceptions import NotFoundException
    from inventory.domain.exceptions.stock_exceptions import ProductInactiveException

    if not isinstance(body, StockAdjustRequest):
        body = StockAdjustRequest(**body) if isinstance(body, dict) else body

    result = {"success": True, "errors": []}
    try:
        product = product_repo.get_by_id(body.product_id)
        if product is None: raise NotFoundException("Product", str(body.product_id))
        if not product.is_active: raise ProductInactiveException(product.name)
        stock_item = stock_repo.get_by_product(body.product_id)
        if stock_item is None:
            stock_item = StockItem(product_id=product.id)
            stock_item = stock_repo.add(stock_item)
        if body.quantity > 0:
            stock_item.add_quantity(body.quantity)
        else:
            stock_item.remove_quantity(abs(body.quantity))
        movement = StockMovement.create_adjustment(product_id=body.product_id, quantity=body.quantity, reason=body.reason)
        movement_repo.add(movement)
        updated = stock_repo.update(stock_item)
        uow.commit()
        result["stock_item"] = {"id": str(updated.id), "product_id": str(updated.product_id),
                                "product_name": product.name, "product_sku": str(product.sku),
                                "quantity": updated.quantity, "min_stock": updated.threshold.min_stock,
                                "ideal_stock": updated.threshold.ideal_stock, "location": updated.location}
        result["movement"] = {"id": str(movement.id), "product_id": str(movement.product_id),
                              "movement_type": movement.movement_type.value, "quantity": movement.quantity,
                              "reason": movement.reason, "created_at": movement.created_at.isoformat()}
    except Exception as e:
        result["success"] = False
        result["errors"] = [str(e)]
    return result


@router.get("/{product_id}/movements")
def get_movement_history(
    product_id: uuid.UUID,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    movement_repo=Depends(get_movement_repo),
):
    uc = GetMovementHistoryUseCase(movement_repo)
    return uc.execute({"product_id": product_id, "page": page, "limit": limit})

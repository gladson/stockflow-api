"""Supplier REST endpoints with pagination."""

import uuid

from fastapi import APIRouter, Depends, Query

from inventory.infrastructure.web.dependencies import get_supplier_repo, get_uow
from inventory.infrastructure.web.schemas.supplier_schema import SupplierCreateRequest
from inventory.application.dto.supplier_dto import CreateSupplierInputDTO, LinkSupplierProductInputDTO
from inventory.application.use_cases.supplier.create_supplier import CreateSupplierUseCase
from inventory.application.use_cases.supplier.list_suppliers import ListSuppliersUseCase
from inventory.application.use_cases.supplier.link_supplier_product import LinkSupplierProductUseCase

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.post("", status_code=201)
def create_supplier(body: SupplierCreateRequest, supplier_repo=Depends(get_supplier_repo), uow=Depends(get_uow)):
    uc = CreateSupplierUseCase(supplier_repo, uow)
    result = uc.execute(CreateSupplierInputDTO(name=body.name, cnpj=body.cnpj, email=body.email, phone=body.phone))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return {"id": str(result.id), "name": result.name, "cnpj": result.cnpj, "email": result.email,
            "phone": result.phone, "is_active": result.is_active, "supplied_product_ids": []}


@router.get("")
def list_suppliers(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    supplier_repo=Depends(get_supplier_repo),
):
    uc = ListSuppliersUseCase(supplier_repo)
    return uc.execute({"page": page, "limit": limit})


@router.post("/{supplier_id}/products/{product_id}")
def link_product(supplier_id: uuid.UUID, product_id: uuid.UUID,
                 supplier_repo=Depends(get_supplier_repo), uow=Depends(get_uow)):
    uc = LinkSupplierProductUseCase(supplier_repo, uow)
    result = uc.execute(LinkSupplierProductInputDTO(supplier_id=supplier_id, product_id=product_id))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return {"id": str(result.id), "name": result.name, "cnpj": result.cnpj, "email": result.email,
            "phone": result.phone, "is_active": result.is_active,
            "supplied_product_ids": [str(pid) for pid in result.supplied_product_ids]}

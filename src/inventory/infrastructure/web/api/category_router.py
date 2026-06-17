"""Category REST endpoints with pagination."""

from fastapi import APIRouter, Depends, Query

from inventory.infrastructure.web.dependencies import get_category_repo, get_uow
from inventory.infrastructure.web.schemas.category_schema import CategoryCreateRequest
from inventory.application.dto.category_dto import CreateCategoryInputDTO
from inventory.application.use_cases.category.create_category import CreateCategoryUseCase
from inventory.application.use_cases.category.list_categories import ListCategoriesUseCase
from inventory.application.use_cases.category.get_category_tree import GetCategoryTreeUseCase

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", status_code=201)
def create_category(body: CategoryCreateRequest, category_repo=Depends(get_category_repo), uow=Depends(get_uow)):
    uc = CreateCategoryUseCase(category_repo, uow)
    result = uc.execute(CreateCategoryInputDTO(name=body.name, description=body.description, parent_id=body.parent_id))
    if not result.success:
        from fastapi import HTTPException; raise HTTPException(400, detail=result.errors)
    return {"id": str(result.id), "name": result.name, "description": result.description,
            "parent_id": str(result.parent_id) if result.parent_id else None, "is_active": result.is_active,
            "children": []}


@router.get("")
def list_categories(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    category_repo=Depends(get_category_repo),
):
    uc = ListCategoriesUseCase(category_repo)
    return uc.execute({"page": page, "limit": limit})


@router.get("/tree")
def get_category_tree(category_repo=Depends(get_category_repo)):
    uc = GetCategoryTreeUseCase(category_repo)
    result = uc.execute()
    def _serialize(cat):
        return {"id": str(cat.id), "name": cat.name, "description": cat.description,
                "parent_id": str(cat.parent_id) if cat.parent_id else None,
                "is_active": cat.is_active, "children": [_serialize(c) for c in cat.children]}
    return {"success": result.success, "errors": result.errors,
            "tree": [_serialize(root) for root in result.tree]}

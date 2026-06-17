"""Get category tree use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.category_dto import CategoryTreeOutputDTO, CategoryOutputDTO
from inventory.domain.ports.repositories import CategoryRepository


def _to_output(category) -> CategoryOutputDTO:
    """Recursively convert a domain category tree to DTO."""
    return CategoryOutputDTO(
        id=category.id,
        name=category.name,
        description=category.description,
        parent_id=category.parent_id,
        is_active=category.is_active,
        children=[_to_output(child) for child in category.children],
    )


class GetCategoryTreeUseCase(AbstractUseCase[None, CategoryTreeOutputDTO]):
    """Retrieves the full hierarchical category tree."""

    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    def execute(self, input_dto: None = None) -> CategoryTreeOutputDTO:
        output = CategoryTreeOutputDTO()
        try:
            roots = self.category_repo.get_tree()
            output.tree = [_to_output(root) for root in roots]
        except Exception as e:
            output.add_error(str(e))
        return output

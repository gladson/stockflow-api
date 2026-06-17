"""Create a category use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.category_dto import CreateCategoryInputDTO, CategoryOutputDTO
from inventory.domain.entities.category import Category
from inventory.domain.ports.repositories import CategoryRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork


class CreateCategoryUseCase(AbstractUseCase[CreateCategoryInputDTO, CategoryOutputDTO]):
    """Creates a new category."""

    def __init__(self, category_repo: CategoryRepository, uow: AbstractUnitOfWork):
        self.category_repo = category_repo
        self.uow = uow

    def execute(self, input_dto: CreateCategoryInputDTO) -> CategoryOutputDTO:
        output = CategoryOutputDTO()
        try:
            category = Category(
                name=input_dto.name,
                description=input_dto.description,
                parent_id=input_dto.parent_id,
            )
            saved = self.category_repo.add(category)
            self.uow.commit()

            output.id = saved.id
            output.name = saved.name
            output.description = saved.description
            output.parent_id = saved.parent_id
            output.is_active = saved.is_active
        except Exception as e:
            output.add_error(str(e))
        return output

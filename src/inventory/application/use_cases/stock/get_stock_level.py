"""Get stock level for a product use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.stock_dto import (
    GetStockLevelInputDTO, StockItemOutputDTO,
)
from inventory.domain.ports.repositories import StockRepository, ProductRepository


class GetStockLevelUseCase(AbstractUseCase[GetStockLevelInputDTO, StockItemOutputDTO]):
    """Queries the current stock level for a product."""

    def __init__(self, stock_repo: StockRepository, product_repo: ProductRepository):
        self.stock_repo = stock_repo
        self.product_repo = product_repo

    def execute(self, input_dto: GetStockLevelInputDTO) -> StockItemOutputDTO:
        output = StockItemOutputDTO()
        try:
            stock_item = self.stock_repo.get_by_product(input_dto.product_id)
            if stock_item is None:
                output.product_id = input_dto.product_id
                output.quantity = 0.0
                return output

            product = self.product_repo.get_by_id(input_dto.product_id)
            output.id = stock_item.id
            output.product_id = stock_item.product_id
            output.product_name = product.name if product else ""
            output.product_sku = str(product.sku) if product else ""
            output.quantity = stock_item.quantity
            output.min_stock = stock_item.threshold.min_stock
            output.ideal_stock = stock_item.threshold.ideal_stock
            output.location = stock_item.location
            output.last_movement_at = stock_item.last_movement_at
        except Exception as e:
            output.add_error(str(e))
        return output

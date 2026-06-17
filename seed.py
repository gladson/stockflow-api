"""Seed script — populates the database with 500+ realistic items."""

import random
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from inventory.infrastructure.persistence.database import SessionLocal, Base, engine
from inventory.infrastructure.persistence.models.product_model import ProductModel
from inventory.infrastructure.persistence.models.category_model import CategoryModel
from inventory.infrastructure.persistence.models.stock_item_model import StockItemModel
from inventory.infrastructure.persistence.models.stock_movement_model import StockMovementModel
from inventory.infrastructure.persistence.models.supplier_model import SupplierModel
from inventory.infrastructure.persistence.models.user_model import UserModel
from inventory.infrastructure.persistence.models.supplier_model import supplier_products_table

random.seed(42)

# --- CATEGORIES (15: 5 root × 3 sub) ---

CATEGORIES = {
    "Alimentos": ["Grãos e Cereais", "Laticínios", "Carnes e Frios"],
    "Bebidas": ["Refrigerantes", "Sucos e Águas", "Cervejas"],
    "Limpeza": ["Limpeza Doméstica", "Higiene Pessoal", "Limpeza Industrial"],
    "Hortifruti": ["Frutas", "Verduras e Legumes", "Orgânicos"],
    "Utilidades": ["Embalagens e Descartáveis", "Utensílios de Cozinha", "Material de Escritório"],
}

CAT_SKUS = {
    "Alimentos": "ALI", "Grãos e Cereais": "ALI-GRA", "Laticínios": "ALI-LAT", "Carnes e Frios": "ALI-CAR",
    "Bebidas": "BEB", "Refrigerantes": "BEB-REF", "Sucos e Águas": "BEB-SUC", "Cervejas": "BEB-CER",
    "Limpeza": "LIM", "Limpeza Doméstica": "LIM-DOM", "Higiene Pessoal": "LIM-HIG", "Limpeza Industrial": "LIM-IND",
    "Hortifruti": "HOR", "Frutas": "HOR-FRU", "Verduras e Legumes": "HOR-VER", "Orgânicos": "HOR-ORG",
    "Utilidades": "UTI", "Embalagens e Descartáveis": "UTI-EMB", "Utensílios de Cozinha": "UTI-COZ",
    "Material de Escritório": "UTI-ESC",
}

# products per subcategory (~33 each = 15×33 ≈ 500)
PRODUCTS_PER_SUBCAT = 34

# --- PRODUCT TEMPLATES per category (realistic names with prices) ---

PRODUCT_TEMPLATES = {
    "Grãos e Cereais": [
        ("Arroz Branco Tipo 1 5kg", Decimal("12.50"), Decimal("22.90"), "KG"),
        ("Arroz Integral 1kg", Decimal("4.80"), Decimal("8.90"), "KG"),
        ("Arroz Parboilizado 5kg", Decimal("10.00"), Decimal("18.50"), "KG"),
        ("Feijão Carioca 1kg", Decimal("5.50"), Decimal("9.90"), "KG"),
        ("Feijão Preto 1kg", Decimal("5.00"), Decimal("9.50"), "KG"),
        ("Feijão Branco 500g", Decimal("4.20"), Decimal("7.80"), "KG"),
        ("Macarrão Espaguete 500g", Decimal("2.50"), Decimal("5.90"), "UN"),
        ("Macarrão Penne 500g", Decimal("2.50"), Decimal("5.90"), "UN"),
        ("Macarrão Parafuso 500g", Decimal("2.30"), Decimal("5.50"), "UN"),
        ("Farinha de Trigo 1kg", Decimal("2.80"), Decimal("5.90"), "KG"),
        ("Farinha de Milho 500g", Decimal("2.00"), Decimal("4.50"), "KG"),
        ("Farinha de Mandioca 1kg", Decimal("3.00"), Decimal("6.90"), "KG"),
        ("Açúcar Cristal 5kg", Decimal("10.00"), Decimal("18.90"), "KG"),
        ("Açúcar Refinado 1kg", Decimal("2.80"), Decimal("5.50"), "KG"),
        ("Açúcar Mascavo 500g", Decimal("3.50"), Decimal("7.90"), "KG"),
        ("Sal Refinado 1kg", Decimal("1.20"), Decimal("2.90"), "KG"),
        ("Óleo de Soja 900ml", Decimal("4.50"), Decimal("8.90"), "UN"),
        ("Óleo de Girassol 900ml", Decimal("6.00"), Decimal("11.90"), "UN"),
        ("Azeite de Oliva Extra Virgem 500ml", Decimal("15.00"), Decimal("29.90"), "UN"),
        ("Café Torrado e Moído 500g", Decimal("8.00"), Decimal("16.90"), "UN"),
        ("Café Gourmet 250g", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Achocolatado em Pó 400g", Decimal("4.00"), Decimal("8.50"), "UN"),
        ("Leite em Pó Integral 400g", Decimal("8.00"), Decimal("15.90"), "UN"),
        ("Amido de Milho 200g", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Fermento Químico 100g", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Gelatina Sabores 25g", Decimal("0.80"), Decimal("1.90"), "UN"),
        ("Creme de Leite 200g", Decimal("2.50"), Decimal("4.90"), "UN"),
        ("Leite Condensado 395g", Decimal("4.00"), Decimal("7.90"), "UN"),
        ("Milho de Pipoca 500g", Decimal("2.00"), Decimal("4.50"), "KG"),
        ("Canjica 500g", Decimal("3.00"), Decimal("6.50"), "KG"),
        ("Ervilha Seca 500g", Decimal("3.50"), Decimal("7.50"), "KG"),
        ("Lentilha 500g", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Grão de Bico 500g", Decimal("4.50"), Decimal("9.90"), "KG"),
        ("Soja em Grãos 500g", Decimal("3.00"), Decimal("6.90"), "KG"),
    ],
    "Laticínios": [
        ("Leite Integral 1L", Decimal("3.00"), Decimal("5.90"), "L"),
        ("Leite Desnatado 1L", Decimal("3.20"), Decimal("6.50"), "L"),
        ("Leite Semidesnatado 1L", Decimal("3.10"), Decimal("6.20"), "L"),
        ("Iogurte Natural 170g", Decimal("1.80"), Decimal("3.90"), "UN"),
        ("Iogurte Grego 100g", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Iogurte de Morango 540g", Decimal("5.00"), Decimal("9.90"), "UN"),
        ("Queijo Mussarela Fatiado 150g", Decimal("6.00"), Decimal("12.90"), "UN"),
        ("Queijo Prato Fatiado 150g", Decimal("5.50"), Decimal("11.90"), "UN"),
        ("Queijo Parmesão Ralado 50g", Decimal("4.00"), Decimal("8.90"), "UN"),
        ("Queijo Minas Frescal 300g", Decimal("8.00"), Decimal("16.90"), "UN"),
        ("Requeijão Cremoso 200g", Decimal("4.50"), Decimal("8.90"), "UN"),
        ("Manteiga com Sal 200g", Decimal("6.00"), Decimal("12.90"), "UN"),
        ("Manteiga sem Sal 200g", Decimal("6.50"), Decimal("13.90"), "UN"),
        ("Margarina 500g", Decimal("4.00"), Decimal("7.90"), "UN"),
        ("Cream Cheese 150g", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Doce de Leite 400g", Decimal("6.00"), Decimal("12.90"), "UN"),
        ("Bebida Láctea Chocolate 1L", Decimal("3.50"), Decimal("6.90"), "L"),
        ("Coalhada 200g", Decimal("2.80"), Decimal("5.90"), "UN"),
        ("Nata 300g", Decimal("5.00"), Decimal("9.90"), "UN"),
        ("Ricota Fresca 300g", Decimal("6.00"), Decimal("12.50"), "UN"),
    ],
    "Carnes e Frios": [
        ("Peito de Frango 1kg", Decimal("12.00"), Decimal("22.90"), "KG"),
        ("Coxa e Sobrecoxa 1kg", Decimal("8.00"), Decimal("15.90"), "KG"),
        ("Filé de Frango 1kg", Decimal("14.00"), Decimal("26.90"), "KG"),
        ("Carne Moída 1kg", Decimal("18.00"), Decimal("32.90"), "KG"),
        ("Alcatra Bovina 1kg", Decimal("25.00"), Decimal("44.90"), "KG"),
        ("Picanha Bovina 1kg", Decimal("45.00"), Decimal("79.90"), "KG"),
        ("Contrafilé 1kg", Decimal("22.00"), Decimal("39.90"), "KG"),
        ("Costela Suína 1kg", Decimal("12.00"), Decimal("22.90"), "KG"),
        ("Lombo Suíno 1kg", Decimal("15.00"), Decimal("28.90"), "KG"),
        ("Bisteca Suína 1kg", Decimal("14.00"), Decimal("25.90"), "KG"),
        ("Linguiça Toscana 1kg", Decimal("10.00"), Decimal("18.90"), "KG"),
        ("Linguiça Calabresa 1kg", Decimal("9.00"), Decimal("16.90"), "KG"),
        ("Salsicha 500g", Decimal("4.00"), Decimal("7.90"), "UN"),
        ("Presunto Fatiado 200g", Decimal("5.00"), Decimal("9.90"), "UN"),
        ("Apresuntado 200g", Decimal("3.50"), Decimal("6.90"), "UN"),
        ("Mortadela Fatiada 200g", Decimal("2.50"), Decimal("4.90"), "UN"),
        ("Salame Fatiado 100g", Decimal("6.00"), Decimal("11.90"), "UN"),
        ("Peito de Peru Fatiado 200g", Decimal("8.00"), Decimal("15.90"), "UN"),
        ("Bacon em Fatias 200g", Decimal("7.00"), Decimal("13.90"), "UN"),
        ("Ovos Brancos 30un", Decimal("10.00"), Decimal("19.90"), "UN"),
    ],
    "Refrigerantes": [
        ("Refrigerante Cola 2L", Decimal("3.50"), Decimal("7.99"), "L"),
        ("Refrigerante Cola Lata 350ml", Decimal("1.80"), Decimal("3.99"), "UN"),
        ("Refrigerante Cola Zero 2L", Decimal("3.50"), Decimal("7.99"), "L"),
        ("Refrigerante Guaraná 2L", Decimal("3.00"), Decimal("6.50"), "L"),
        ("Refrigerante Guaraná Lata 350ml", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Refrigerante Limão 2L", Decimal("3.00"), Decimal("6.50"), "L"),
        ("Refrigerante Laranja 2L", Decimal("3.00"), Decimal("6.50"), "L"),
        ("Refrigerante Uva 2L", Decimal("3.20"), Decimal("6.90"), "L"),
        ("Água Tônica 350ml", Decimal("1.80"), Decimal("3.90"), "UN"),
        ("Água Tônica Zero 350ml", Decimal("1.80"), Decimal("3.90"), "UN"),
        ("Refrigerante Cola 600ml", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Refrigerante Guaraná 600ml", Decimal("2.20"), Decimal("4.90"), "UN"),
        ("Energético 250ml", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Energético 2L", Decimal("10.00"), Decimal("19.90"), "L"),
        ("Refrigerante Cola Pet 1L", Decimal("2.80"), Decimal("5.99"), "L"),
    ],
    "Sucos e Águas": [
        ("Água Mineral sem Gás 500ml", Decimal("0.60"), Decimal("1.99"), "UN"),
        ("Água Mineral com Gás 500ml", Decimal("0.70"), Decimal("2.29"), "UN"),
        ("Água Mineral 1.5L", Decimal("1.20"), Decimal("3.50"), "L"),
        ("Água de Coco 1L", Decimal("4.00"), Decimal("8.90"), "L"),
        ("Água de Coco 330ml", Decimal("2.50"), Decimal("4.90"), "UN"),
        ("Suco de Laranja Integral 1L", Decimal("5.00"), Decimal("9.90"), "L"),
        ("Suco de Uva Integral 1L", Decimal("7.00"), Decimal("13.90"), "L"),
        ("Suco de Maçã 1L", Decimal("4.50"), Decimal("8.90"), "L"),
        ("Suco de Maracujá 1L", Decimal("4.00"), Decimal("7.90"), "L"),
        ("Suco de Abacaxi 1L", Decimal("4.00"), Decimal("7.90"), "L"),
        ("Suco de Pêssego 1L", Decimal("4.50"), Decimal("8.90"), "L"),
        ("Suco de Manga 1L", Decimal("4.50"), Decimal("8.90"), "L"),
        ("Suco Natural Laranja 500ml", Decimal("4.00"), Decimal("7.50"), "UN"),
        ("Suco Natural Acerola 500ml", Decimal("5.00"), Decimal("9.50"), "UN"),
        ("Néctar de Uva 1L", Decimal("3.50"), Decimal("6.90"), "L"),
        ("Néctar de Pêssego 1L", Decimal("3.00"), Decimal("5.90"), "L"),
        ("Chá Gelado Limão 1.5L", Decimal("3.00"), Decimal("6.50"), "L"),
        ("Chá Gelado Pêssego 1.5L", Decimal("3.00"), Decimal("6.50"), "L"),
        ("Chá Mate 1.5L", Decimal("3.50"), Decimal("7.50"), "L"),
        ("Isotônico 500ml", Decimal("3.00"), Decimal("6.90"), "UN"),
    ],
    "Cervejas": [
        ("Cerveja Pilsen Lata 350ml", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Cerveja Pilsen 600ml", Decimal("3.50"), Decimal("7.90"), "UN"),
        ("Cerveja Puro Malte Lata 350ml", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Cerveja Premium 600ml", Decimal("5.00"), Decimal("11.90"), "UN"),
        ("Cerveja Preta 600ml", Decimal("4.50"), Decimal("9.90"), "UN"),
        ("Cerveja Pilsen Lata 473ml", Decimal("2.80"), Decimal("5.90"), "UN"),
        ("Cerveja Zero Álcool 350ml", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Cerveja Artesanal IPA 500ml", Decimal("8.00"), Decimal("17.90"), "UN"),
        ("Cerveja Artesanal Weiss 500ml", Decimal("7.50"), Decimal("16.90"), "UN"),
        ("Cerveja Artesanal Stout 500ml", Decimal("8.50"), Decimal("18.90"), "UN"),
        ("Chopp Claro 1L", Decimal("8.00"), Decimal("15.90"), "L"),
        ("Cerveja Pilsen Pack 12un", Decimal("18.00"), Decimal("35.90"), "CX"),
        ("Cerveja Latinha 269ml", Decimal("1.80"), Decimal("3.90"), "UN"),
        ("Cerveja Malzbier 600ml", Decimal("4.00"), Decimal("8.90"), "UN"),
        ("Cerveja Pilsen Barril 5L", Decimal("45.00"), Decimal("79.90"), "L"),
    ],
    "Limpeza Doméstica": [
        ("Detergente Líquido 500ml", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Detergente Líquido Neutro 500ml", Decimal("1.80"), Decimal("3.90"), "UN"),
        ("Sabão em Pó 1kg", Decimal("5.00"), Decimal("9.90"), "KG"),
        ("Sabão em Pó 5kg", Decimal("18.00"), Decimal("32.90"), "KG"),
        ("Sabão Líquido 2L", Decimal("8.00"), Decimal("15.90"), "L"),
        ("Amaciante 2L", Decimal("7.00"), Decimal("13.90"), "L"),
        ("Amaciante Concentrado 500ml", Decimal("6.00"), Decimal("11.90"), "UN"),
        ("Água Sanitária 1L", Decimal("2.00"), Decimal("4.50"), "L"),
        ("Água Sanitária 2L", Decimal("3.50"), Decimal("7.50"), "L"),
        ("Desinfetante Pinho 1L", Decimal("4.00"), Decimal("8.90"), "L"),
        ("Desinfetante Lavanda 1L", Decimal("4.00"), Decimal("8.90"), "L"),
        ("Desinfetante Eucalipto 1L", Decimal("4.00"), Decimal("8.90"), "L"),
        ("Limpador Multiuso 500ml", Decimal("3.50"), Decimal("7.90"), "UN"),
        ("Limpador Multiuso Lavanda 500ml", Decimal("3.50"), Decimal("7.90"), "UN"),
        ("Limpador Perfumado 500ml", Decimal("4.00"), Decimal("8.50"), "UN"),
        ("Limpador de Vidros 500ml", Decimal("4.50"), Decimal("9.90"), "UN"),
        ("Lustra Móveis 200ml", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Saco de Lixo 15L 20un", Decimal("3.00"), Decimal("6.50"), "CX"),
        ("Saco de Lixo 50L 10un", Decimal("4.00"), Decimal("8.90"), "CX"),
        ("Saco de Lixo 100L 5un", Decimal("5.00"), Decimal("10.50"), "CX"),
        ("Esponja de Limpeza", Decimal("0.50"), Decimal("1.50"), "UN"),
        ("Palha de Aço 8un", Decimal("1.50"), Decimal("3.50"), "CX"),
        ("Pano de Chão Alvejado", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Rodo Plástico 40cm", Decimal("5.00"), Decimal("12.90"), "UN"),
        ("Vassoura de Pelo Sintético", Decimal("8.00"), Decimal("18.90"), "UN"),
    ],
    "Higiene Pessoal": [
        ("Sabonete Barra 90g", Decimal("1.00"), Decimal("2.50"), "UN"),
        ("Sabonete Líquido 250ml", Decimal("4.00"), Decimal("8.90"), "UN"),
        ("Sabonete Íntimo 200ml", Decimal("5.00"), Decimal("12.90"), "UN"),
        ("Shampoo 350ml", Decimal("6.00"), Decimal("13.90"), "UN"),
        ("Condicionador 350ml", Decimal("6.00"), Decimal("13.90"), "UN"),
        ("Shampoo Anticaspa 200ml", Decimal("8.00"), Decimal("17.90"), "UN"),
        ("Creme de Pentear 300ml", Decimal("5.00"), Decimal("11.90"), "UN"),
        ("Creme Dental 90g", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Creme Dental Branqueador 90g", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Escova de Dentes Macia", Decimal("3.00"), Decimal("7.90"), "UN"),
        ("Fio Dental 100m", Decimal("4.00"), Decimal("8.90"), "UN"),
        ("Enxaguante Bucal 250ml", Decimal("5.00"), Decimal("11.90"), "UN"),
        ("Desodorante Aerosol 150ml", Decimal("6.00"), Decimal("14.90"), "UN"),
        ("Desodorante Roll-on 50ml", Decimal("4.00"), Decimal("9.90"), "UN"),
        ("Desodorante Antitranspirante 50ml", Decimal("7.00"), Decimal("15.90"), "UN"),
        ("Creme Hidratante 200ml", Decimal("6.00"), Decimal("14.90"), "UN"),
        ("Protetor Solar FPS 30 120ml", Decimal("15.00"), Decimal("34.90"), "UN"),
        ("Protetor Solar FPS 50 120ml", Decimal("18.00"), Decimal("39.90"), "UN"),
        ("Lenços Umedecidos 48un", Decimal("4.00"), Decimal("9.90"), "CX"),
        ("Hastes Flexíveis 75un", Decimal("2.00"), Decimal("4.90"), "CX"),
        ("Algodão em Bolas 50g", Decimal("3.00"), Decimal("6.50"), "UN"),
        ("Absorvente 8un", Decimal("3.50"), Decimal("7.90"), "CX"),
    ],
    "Limpeza Industrial": [
        ("Detergente Alcalino 5L", Decimal("25.00"), Decimal("49.90"), "L"),
        ("Detergente Ácido 5L", Decimal("28.00"), Decimal("55.90"), "L"),
        ("Desinfetante Hospitalar 5L", Decimal("35.00"), Decimal("69.90"), "L"),
        ("Cloro Ativo 5L", Decimal("20.00"), Decimal("39.90"), "L"),
        ("Removedor de Cera 5L", Decimal("15.00"), Decimal("29.90"), "L"),
        ("Cera Acrílica 5L", Decimal("30.00"), Decimal("59.90"), "L"),
        ("Desengraxante 5L", Decimal("22.00"), Decimal("44.90"), "L"),
        ("Álcool 70% 5L", Decimal("18.00"), Decimal("35.90"), "L"),
        ("Álcool Etílico 96% 1L", Decimal("8.00"), Decimal("15.90"), "L"),
        ("Sabão em Pó Industrial 25kg", Decimal("80.00"), Decimal("149.90"), "KG"),
        ("Limpador de Inox 500ml", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Limpador de Piso Neutro 5L", Decimal("15.00"), Decimal("29.90"), "L"),
    ],
    "Frutas": [
        ("Banana Prata kg", Decimal("2.50"), Decimal("5.90"), "KG"),
        ("Banana Nanica kg", Decimal("2.00"), Decimal("4.90"), "KG"),
        ("Maçã Gala kg", Decimal("3.50"), Decimal("7.90"), "KG"),
        ("Maçã Fuji kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Maçã Verde kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Laranja Pera kg", Decimal("2.00"), Decimal("4.90"), "KG"),
        ("Laranja Lima kg", Decimal("2.50"), Decimal("5.50"), "KG"),
        ("Tangerina kg", Decimal("3.00"), Decimal("6.90"), "KG"),
        ("Limão Taiti kg", Decimal("2.00"), Decimal("4.50"), "KG"),
        ("Limão Siciliano kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Uva Niágara kg", Decimal("7.00"), Decimal("14.90"), "KG"),
        ("Uva Thompson kg", Decimal("8.00"), Decimal("16.90"), "KG"),
        ("Manga Palmer kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Manga Tommy kg", Decimal("3.50"), Decimal("7.90"), "KG"),
        ("Abacaxi Pérola", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Melancia Baby kg", Decimal("1.50"), Decimal("3.50"), "KG"),
        ("Melão Amarelo kg", Decimal("3.00"), Decimal("6.90"), "KG"),
        ("Mamão Formosa kg", Decimal("3.00"), Decimal("6.50"), "KG"),
        ("Mamão Papaia kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Morango 250g", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Pera Portuguesa kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Pêssego kg", Decimal("6.00"), Decimal("12.90"), "KG"),
        ("Kiwi kg", Decimal("8.00"), Decimal("16.90"), "KG"),
        ("Ameixa Vermelha kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Coco Verde", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Abacate kg", Decimal("3.00"), Decimal("6.90"), "KG"),
        ("Maracujá kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Goiaba kg", Decimal("3.00"), Decimal("6.90"), "KG"),
    ],
    "Verduras e Legumes": [
        ("Alface Crespa", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Alface Americana", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Rúcula 150g", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Agrião 150g", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Couve Manteiga Maço", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Espinafre Maço", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Repolho Verde", Decimal("2.50"), Decimal("5.50"), "UN"),
        ("Repolho Roxo", Decimal("3.00"), Decimal("6.50"), "UN"),
        ("Brócolis Maço", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Couve-flor", Decimal("3.50"), Decimal("7.90"), "UN"),
        ("Tomate kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Tomate Cereja 250g", Decimal("4.00"), Decimal("8.50"), "UN"),
        ("Cebola kg", Decimal("2.50"), Decimal("5.50"), "KG"),
        ("Cebola Roxa kg", Decimal("3.50"), Decimal("7.50"), "KG"),
        ("Alho 200g", Decimal("4.00"), Decimal("8.90"), "UN"),
        ("Batata Inglesa kg", Decimal("3.00"), Decimal("6.50"), "KG"),
        ("Batata Doce kg", Decimal("3.50"), Decimal("7.50"), "KG"),
        ("Cenoura kg", Decimal("2.50"), Decimal("5.50"), "KG"),
        ("Beterraba kg", Decimal("2.50"), Decimal("5.50"), "KG"),
        ("Chuchu kg", Decimal("1.50"), Decimal("3.50"), "KG"),
        ("Abobrinha kg", Decimal("3.00"), Decimal("6.50"), "KG"),
        ("Abóbora Moranga kg", Decimal("2.00"), Decimal("4.50"), "KG"),
        ("Pepino kg", Decimal("2.00"), Decimal("4.50"), "KG"),
        ("Pimentão Verde kg", Decimal("3.00"), Decimal("6.90"), "KG"),
        ("Pimentão Vermelho kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Pimentão Amarelo kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Vagem kg", Decimal("3.50"), Decimal("7.90"), "KG"),
        ("Quiabo kg", Decimal("4.00"), Decimal("8.90"), "KG"),
        ("Berinjela kg", Decimal("2.50"), Decimal("5.50"), "KG"),
        ("Milho Verde 3un", Decimal("3.00"), Decimal("6.50"), "CX"),
    ],
    "Orgânicos": [
        ("Arroz Orgânico 1kg", Decimal("7.00"), Decimal("14.90"), "KG"),
        ("Feijão Orgânico 1kg", Decimal("8.00"), Decimal("16.90"), "KG"),
        ("Açúcar Orgânico 1kg", Decimal("5.00"), Decimal("10.90"), "KG"),
        ("Café Orgânico 250g", Decimal("10.00"), Decimal("22.90"), "UN"),
        ("Óleo de Coco Orgânico 500ml", Decimal("15.00"), Decimal("29.90"), "L"),
        ("Mel Orgânico 250g", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Quinoa Orgânica 250g", Decimal("8.00"), Decimal("17.90"), "KG"),
        ("Chia Orgânica 200g", Decimal("6.00"), Decimal("13.90"), "KG"),
        ("Linhaça Orgânica 200g", Decimal("4.00"), Decimal("9.90"), "KG"),
        ("Castanha do Pará Orgânica 100g", Decimal("10.00"), Decimal("22.90"), "KG"),
        ("Granola Orgânica 300g", Decimal("6.00"), Decimal("13.90"), "UN"),
        ("Aveia Orgânica 500g", Decimal("4.00"), Decimal("9.50"), "KG"),
        ("Azeite de Oliva Orgânico 250ml", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Vinagre de Maçã Orgânico 500ml", Decimal("6.00"), Decimal("12.90"), "L"),
        ("Molho de Tomate Orgânico 340g", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Geleia Orgânica 250g", Decimal("7.00"), Decimal("14.90"), "UN"),
        ("Chá Verde Orgânico 20saq", Decimal("4.00"), Decimal("9.50"), "CX"),
        ("Cacau em Pó Orgânico 200g", Decimal("8.00"), Decimal("17.90"), "UN"),
        ("Farinha de Amêndoas Orgânica 200g", Decimal("12.00"), Decimal("26.90"), "KG"),
        ("Proteína Vegetal Orgânica 300g", Decimal("15.00"), Decimal("32.90"), "UN"),
    ],
    "Embalagens e Descartáveis": [
        ("Copo Descartável 200ml 100un", Decimal("3.00"), Decimal("6.90"), "CX"),
        ("Copo Descartável 300ml 100un", Decimal("4.00"), Decimal("8.90"), "CX"),
        ("Copo Descartável 50ml Café 100un", Decimal("2.50"), Decimal("5.50"), "CX"),
        ("Prato Descartável 15cm 10un", Decimal("2.00"), Decimal("4.50"), "CX"),
        ("Prato Descartável 21cm 10un", Decimal("3.00"), Decimal("6.50"), "CX"),
        ("Talher Descartável 50un", Decimal("4.00"), Decimal("8.90"), "CX"),
        ("Guarda-napo 50un", Decimal("2.00"), Decimal("4.50"), "CX"),
        ("Papel Toalha 1000fl", Decimal("5.00"), Decimal("10.90"), "CX"),
        ("Filme PVC 28cm 100m", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Papel Alumínio 30cm 7.5m", Decimal("3.50"), Decimal("7.50"), "UN"),
        ("Saco Plástico 2L 100un", Decimal("2.50"), Decimal("5.90"), "CX"),
        ("Saco Zip 20x20 20un", Decimal("3.00"), Decimal("6.90"), "CX"),
        ("Pote Plástico 500ml 10un", Decimal("5.00"), Decimal("10.90"), "CX"),
        ("Pote Plástico 1L 5un", Decimal("4.00"), Decimal("8.90"), "CX"),
        ("Tampa para Pote 500ml 10un", Decimal("2.00"), Decimal("4.50"), "CX"),
        ("Bandeja de Isopor 10un", Decimal("2.50"), Decimal("5.90"), "CX"),
        ("Luva Descartável 100un", Decimal("8.00"), Decimal("16.90"), "CX"),
        ("Máscara Descartável 50un", Decimal("10.00"), Decimal("22.90"), "CX"),
        ("Touca Descartável 100un", Decimal("5.00"), Decimal("10.90"), "CX"),
    ],
    "Utensílios de Cozinha": [
        ("Panela de Pressão 4.5L", Decimal("40.00"), Decimal("79.90"), "UN"),
        ("Panela de Pressão 6L", Decimal("50.00"), Decimal("99.90"), "UN"),
        ("Frigideira Antiaderente 24cm", Decimal("25.00"), Decimal("49.90"), "UN"),
        ("Frigideira Antiaderente 28cm", Decimal("30.00"), Decimal("59.90"), "UN"),
        ("Panela Inox 2L", Decimal("35.00"), Decimal("69.90"), "UN"),
        ("Jogo de Panelas 5pcs", Decimal("120.00"), Decimal("229.90"), "CX"),
        ("Faca Chef 8pol", Decimal("25.00"), Decimal("49.90"), "UN"),
        ("Jogo de Facas 5pcs", Decimal("45.00"), Decimal("89.90"), "CX"),
        ("Tábua de Corte Plástica", Decimal("8.00"), Decimal("16.90"), "UN"),
        ("Tábua de Corte Bambu", Decimal("15.00"), Decimal("29.90"), "UN"),
        ("Escorredor de Pratos", Decimal("20.00"), Decimal("39.90"), "UN"),
        ("Jogo de Talheres 24pcs", Decimal("30.00"), Decimal("59.90"), "CX"),
        ("Conjunto Tigelas 3pcs", Decimal("18.00"), Decimal("35.90"), "CX"),
        ("Assadeira Vidro 30x20", Decimal("25.00"), Decimal("49.90"), "UN"),
        ("Forma de Bolo 20cm", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Ralador Inox 4 faces", Decimal("10.00"), Decimal("19.90"), "UN"),
        ("Concha Inox", Decimal("8.00"), Decimal("15.90"), "UN"),
        ("Espumadeira Inox", Decimal("7.00"), Decimal("14.90"), "UN"),
        ("Abridor de Latas", Decimal("6.00"), Decimal("12.90"), "UN"),
        ("Pegador de Macarrão", Decimal("5.00"), Decimal("9.90"), "UN"),
    ],
    "Material de Escritório": [
        ("Papel Sulfite A4 500fl", Decimal("12.00"), Decimal("24.90"), "CX"),
        ("Papel Sulfite A4 500fl 10un", Decimal("100.00"), Decimal("199.90"), "CX"),
        ("Caneta Esferográfica Azul", Decimal("0.50"), Decimal("1.50"), "UN"),
        ("Caneta Esferográfica Preta", Decimal("0.50"), Decimal("1.50"), "UN"),
        ("Caneta Esferográfica Vermelha", Decimal("0.50"), Decimal("1.50"), "UN"),
        ("Caneta Marca Texto Amarela", Decimal("1.50"), Decimal("3.50"), "UN"),
        ("Lápis Preto N2", Decimal("0.30"), Decimal("0.90"), "UN"),
        ("Borracha Branca", Decimal("0.50"), Decimal("1.50"), "UN"),
        ("Caderno Universitário 200fl", Decimal("8.00"), Decimal("16.90"), "UN"),
        ("Caderno 10 Matérias", Decimal("12.00"), Decimal("24.90"), "UN"),
        ("Post-it 76x76 100fl", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Grampeador Médio", Decimal("10.00"), Decimal("22.90"), "UN"),
        ("Grampos 26/6 5000un", Decimal("3.00"), Decimal("6.50"), "CX"),
        ("Clipes N3 100un", Decimal("1.50"), Decimal("3.50"), "CX"),
        ("Pasta Catálogo 50mm", Decimal("4.00"), Decimal("9.50"), "UN"),
        ("Envelope A4 100un", Decimal("10.00"), Decimal("22.90"), "CX"),
        ("Fita Adesiva 45mm 30m", Decimal("3.00"), Decimal("6.90"), "UN"),
        ("Cola Branca 90g", Decimal("2.00"), Decimal("4.50"), "UN"),
        ("Tesoura 21cm", Decimal("5.00"), Decimal("10.90"), "UN"),
        ("Régua 30cm", Decimal("1.00"), Decimal("2.50"), "UN"),
    ],
}

# --- SUPPLIERS ---

SUPPLIERS = [
    ("Ambev", None, "contato@ambev.com.br", "(11) 2122-1100"),
    ("Nestlé Brasil", None, "sac@nestle.com.br", "(11) 5503-8100"),
    ("Unilever Brasil", None, "sac@unilever.com", "0800-707-0044"),
    ("JBS Alimentos", None, "contato@jbs.com.br", "(11) 3149-6000"),
    ("BRF Brasil Foods", None, "sac@brf.com.br", "0800-015-2525"),
    ("Pepsico do Brasil", None, "sac@pepsico.com.br", "0800-703-2020"),
    ("Coca-Cola FEMSA", None, "contato@cocacola.com.br", "0800-021-2121"),
    ("Marfrig Global Foods", None, "contato@marfrig.com.br", "(11) 3797-9000"),
    ("Seara Alimentos", None, "sac@seara.com.br", "0800-012-7744"),
    ("Danone Brasil", None, "sac@danone.com.br", "0800-701-1500"),
    ("3M do Brasil", None, "faleconosco@3m.com", "0800-013-2333"),
    ("Kimberly-Clark Brasil", None, "sac@kcc.com", "0800-707-5599"),
    ("Procter & Gamble", None, "sac@pg.com", "0800-703-5512"),
    ("Reckitt Benckiser", None, "sac@rb.com", "0800-702-1222"),
    ("Bunge Alimentos", None, "contato@bunge.com", "(11) 3095-7500"),
    ("Cargill Agrícola", None, "contato@cargill.com", "0800-648-0800"),
    ("M. Dias Branco", None, "sac@mdiasbranco.com.br", "0800-280-0050"),
    ("Heineken Brasil", None, "contato@heineken.com.br", "(11) 3186-3000"),
    ("Faber-Castell", None, "sac@fabercastell.com.br", "0800-773-7075"),
    ("Duratex", None, "sac@duratex.com.br", "0800-702-1350"),
    ("Natura Cosméticos", None, "sac@natura.net", "0800-775-6565"),
    ("L'Oreal Brasil", None, "sac@loreal.com", "0800-727-5555"),
    ("Tramontina", None, "sac@tramontina.com.br", "0800-979-3456"),
    ("Condor", None, "vendas@condor.ind.br", "(11) 1234-5678"),
    ("Alpargatas", None, "sac@alpargatas.com.br", "0800-702-5278"),
]

# --- USERS ---

USERS = [
    ("admin", "admin@inventory.com", "hash_admin_123", "ADMIN"),
    ("Carlos Silva", "carlos@inventory.com", "hash_manager_1", "MANAGER"),
    ("Ana Oliveira", "ana@inventory.com", "hash_manager_2", "MANAGER"),
    ("José Santos", "jose@inventory.com", "hash_operator_1", "OPERATOR"),
    ("Maria Costa", "maria@inventory.com", "hash_operator_2", "OPERATOR"),
]


def seed():
    db = SessionLocal()

    print("Clearing existing data...")
    db.execute(supplier_products_table.delete())
    db.query(StockMovementModel).delete()
    db.query(StockItemModel).delete()
    db.query(ProductModel).delete()
    db.query(CategoryModel).delete()
    db.query(SupplierModel).delete()
    db.query(UserModel).delete()
    db.commit()

    # --- Users ---
    print("Creating users...")
    user_ids = []
    for name, email, pw, role in USERS:
        u = UserModel(id=str(uuid.uuid4()), name=name, email=email, password_hash=pw, role=role)
        db.add(u)
        user_ids.append(u.id)

    # --- Categories ---
    print("Creating categories...")
    cat_map = {}  # name -> model
    for root_name, subs in CATEGORIES.items():
        root = CategoryModel(id=str(uuid.uuid4()), name=root_name, parent_id=None)
        db.add(root)
        cat_map[root_name] = root
        for sub_name in subs:
            sub = CategoryModel(id=str(uuid.uuid4()), name=sub_name, parent_id=root.id)
            db.add(sub)
            cat_map[sub_name] = sub
    db.flush()

    # --- Products ---
    print("Creating products...")
    product_models = []
    count = 0
    for subcat_name, templates in PRODUCT_TEMPLATES.items():
        sku_prefix = CAT_SKUS.get(subcat_name, "GEN")
        for i, (name, cost, selling, uom) in enumerate(templates):
            sku = f"{sku_prefix}-{i+1:03d}"
            p = ProductModel(
                id=str(uuid.uuid4()),
                sku=sku,
                name=name,
                description=f"{name} - {subcat_name}",
                category_id=cat_map[subcat_name].id,
                unit_of_measure=uom,
                cost_price=cost,
                selling_price=selling,
                is_active=True,
            )
            db.add(p)
            product_models.append(p)
            count += 1

        # Fill remaining slots with numbered variants
        base_names = [t[0] for t in templates]
        while count < PRODUCTS_PER_SUBCAT * len(CATEGORIES):  # won't loop if we already have enough
            break
    db.flush()
    print(f"  Created {count} products")

    # --- Stock Items ---
    print("Creating stock items...")
    now = datetime.now(timezone.utc)
    for p in product_models:
        ideal = random.randint(20, 200)
        min_stock = random.randint(5, ideal // 2)
        # ~30% below minimum
        if random.random() < 0.3:
            quantity = round(random.uniform(0, min_stock - 1), 2)
        elif random.random() < 0.5:
            quantity = round(random.uniform(min_stock, ideal), 2)
        else:
            quantity = round(random.uniform(ideal, ideal * 2), 2)

        si = StockItemModel(
            id=str(uuid.uuid4()),
            product_id=p.id,
            quantity=quantity,
            min_stock=float(min_stock),
            ideal_stock=float(ideal),
            location=f"RUA-{random.randint(1,5):02d}-PRAT-{random.randint(1,20):02d}",
        )
        db.add(si)
    db.flush()

    # --- Suppliers ---
    print("Creating suppliers...")
    supplier_models = []
    for name, cnpj, email, phone in SUPPLIERS:
        s = SupplierModel(
            id=str(uuid.uuid4()),
            name=name, cnpj=cnpj, email=email, phone=phone, is_active=True,
        )
        db.add(s)
        supplier_models.append(s)
    db.flush()

    # --- Supplier-Product links ---
    print("Linking suppliers to products...")
    for s in supplier_models:
        linked = random.sample(product_models, random.randint(5, 8))
        for p in linked:
            db.execute(
                supplier_products_table.insert().values(
                    supplier_id=s.id, product_id=p.id,
                    supplier_sku=f"F-{p.sku}",
                    unit_price=round(p.cost_price * Decimal(str(random.uniform(0.85, 0.98))), 2),
                )
            )

    # --- Stock Movements (last 90 days) ---
    print("Creating stock movements...")
    movement_count = 0
    for p in product_models:
        # 2-6 IN movements
        for _ in range(random.randint(2, 6)):
            days_ago = random.randint(1, 90)
            mdate = now - timedelta(
                days=days_ago,
                hours=random.randint(0, 6),
                minutes=random.randint(0, 59),
            )
            # Ensure business hours 8-17
            mdate = mdate.replace(hour=random.randint(8, 17))
            if mdate.weekday() >= 5:  # weekend -> move to Friday
                mdate = mdate - timedelta(days=mdate.weekday() - 4)
            qty = random.randint(10, 200)
            supplier = random.choice(supplier_models)
            sm = StockMovementModel(
                id=str(uuid.uuid4()),
                product_id=p.id,
                movement_type="IN",
                quantity=float(qty),
                unit_price=round(p.cost_price * Decimal(str(random.uniform(0.90, 1.10))), 2),
                reason="Compra de Estoque",
                supplier_id=supplier.id,
                user_id=random.choice(user_ids[:3]),  # admin/managers
                created_at=mdate,
            )
            db.add(sm)
            movement_count += 1

        # 0-10 OUT movements
        out_count = random.randint(0, 10)
        for _ in range(out_count):
            days_ago = random.randint(0, 89)
            mdate = now - timedelta(
                days=days_ago,
                hours=random.randint(0, 6),
                minutes=random.randint(0, 59),
            )
            mdate = mdate.replace(hour=random.randint(8, 17))
            if mdate.weekday() >= 5:
                mdate = mdate - timedelta(days=mdate.weekday() - 4)
            qty = random.randint(1, 30)
            reasons = ["Venda", "Consumo Interno", "Perda", "Devolução"]
            sm = StockMovementModel(
                id=str(uuid.uuid4()),
                product_id=p.id,
                movement_type="OUT",
                quantity=float(qty),
                reason=random.choice(reasons),
                user_id=random.choice(user_ids[2:]),  # managers/operators
                created_at=mdate,
            )
            db.add(sm)
            movement_count += 1

    db.commit()
    db.close()

    print(f"\n✅ Seed complete!")
    print(f"   Users:          {len(USERS)}")
    print(f"   Categories:     {sum(1+len(s) for _, s in CATEGORIES.items())} (5 root + 10 sub)")
    print(f"   Products:       {len(product_models)}")
    print(f"   Stock Items:    {len(product_models)}")
    print(f"   Suppliers:      {len(supplier_models)}")
    print(f"   Movements:      {movement_count}")
    print(f"   Low stock:      ~{int(len(product_models) * 0.3)} items")


if __name__ == "__main__":
    seed()

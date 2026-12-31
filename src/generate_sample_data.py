"""Gera uma base sintética de vendas (sales.csv) com sujeiras propositais para limpeza."""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from src.config import RAW_DATA_PATH

SEED = 42

CATEGORIES = {
    "Eletrônicos": [
        ("Fone Bluetooth", 189.90),
        ("Teclado Mecânico", 349.90),
        ("Mouse Sem Fio", 129.90),
        ("Monitor 24\"", 899.00),
        ("Webcam Full HD", 259.90),
    ],
    "Casa e Cozinha": [
        ("Cafeteira Elétrica", 219.90),
        ("Liquidificador Turbo", 179.50),
        ("Jogo de Panelas", 429.00),
        ("Luminária LED", 89.90),
    ],
    "Livros": [
        ("Python para Análise de Dados", 98.50),
        ("Storytelling com Dados", 84.90),
        ("Engenharia de Dados na Prática", 112.00),
        ("SQL Descomplicado", 69.90),
    ],
    "Esporte e Lazer": [
        ("Garrafa Térmica 1L", 79.90),
        ("Tapete de Yoga", 119.90),
        ("Mochila Esportiva", 199.90),
        ("Kit Faixas Elásticas", 64.90),
    ],
    "Moda": [
        ("Camiseta Algodão", 59.90),
        ("Jaqueta Corta-Vento", 229.90),
        ("Tênis Casual", 289.90),
        ("Boné Clássico", 49.90),
    ],
}

CITIES = [
    ("São Paulo", "SP", 0.28),
    ("Rio de Janeiro", "RJ", 0.16),
    ("Belo Horizonte", "MG", 0.13),
    ("Curitiba", "PR", 0.11),
    ("Porto Alegre", "RS", 0.09),
    ("Florianópolis", "SC", 0.07),
    ("Salvador", "BA", 0.06),
    ("Recife", "PE", 0.05),
    ("Brasília", "DF", 0.05),
]

STATUS_VARIANTS = {
    "concluido": ["Concluído", "CONCLUIDO", "concluido ", "Concluido", "concluído"],
    "cancelado": ["Cancelado", "CANCELADO", "cancelado ", "Cancelado "],
    "pendente": ["Pendente", "pendente", "PENDENTE "],
}

# Sazonalidade mensal (peso relativo para 2025)
MONTH_WEIGHTS = {
    1: 0.85,
    2: 0.80,
    3: 0.95,
    4: 1.00,
    5: 1.10,
    6: 1.05,
    7: 0.95,
    8: 1.00,
    9: 1.05,
    10: 1.15,
    11: 1.45,  # Black Friday
    12: 1.35,  # Natal
}


def _weighted_choice(rng: random.Random, options: list[tuple[object, float]]) -> object:
    items = [opt[0] for opt in options]
    weights = [opt[1] for opt in options]
    return rng.choices(items, weights=weights, k=1)[0]


def generate_sales_csv(output_path: Path = RAW_DATA_PATH, num_orders: int = 480) -> Path:
    """Cria data/raw/sales.csv com dados realistas de vendas e pequenas inconsistências."""
    rng = random.Random(SEED)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 180 clientes possíveis para gerar recorrência realista
    customer_ids = [f"CLI-{i:04d}" for i in range(1, 181)]
    city_options = [((name, uf), weight) for name, uf, weight in CITIES]
    category_names = list(CATEGORIES.keys())
    category_weights = [0.30, 0.22, 0.16, 0.17, 0.15]

    month_options = [(m, w) for m, w in MONTH_WEIGHTS.items()]
    rows: list[dict[str, object]] = []

    for idx in range(1, num_orders + 1):
        month = int(_weighted_choice(rng, month_options))
        max_day = 28 if month == 2 else (30 if month in {4, 6, 9, 11} else 31)
        day = rng.randint(1, max_day)
        order_date = date(2025, month, day)

        # Alterna formato de data em ~15% dos registros para exercitar a limpeza
        if rng.random() < 0.15:
            date_str = order_date.strftime("%d/%m/%Y")
        else:
            date_str = order_date.strftime("%Y-%m-%d")

        category = rng.choices(category_names, weights=category_weights, k=1)[0]
        product, base_price = rng.choice(CATEGORIES[category])

        # Pequena variação de preço (promoções / cupons)
        price_factor = rng.choice([0.95, 1.0, 1.0, 1.0, 1.05])
        unit_price = round(base_price * price_factor, 2)
        quantity = rng.choices([1, 2, 3, 4], weights=[0.58, 0.26, 0.11, 0.05], k=1)[0]

        city, uf = _weighted_choice(rng, city_options)  # type: ignore[misc]
        # Introduz espaços extras / caixa inconsistente em ~10% dos casos
        if rng.random() < 0.10:
            city_raw = f"  {city.upper()} "
            category_raw = f"{category.lower()} "
        else:
            city_raw = city
            category_raw = category

        status_key = rng.choices(
            ["concluido", "cancelado", "pendente"],
            weights=[0.78, 0.14, 0.08],
            k=1,
        )[0]
        status_raw = rng.choice(STATUS_VARIANTS[status_key])

        rows.append(
            {
                "pedido_id": f"PED-{idx:05d}",
                "data_pedido": date_str,
                "cliente_id": rng.choice(customer_ids),
                "categoria": category_raw,
                "produto": product,
                "cidade": city_raw,
                "estado": uf,
                "quantidade": quantity,
                "preco_unitario": f"{unit_price:.2f}",
                "status": status_raw,
            }
        )

    # Adiciona 22 linhas duplicadas propositais para demonstrar deduplicação
    duplicates = [dict(row) for row in rng.sample(rows, 22)]
    all_rows = rows + duplicates
    rng.shuffle(all_rows)

    fieldnames = [
        "pedido_id",
        "data_pedido",
        "cliente_id",
        "categoria",
        "produto",
        "cidade",
        "estado",
        "quantidade",
        "preco_unitario",
        "status",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    return output_path


if __name__ == "__main__":
    path = generate_sales_csv()
    print(f"Base sintética gerada em: {path}")

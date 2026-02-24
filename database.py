from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_db():
    """Инициализация базы данных"""
    # Импортируем модели здесь, чтобы избежать циклических импортов
    from models import Product, Order

    # Создаем таблицы
    db.create_all()

    # Добавляем тестовые данные, если таблицы пустые
    if Product.query.count() == 0:
        sample_products = [
            Product(
                name="Minecraft Java Edition",
                description="Полная версия Minecraft Java Edition с доступом ко всем функциям",
                price=26.95,
                license_link="https://example.com/license/java-edition"
            ),
            Product(
                name="Minecraft Bedrock Edition",
                description="Версия Minecraft для Windows 10/11, консолей и мобильных устройств",
                price=29.99,
                license_link="https://example.com/license/bedrock-edition"
            ),
            Product(
                name="Minecraft Java + Bedrock Bundle",
                description="Комплект из обеих версий игры по специальной цене",
                price=49.99,
                license_link="https://example.com/license/bundle"
            ),
            Product(
                name="Minecraft Realm (30 дней)",
                description="Персональный многопользовательский сервер на 30 дней",
                price=7.99,
                license_link="https://example.com/license/realm-30"
            ),
            Product(
                name="Minecraft Realm (90 дней)",
                description="Персональный многопользовательский сервер на 90 дней",
                price=19.99,
                license_link="https://example.com/license/realm-90"
            ),
            Product(
                name="Minecraft Marketplace Points (1000)",
                description="Внутриигровая валюта для покупки контента в Marketplace",
                price=7.99,
                license_link="https://example.com/license/points-1000"
            ),
        ]

        for product in sample_products:
            db.session.add(product)

        db.session.commit()
"""
Система управления заказами в кафе
Порождающие паттерны: Фабрика, Строитель, Репозиторий
"""

import json
import uuid
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from enum import Enum


class Dish(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass
    
    @abstractmethod
    def get_price(self) -> float:
        pass
    
    def __str__(self) -> str:
        return f"{self.get_name()} - {self.get_price():.2f} руб."


class Pizza(Dish):
    def __init__(self, name: str = "Маргарита", size: str = "30см"):
        self._name = f"Пицца {name} ({size})"
        self._price = 450 if size == "30см" else 350
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class Sushi(Dish):
    def __init__(self, pieces: int = 8, variety: str = "Калифорния"):
        self._name = f"Суши {variety} ({pieces} шт.)"
        self._price = pieces * 60
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class Burger(Dish):
    def __init__(self, meat: str = "говядина", cheese: bool = True):
        self._name = f"Бургер с {meat}" + (" + сыр" if cheese else "")
        self._price = 350 if cheese else 300
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class Salad(Dish):
    def __init__(self, name: str = "Цезарь", weight: int = 200):
        self._name = f"Салат {name} ({weight}г)"
        self._price = 250 + (weight - 150) * 0.5 if weight > 150 else 200
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class Drink(Dish):
    def __init__(self, name: str = "Кола", volume: int = 500):
        self._name = f"{name} ({volume}мл)"
        self._price = 100 if volume <= 330 else 150
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class Dessert(Dish):
    def __init__(self, name: str = "Тирамису"):
        self._name = f"Десерт {name}"
        self._price = 200 if name == "Тирамису" else 180
    
    def get_name(self) -> str:
        return self._name
    
    def get_price(self) -> float:
        return self._price


class DishFactory:
    @staticmethod
    def create_dish(dish_type: str, **kwargs) -> Dish:
        types = {
            "pizza": Pizza,
            "sushi": Sushi,
            "burger": Burger,
            "salad": Salad,
            "drink": Drink,
            "dessert": Dessert
        }
        
        dish_class = types.get(dish_type.lower())
        if dish_class:
            return dish_class(**kwargs)
        raise ValueError(f"Неизвестный тип блюда: {dish_type}")


class ComboMeal(Dish):
    def __init__(self):
        self._main: Optional[Dish] = None
        self._drink: Optional[Dish] = None
        self._dessert: Optional[Dish] = None
        self._discount = 0.9
    
    def set_main(self, dish: Dish):
        self._main = dish
    
    def set_drink(self, dish: Dish):
        self._drink = dish
    
    def set_dessert(self, dish: Dish):
        self._dessert = dish
    
    def get_name(self) -> str:
        parts = []
        if self._main:
            parts.append(self._main.get_name())
        if self._drink:
            parts.append(self._drink.get_name())
        if self._dessert:
            parts.append(self._dessert.get_name())
        
        return f"Комбо: {' + '.join(parts)} (скидка 10%)"
    
    def get_price(self) -> float:
        total = 0.0
        if self._main:
            total += self._main.get_price()
        if self._drink:
            total += self._drink.get_price()
        if self._dessert:
            total += self._dessert.get_price()
        
        return total * self._discount


class ComboMealBuilder:
    def __init__(self):
        self._combo = ComboMeal()
    
    def add_main(self, dish: Dish) -> 'ComboMealBuilder':
        self._combo.set_main(dish)
        return self
    
    def add_drink(self, dish: Dish) -> 'ComboMealBuilder':
        self._combo.set_drink(dish)
        return self
    
    def add_dessert(self, dish: Dish) -> 'ComboMealBuilder':
        self._combo.set_dessert(dish)
        return self
    
    def build(self) -> ComboMeal:
        if not self._combo._main:
            raise ValueError("Комбо должно содержать хотя бы основное блюдо")
        return self._combo
    
    def reset(self) -> 'ComboMealBuilder':
        self._combo = ComboMeal()
        return self


class OrderStatus(Enum):
    CREATED = "Создан"
    ACCEPTED = "Принят в работу"
    COOKING = "Готовится"
    READY = "Готов"


class Order:
    def __init__(self, table_number: int, items: List[Dish]):
        self._id = str(uuid.uuid4())[:8]
        self._created_at = datetime.now()
        self._table_number = table_number
        self._items = items
        self._status = OrderStatus.CREATED
        self._total = sum(item.get_price() for item in items)
    
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def status(self) -> OrderStatus:
        return self._status
    
    @property
    def table_number(self) -> int:
        return self._table_number
    
    @property
    def total(self) -> float:
        return self._total
    
    def update_status(self, new_status: OrderStatus) -> None:
        self._status = new_status
    
    def get_info(self) -> dict:
        return {
            "id": self._id,
            "created_at": self._created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "table_number": self._table_number,
            "items": [str(item) for item in self._items],
            "status": self._status.value,
            "total": self._total
        }
    
    def __str__(self) -> str:
        return f"Заказ #{self._id} | Стол {self._table_number} | {self._status.value} | {self._total:.2f} руб."


class OrderRepository(ABC):
    @abstractmethod
    def add(self, order: Order) -> None:
        pass
    
    @abstractmethod
    def get_all(self) -> List[Order]:
        pass
    
    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        pass


class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._orders: Dict[str, Order] = {}
    
    def add(self, order: Order) -> None:
        self._orders[order.id] = order
    
    def get_all(self) -> List[Order]:
        return list(self._orders.values())
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)


class FileOrderRepository(OrderRepository):
    def __init__(self, filename: str = "orders.json"):
        self._filename = filename
        self._orders: Dict[str, Order] = {}
        self._load()
    
    def _serialize_order(self, order: Order) -> dict:
        return {
            "id": order.id,
            "created_at": order.get_info()["created_at"],
            "table_number": order.table_number,
            "status": order.status.value,
            "total": order.total,
            "items": order.get_info()["items"]
        }
    
    def _deserialize_order(self, data: dict) -> Order:
        items = []
        for item_str in data["items"]:
            if "Пицца" in item_str:
                items.append(Pizza())
            elif "Суши" in item_str:
                items.append(Sushi())
            elif "Бургер" in item_str:
                items.append(Burger())
            elif "Салат" in item_str:
                items.append(Salad())
            elif "Десерт" in item_str:
                items.append(Dessert())
            else:
                items.append(Drink())
        
        order = Order(data["table_number"], items)
        order._id = data["id"]
        
        status_map = {
            "Создан": OrderStatus.CREATED,
            "Принят в работу": OrderStatus.ACCEPTED,
            "Готовится": OrderStatus.COOKING,
            "Готов": OrderStatus.READY
        }
        order._status = status_map.get(data["status"], OrderStatus.CREATED)
        
        return order
    
    def _load(self):
        try:
            with open(self._filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for order_data in data:
                    order = self._deserialize_order(order_data)
                    self._orders[order.id] = order
        except FileNotFoundError:
            pass
    
    def _save(self):
        with open(self._filename, 'w', encoding='utf-8') as f:
            orders_data = [self._serialize_order(order) for order in self._orders.values()]
            json.dump(orders_data, f, ensure_ascii=False, indent=2)
    
    def add(self, order: Order) -> None:
        self._orders[order.id] = order
        self._save()
    
    def get_all(self) -> List[Order]:
        return list(self._orders.values())
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)


class OrderService:
    def __init__(self, repository: OrderRepository):
        self._repository = repository
    
    def create_order(self, table_number: int, items: List[Dish]) -> Order:
        order = Order(table_number, items)
        self._repository.add(order)
        return order
    
    def get_all_orders(self) -> List[Order]:
        return self._repository.get_all()
    
    def get_order_by_id(self, order_id: str) -> Optional[Order]:
        return self._repository.get_by_id(order_id)
    
    def change_status(self, order_id: str, new_status: OrderStatus) -> bool:
        order = self._repository.get_by_id(order_id)
        if order:
            order.update_status(new_status)
            if isinstance(self._repository, FileOrderRepository):
                self._repository._save()
            return True
        return False
    
    def get_orders_by_table(self, table_number: int) -> List[Order]:
        all_orders = self._repository.get_all()
        return [order for order in all_orders if order.table_number == table_number]


def print_menu():
    print("\n" + "=" * 60)
    print("🍽️  МЕНЮ КАФЕ")
    print("=" * 60)
    
    factory = DishFactory()
    
    pizzas = [
        factory.create_dish("pizza", name="Маргарита", size="30см"),
        factory.create_dish("pizza", name="Пепперони", size="30см"),
        factory.create_dish("pizza", name="Гавайская", size="25см")
    ]
    
    sushi_list = [
        factory.create_dish("sushi", pieces=6, variety="Филадельфия"),
        factory.create_dish("sushi", pieces=8, variety="Калифорния")
    ]
    
    burgers = [
        factory.create_dish("burger", meat="говядина", cheese=True),
        factory.create_dish("burger", meat="курица", cheese=False)
    ]
    
    salads = [
        factory.create_dish("salad", name="Цезарь", weight=200),
        factory.create_dish("salad", name="Греческий", weight=180)
    ]
    
    drinks = [
        factory.create_dish("drink", name="Кола", volume=500),
        factory.create_dish("drink", name="Апельсиновый сок", volume=330)
    ]
    
    desserts = [
        factory.create_dish("dessert", name="Тирамису"),
        factory.create_dish("dessert", name="Чизкейк")
    ]
    
    all_items = pizzas + sushi_list + burgers + salads + drinks + desserts
    
    for i, item in enumerate(all_items, 1):
        print(f"{i:2}. {item}")
    
    return all_items


def main():
    print("\n" + "=" * 60)
    print("🏪 СИСТЕМА УПРАВЛЕНИЯ ЗАКАЗАМИ В КАФЕ")
    print("=" * 60)
    
    print("\nВыберите тип хранилища заказов:")
    print("1. In-Memory (в оперативной памяти)")
    print("2. Файловое хранилище (orders.json)")
    
    choice = input("\nВаш выбор (1/2): ").strip()
    
    if choice == "2":
        repository = FileOrderRepository("orders.json")
        print("\n✅ Используется файловое хранилище")
    else:
        repository = InMemoryOrderRepository()
        print("\n✅ Используется in-memory хранилище")
    
    service = OrderService(repository)
    factory = DishFactory()
    
    all_dishes = print_menu()
    
    print("\n" + "=" * 60)
    print("🛒 СОЗДАНИЕ ЗАКАЗОВ")
    print("=" * 60)
    
    pizza = factory.create_dish("pizza", name="Маргарита", size="30см")
    sushi = factory.create_dish("sushi", pieces=8, variety="Калифорния")
    drink = factory.create_dish("drink", name="Кола", volume=500)
    dessert = factory.create_dish("dessert", name="Тирамису")
    
    order1_items = [pizza, sushi]
    order1 = service.create_order(1, order1_items)
    print(f"\n✅ Заказ №1 создан: {order1}")
    print(f"   Состав: {', '.join(item.get_name() for item in order1_items)}")
    
    print("\n" + "-" * 60)
    print("🍱 СОЗДАНИЕ КОМБО-ОБЕДА (ПАТТЕРН СТРОИТЕЛЬ)")
    print("-" * 60)
    
    builder = ComboMealBuilder()
    burger = factory.create_dish("burger", meat="говядина", cheese=True)
    cola = factory.create_dish("drink", name="Кола", volume=500)
    cheesecake = factory.create_dish("dessert", name="Чизкейк")
    
    combo = (builder
             .add_main(burger)
             .add_drink(cola)
             .add_dessert(cheesecake)
             .build())
    
    print(f"\n✅ Создано комбо:")
    print(f"   {combo.get_name()}")
    print(f"   Цена со скидкой: {combo.get_price():.2f} руб.")
    
    order2_items = [combo]
    order2 = service.create_order(2, order2_items)
    print(f"\n✅ Заказ №2 создан: {order2}")
    
    print("\n" + "-" * 60)
    print("🍕 СОЗДАНИЕ КОМБО ТОЛЬКО С ОСНОВНЫМ БЛЮДОМ")
    print("-" * 60)
    
    builder.reset()
    pizza_combo = (builder
                  .add_main(pizza)
                  .build())
    
    print(f"\n✅ Мини-комбо: {pizza_combo.get_name()}")
    print(f"   Цена: {pizza_combo.get_price():.2f} руб.")
    
    order3_items = [pizza_combo, dessert]
    order3 = service.create_order(1, order3_items)
    print(f"\n✅ Заказ №3 создан: {order3}")
    
    print("\n" + "=" * 60)
    print("📋 ИСТОРИЯ ВСЕХ ЗАКАЗОВ")
    print("=" * 60)
    
    all_orders = service.get_all_orders()
    for order in all_orders:
        print(f"\n{order}")
        details = order.get_info()
        print(f"   Состав: {', '.join(details['items'])}")
    
    print("\n" + "=" * 60)
    print("🔍 ПОЛУЧЕНИЕ ЗАКАЗА ПО ID")
    print("=" * 60)
    
    if all_orders:
        first_order_id = all_orders[0].id
        found_order = service.get_order_by_id(first_order_id)
        print(f"\n✅ Найден заказ: {found_order}")
        print(f"   Детали: {found_order.get_info()}")
    
    print("\n" + "=" * 60)
    print("🔄 ИЗМЕНЕНИЕ СТАТУСА ЗАКАЗА")
    print("=" * 60)
    
    if all_orders:
        test_order = all_orders[0]
        print(f"\nТекущий статус заказа #{test_order.id}: {test_order.status.value}")
        
        service.change_status(test_order.id, OrderStatus.ACCEPTED)
        print(f"✅ Статус изменен на: {test_order.status.value}")
        
        service.change_status(test_order.id, OrderStatus.COOKING)
        print(f"✅ Статус изменен на: {test_order.status.value}")
        
        service.change_status(test_order.id, OrderStatus.READY)
        print(f"✅ Статус изменен на: {test_order.status.value}")
    
    print("\n" + "=" * 60)
    print("🔍 ПОИСК ЗАКАЗОВ ПО НОМЕРУ СТОЛА")
    print("=" * 60)
    
    orders_table1 = service.get_orders_by_table(1)
    print(f"\nЗаказы стола №1:")
    for order in orders_table1:
        print(f"  - {order}")
    
    print("\n" + "=" * 60)
    print("🏁 РАБОТА ПРОГРАММЫ ЗАВЕРШЕНА")
    print("=" * 60)
    
    if isinstance(repository, FileOrderRepository):
        print("\n💾 Данные сохранены в файл orders.json")


if __name__ == "__main__":
    main()
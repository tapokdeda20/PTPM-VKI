import unittest
import datetime
import sys
import os


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from src.Delivery  import calculate_delivery_cost


class TestDeliveryService(unittest.TestCase):

    # --- Тесты на валидацию входных данных (Edge Cases) ---

    def test_invalid_weight_too_light(self):
        """Вес меньше 0.1 кг должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(0.05, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_weight_too_heavy(self):
        """Вес больше 50.0 кг должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(55.0, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_distance_zero(self):
        """Расстояние 0 км должно возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 0, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_distance_too_far(self):
        """Расстояние больше 5000 км должно возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 5001, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_package_type(self):
        """Недопустимый тип посылки должен возвращать ошибку"""
        cost, date = calculate_delivery_cost(5.0, 100, "скоропортящийся")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    # --- Тесты на корректный расчет стоимости (Business Logic) ---

    def test_base_cost_calculation(self):
        """Базовый расчет для обычного груза до 5 кг"""
        # 200 (база) + 100 * 5 (расстояние) = 700
        cost, date = calculate_delivery_cost(3.0, 100, "обычный")
        self.assertEqual(cost, 700)

    def test_weight_multiplier_medium(self):
        """Проверка коэффициента 1.2 для веса от 5 до 20 кг"""
        # (200 + 100*5) * 1.2 = 700 * 1.2 = 840
        cost, date = calculate_delivery_cost(10.0, 100, "обычный")
        self.assertEqual(cost, 840)

    def test_weight_multiplier_heavy(self):
        """Проверка коэффициента 1.5 для веса >= 20 кг"""
        # (200 + 100*5) * 1.5 = 700 * 1.5 = 1050
        cost, date = calculate_delivery_cost(25.0, 100, "обычный")
        self.assertEqual(cost, 1050)

    def test_fragile_package_surcharge(self):
        """Наценка за хрупкий груз должна добавляться корректно"""
        # 700 + 300 = 1000
        cost, date = calculate_delivery_cost(3.0, 100, "хрупкий")
        self.assertEqual(cost, 1000)

    def test_dangerous_package_surcharge(self):
        """Наценка за опасный груз должна добавляться корректно"""
        # 700 + 1000 = 1700
        cost, date = calculate_delivery_cost(3.0, 100, "опасный")
        self.assertEqual(cost, 1700)



    def test_express_delivery_should_increase_cost(self):
        """ЭКСПРЕСС-ТЕСТ (ОЖИДАЕТСЯ ПАДЕНИЕ): Экспресс-доставка должна увеличивать стоимость, а не уменьшать"""
        # Обычная доставка = 700. Ожидаем, что экспресс будет дороже (например, * 1.5 = 1050)
        # Но в коде стоит *= 0.5, поэтому тест упадет, показав баг.
        cost, date = calculate_delivery_cost(3.0, 100, "обычный", is_express=True)
        self.assertGreater(cost, 700, "Стоимость экспресс-доставки должна быть выше обычной")

    def test_express_delivery_minimum_one_day(self):
        """ЭКСПРЕСС-ТЕСТ (ОЖИДАЕТСЯ ПАДЕНИЕ): Минимальный срок доставки даже для экспресса должен быть 1 день"""
        # Расстояние 100 км -> days_needed = max(1, 100//500) = 1.
        # В коде: 1 // 2 = 0 дней. Дата доставки совпадет с датой отправки.
        cost, date = calculate_delivery_cost(3.0, 100, "обычный", is_express=True)
        expected_date = datetime.date(2026, 9, 3) + datetime.timedelta(days=1)
        self.assertEqual(date, expected_date.strftime("%Y-%m-%d"), "Минимальный срок доставки не может быть 0 дней")

    def test_invalid_weight_100kg_express(self):
        cost, date = calculate_delivery_cost(100.0, 600, "опасный", True)
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def  test_weight_3kg_100km_express(self):
        cost, date = calculate_delivery_cost(3, 100, "обычный", is_express=True)
        self.assertEqual(cost,350)
        self.assertEqual(date, "2026-09-03")


if __name__ == '__main__':
    unittest.main()



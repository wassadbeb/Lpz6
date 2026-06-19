"""
Модуль для работы с банковскими счетами.
Лабораторная работа 6: Создание класса BankAccount.

Содержит:
  - BankAccount     — базовый класс банковского счёта
  - SavingsAccount  — сберегательный счёт (ограничение снятий в месяц)
  - CreditAccount   — кредитный счёт (овердрафт до лимита)
  - DepositAccount  — депозит (снятие только после окончания срока)
"""

from datetime import datetime, date
import json
import os


# ============================================================
#  ЧАСТЬ 2–3: Основной класс BankAccount
# ============================================================

class BankAccount:
    """
    Класс, представляющий банковский счёт с историей операций
    и защитой данных через приватные атрибуты.

    Атрибуты (через @property, только чтение):
        account_number (str): Номер счёта
        owner         (str): Владелец счёта
        balance       (float): Текущий баланс
        currency      (str): Валюта счёта
    """

    def __init__(self, account_number, owner, initial_balance=0,
                 currency="RUB", interest_rate=0.0):
        """
        Конструктор класса.

        Args:
            account_number (str):   Номер счёта
            owner          (str):   Владелец счёта
            initial_balance(float): Начальный баланс (≥ 0)
            currency       (str):   Валюта (по умолчанию RUB)
            interest_rate  (float): Годовая процентная ставка (по умолчанию 0)
        """
        if not account_number or not isinstance(account_number, str):
            raise ValueError("Номер счёта должен быть непустой строкой")
        if not owner or not isinstance(owner, str):
            raise ValueError("Имя владельца должно быть непустой строкой")
        if initial_balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        if not (0 <= interest_rate <= 100):
            raise ValueError("Процентная ставка должна быть от 0 до 100")

        self._account_number = account_number
        self._owner = owner
        self._balance = initial_balance
        self._currency = currency
        self._transactions = []
        self._is_active = True
        self._interest_rate = interest_rate  # % годовых

        if initial_balance > 0:
            self._add_transaction("DEPOSIT", initial_balance, "Начальный взнос")

        print(f"✅ Счёт {account_number} создан для {owner}")
        print(f"   Начальный баланс: {initial_balance} {currency}")

    # ---------- свойства (только чтение) ----------

    @property
    def account_number(self):
        return self._account_number

    @property
    def owner(self):
        return self._owner

    @property
    def balance(self):
        return self._balance

    @property
    def currency(self):
        return self._currency

    @property
    def interest_rate(self):
        return self._interest_rate

    @property
    def is_active(self):
        return self._is_active

    # ---------- внутренние методы ----------

    def _add_transaction(self, transaction_type, amount, description=""):
        """Добавляет запись в историю операций."""
        transaction = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": transaction_type,
            "amount": amount,
            "balance_after": self._balance,
            "description": description
        }
        self._transactions.append(transaction)

    # ---------- публичные методы ----------

    def deposit(self, amount, description=""):
        """
        Вносит деньги на счёт.

        Args:
            amount      (float): Сумма (> 0)
            description (str):   Комментарий к операции

        Returns:
            bool: True при успехе
        """
        if not self._is_active:
            print("❌ Ошибка: счёт закрыт")
            return False
        if amount <= 0:
            print("❌ Ошибка: сумма должна быть положительной!")
            return False

        self._balance += amount
        self._add_transaction("DEPOSIT", amount, description)
        print(f"💰 Внесено: {amount} {self._currency}")
        if description:
            print(f"   Описание: {description}")
        print(f"   Текущий баланс: {self._balance} {self._currency}")
        return True

    def withdraw(self, amount, description=""):
        """
        Снимает деньги со счёта.

        Args:
            amount      (float): Сумма (> 0)
            description (str):   Комментарий к операции

        Returns:
            bool: True при успехе
        """
        if not self._is_active:
            print("❌ Ошибка: счёт закрыт")
            return False
        if amount <= 0:
            print("❌ Ошибка: сумма должна быть положительной!")
            return False
        if amount > self._balance:
            print(f"❌ Ошибка: недостаточно средств!")
            print(f"   Запрошено: {amount} {self._currency}")
            print(f"   Доступно:  {self._balance} {self._currency}")
            return False

        self._balance -= amount
        self._add_transaction("WITHDRAWAL", amount, description)
        print(f"💸 Снято: {amount} {self._currency}")
        if description:
            print(f"   Описание: {description}")
        print(f"   Текущий баланс: {self._balance} {self._currency}")
        return True

    def transfer(self, to_account, amount, description=""):
        """
        Переводит деньги на другой счёт.

        Args:
            to_account  (BankAccount): Счёт получателя
            amount      (float):       Сумма перевода
            description (str):         Комментарий

        Returns:
            bool: True при успехе
        """
        if not isinstance(to_account, BankAccount):
            print("❌ Ошибка: получатель должен быть банковским счётом")
            return False
        if self.withdraw(amount, f"Перевод → {to_account.account_number}: {description}"):
            to_account.deposit(amount, f"Перевод от {self._owner}: {description}")
            print("🔄 Перевод выполнен успешно")
            return True
        return False

    # ── Самостоятельное задание 1: процентная ставка ──────────────

    def set_interest_rate(self, rate):
        """
        Устанавливает годовую процентную ставку.

        Args:
            rate (float): Ставка в процентах (0–100)
        """
        if not (0 <= rate <= 100):
            print("❌ Ставка должна быть в диапазоне 0–100 %")
            return False
        self._interest_rate = rate
        print(f"✅ Процентная ставка установлена: {rate} % годовых")
        return True

    def add_interest(self):
        """
        Начисляет проценты на текущий остаток (разовое начисление).
        Сумма = balance * interest_rate / 100.

        Returns:
            float: Начисленная сумма (0 если ставка не установлена)
        """
        if self._interest_rate <= 0:
            print("ℹ️  Процентная ставка не установлена")
            return 0.0
        interest = round(self._balance * self._interest_rate / 100, 2)
        self._balance += interest
        self._add_transaction("DEPOSIT", interest,
                              f"Начисление процентов ({self._interest_rate} %)")
        print(f"📈 Начислены проценты: +{interest} {self._currency}")
        print(f"   Текущий баланс: {self._balance} {self._currency}")
        return interest

    # ── Самостоятельное задание 3: сохранение/загрузка (JSON) ─────

    def save_to_file(self, filename):
        """
        Сохраняет все данные счёта в JSON-файл.

        Args:
            filename (str): Путь к файлу
        """
        data = {
            "account_number": self._account_number,
            "owner": self._owner,
            "balance": self._balance,
            "currency": self._currency,
            "interest_rate": self._interest_rate,
            "is_active": self._is_active,
            "transactions": self._transactions
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Данные счёта сохранены в файл: {filename}")

    @classmethod
    def load_from_file(cls, filename):
        """
        Загружает данные счёта из JSON-файла и возвращает объект BankAccount.

        Args:
            filename (str): Путь к файлу

        Returns:
            BankAccount: Восстановленный объект счёта
        """
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        account = cls.__new__(cls)
        account._account_number = data["account_number"]
        account._owner = data["owner"]
        account._balance = data["balance"]
        account._currency = data["currency"]
        account._interest_rate = data.get("interest_rate", 0.0)
        account._is_active = data.get("is_active", True)
        account._transactions = data.get("transactions", [])

        print(f"📂 Данные счёта загружены из файла: {filename}")
        return account

    # ── Самостоятельное задание 4: статистика ─────────────────────

    def total_deposits(self):
        """Возвращает общую сумму всех пополнений."""
        return sum(t["amount"] for t in self._transactions if t["type"] == "DEPOSIT")

    def total_withdrawals(self):
        """Возвращает общую сумму всех снятий."""
        return sum(t["amount"] for t in self._transactions if t["type"] == "WITHDRAWAL")

    def average_transaction(self):
        """Возвращает среднюю сумму операции (0 если нет операций)."""
        if not self._transactions:
            return 0.0
        return round(sum(t["amount"] for t in self._transactions) / len(self._transactions), 2)

    def busiest_day(self):
        """
        Возвращает дату с наибольшим количеством операций.

        Returns:
            str | None: Дата в формате ГГГГ-ММ-ДД или None если нет операций
        """
        if not self._transactions:
            return None
        from collections import Counter
        days = [t["date"][:10] for t in self._transactions]
        return Counter(days).most_common(1)[0][0]

    # ── Закрытие счёта ────────────────────────────────────────────

    def close_account(self):
        """Закрывает счёт (только при нулевом балансе)."""
        if self._balance > 0:
            print(f"⚠️  На счёте остались средства: {self._balance} {self._currency}")
            print("   Снимите все средства перед закрытием")
            return False
        self._is_active = False
        print(f"🔒 Счёт {self._account_number} закрыт")
        return True

    # ── Отображение ───────────────────────────────────────────────

    def get_balance(self):
        """Возвращает текущий баланс."""
        return self._balance

    def display_info(self):
        """Выводит информацию о счёте."""
        status = "Активен" if self._is_active else "Закрыт"
        print("\n" + "=" * 50)
        print("ИНФОРМАЦИЯ О СЧЁТЕ")
        print("=" * 50)
        print(f"Номер счёта:        {self._account_number}")
        print(f"Владелец:           {self._owner}")
        print(f"Баланс:             {self._balance} {self._currency}")
        print(f"Процентная ставка:  {self._interest_rate} % годовых")
        print(f"Статус:             {status}")
        print(f"Кол-во операций:    {len(self._transactions)}")
        print("=" * 50)

    def show_history(self, last_n=None):
        """
        Показывает историю операций.

        Args:
            last_n (int | None): Показать последние N операций (None — все)
        """
        print("\n" + "=" * 70)
        print(f"ИСТОРИЯ ОПЕРАЦИЙ ПО СЧЁТУ {self._account_number}")
        print("=" * 70)

        if not self._transactions:
            print("История операций пуста")
            return

        txns = self._transactions
        if last_n:
            txns = self._transactions[-last_n:]
            print(f"Показаны последние {last_n} операций:\n")

        for t in txns:
            emoji = "💰" if t["type"] == "DEPOSIT" else "💸"
            operation = "ПОПОЛНЕНИЕ" if t["type"] == "DEPOSIT" else "СНЯТИЕ"
            print(f"{emoji} {t['date']} | {operation}")
            print(f"   Сумма:         {t['amount']} {self._currency}")
            if t["description"]:
                print(f"   Описание:      {t['description']}")
            print(f"   Баланс после:  {t['balance_after']} {self._currency}")
            print("-" * 70)

    def show_stats(self):
        """Выводит сводную статистику по счёту."""
        print("\n" + "=" * 50)
        print("СТАТИСТИКА СЧЁТА")
        print("=" * 50)
        print(f"Всего пополнений:  {self.total_deposits()} {self._currency}")
        print(f"Всего снятий:      {self.total_withdrawals()} {self._currency}")
        print(f"Средняя операция:  {self.average_transaction()} {self._currency}")
        busy = self.busiest_day()
        print(f"Самый активный день: {busy if busy else '—'}")
        print("=" * 50)


# ============================================================
#  САМОСТОЯТЕЛЬНОЕ ЗАДАНИЕ 2: Подклассы
# ============================================================

class SavingsAccount(BankAccount):
    """
    Сберегательный счёт.
    Ограничение: не более max_withdrawals_per_month снятий в месяц.
    """

    def __init__(self, account_number, owner, initial_balance=0,
                 currency="RUB", interest_rate=5.0, max_withdrawals_per_month=3):
        """
        Args:
            max_withdrawals_per_month (int): Макс. количество снятий в месяц
        """
        super().__init__(account_number, owner, initial_balance, currency, interest_rate)
        self._max_withdrawals = max_withdrawals_per_month
        print(f"   [Сберегательный] Лимит снятий: {max_withdrawals_per_month}/мес, "
              f"ставка: {interest_rate} %")

    def _withdrawals_this_month(self):
        """Считает количество снятий в текущем месяце."""
        now = datetime.now()
        return sum(
            1 for t in self._transactions
            if t["type"] == "WITHDRAWAL"
            and t["date"][:7] == now.strftime("%Y-%m")
        )

    def withdraw(self, amount, description=""):
        """Снятие с проверкой месячного лимита."""
        count = self._withdrawals_this_month()
        if count >= self._max_withdrawals:
            print(f"❌ Ошибка: превышен лимит снятий в этом месяце "
                  f"({count}/{self._max_withdrawals})")
            return False
        result = super().withdraw(amount, description)
        if result:
            remaining = self._max_withdrawals - self._withdrawals_this_month()
            print(f"   Осталось снятий в этом месяце: {remaining}")
        return result


class CreditAccount(BankAccount):
    """
    Кредитный счёт с овердрафтом.
    Баланс может быть отрицательным до -credit_limit.
    """

    def __init__(self, account_number, owner, initial_balance=0,
                 currency="RUB", credit_limit=50000):
        """
        Args:
            credit_limit (float): Максимальный кредитный лимит (> 0)
        """
        super().__init__(account_number, owner, initial_balance, currency)
        self._credit_limit = abs(credit_limit)
        print(f"   [Кредитный] Лимит овердрафта: {self._credit_limit} {currency}")

    @property
    def available(self):
        """Доступная для снятия сумма (баланс + лимит)."""
        return self._balance + self._credit_limit

    def withdraw(self, amount, description=""):
        """Снятие с учётом кредитного лимита."""
        if not self._is_active:
            print("❌ Ошибка: счёт закрыт")
            return False
        if amount <= 0:
            print("❌ Ошибка: сумма должна быть положительной!")
            return False
        if amount > self.available:
            print(f"❌ Ошибка: превышен кредитный лимит!")
            print(f"   Запрошено:  {amount} {self._currency}")
            print(f"   Доступно:   {self.available} {self._currency} "
                  f"(баланс {self._balance} + лимит {self._credit_limit})")
            return False

        self._balance -= amount
        self._add_transaction("WITHDRAWAL", amount, description)
        print(f"💸 Снято: {amount} {self._currency}")
        if description:
            print(f"   Описание: {description}")
        print(f"   Текущий баланс: {self._balance} {self._currency}")
        if self._balance < 0:
            print(f"   ⚠️  Долг: {abs(self._balance)} {self._currency}")
        return True


class DepositAccount(BankAccount):
    """
    Депозитный счёт.
    Снятие запрещено до даты окончания срока (end_date).
    """

    def __init__(self, account_number, owner, initial_balance=0,
                 currency="RUB", interest_rate=10.0, end_date=None):
        """
        Args:
            interest_rate (float): Годовая ставка по депозиту
            end_date (date | None): Дата окончания депозита
        """
        super().__init__(account_number, owner, initial_balance, currency, interest_rate)
        self._end_date = end_date  # объект datetime.date или None
        if end_date:
            print(f"   [Депозит] Закрытие: {end_date}, ставка: {interest_rate} %")
        else:
            print(f"   [Депозит] Дата закрытия не установлена, ставка: {interest_rate} %")

    def withdraw(self, amount, description=""):
        """Снятие запрещено до окончания срока депозита."""
        today = date.today()
        if self._end_date and today < self._end_date:
            print(f"❌ Снятие невозможно: депозит действует до {self._end_date}")
            print(f"   Сегодня: {today}")
            return False
        return super().withdraw(amount, description)


# ============================================================
#  ТЕСТИРОВАНИЕ
# ============================================================

def run_tests():
    separator = "=" * 65

    # ── Часть 2: базовый класс ────────────────────────────────────
    print(separator)
    print("ЧАСТЬ 2: БАЗОВЫЙ КЛАСС")
    print(separator)

    account = BankAccount("40817810099910000123", "Иван Петров", 1000)
    account.display_info()
    account.deposit(500)
    account.withdraw(200)
    account.withdraw(2000)   # ошибка
    print(f"\nТекущий баланс: {account.get_balance()} RUB")

    # ── Часть 3: история и перевод ────────────────────────────────
    print(f"\n{separator}")
    print("ЧАСТЬ 3: ИСТОРИЯ ОПЕРАЦИЙ И ПЕРЕВОД")
    print(separator)

    acc1 = BankAccount("ACC001", "Иван Петров", 1000)
    acc2 = BankAccount("ACC002", "Анна Сидорова", 500)

    acc1.deposit(500, "Зарплата")
    acc1.withdraw(200, "Продукты")
    acc1.deposit(1000, "Подарок")
    acc1.withdraw(300, "Одежда")
    acc1.withdraw(150, "Кафе")

    acc2.deposit(300, "Подарок")
    acc2.withdraw(100, "Кофе")

    acc1.transfer(acc2, 300, "Долг")

    print(f"\nБаланс ACC001: {acc1.balance} RUB")
    print(f"Баланс ACC002: {acc2.balance} RUB")

    acc1.show_history()
    acc1.show_history(last_n=3)

    # Попытка создать некорректный счёт
    print(f"\n{separator}")
    print("ПРОВЕРКА ВАЛИДАЦИИ")
    print(separator)
    try:
        bad = BankAccount("", "", -100)
    except ValueError as e:
        print(f"Ошибка при создании счёта: {e}")

    # Закрытие счёта
    print(f"\n{separator}")
    print("ЗАКРЫТИЕ СЧЁТА")
    print(separator)
    acc1.close_account()                          # ещё есть деньги
    acc1.withdraw(acc1.balance, "Закрытие")
    acc1.close_account()
    acc1.deposit(100)                             # попытка после закрытия

    # ── Самостоятельное задание 1: проценты ───────────────────────
    print(f"\n{separator}")
    print("САМОСТОЯТЕЛЬНОЕ ЗАДАНИЕ 1: ПРОЦЕНТНАЯ СТАВКА")
    print(separator)

    savings = BankAccount("SAV001", "Мария Ковалёва", 10000)
    savings.set_interest_rate(12)
    savings.add_interest()
    savings.set_interest_rate(150)               # ошибка
    savings.display_info()

    # ── Самостоятельное задание 2: подклассы ──────────────────────
    print(f"\n{separator}")
    print("САМОСТОЯТЕЛЬНОЕ ЗАДАНИЕ 2: ПОДКЛАССЫ")
    print(separator)

    print("\n--- SavingsAccount (лимит 2 снятия/мес) ---")
    sv = SavingsAccount("SV001", "Павел Орлов", 5000,
                        interest_rate=7.0, max_withdrawals_per_month=2)
    sv.withdraw(500, "Покупка 1")
    sv.withdraw(300, "Покупка 2")
    sv.withdraw(200, "Покупка 3")   # должна быть ошибка
    sv.add_interest()

    print("\n--- CreditAccount (лимит 10 000) ---")
    cr = CreditAccount("CR001", "Светлана Белова", 1000,
                       credit_limit=10000)
    cr.withdraw(5000, "Крупная покупка")
    cr.withdraw(7000, "Превышение лимита")   # ошибка
    cr.deposit(3000, "Возврат долга")

    print("\n--- DepositAccount (до 2030-01-01) ---")
    dep = DepositAccount("DP001", "Алексей Новиков", 20000,
                         interest_rate=10.0, end_date=date(2030, 1, 1))
    dep.withdraw(1000)   # ошибка: депозит ещё не истёк
    dep.add_interest()

    # ── Самостоятельное задание 3: сохранение / загрузка ─────────
    print(f"\n{separator}")
    print("САМОСТОЯТЕЛЬНОЕ ЗАДАНИЕ 3: СОХРАНЕНИЕ В JSON")
    print(separator)

    file_path = "/home/claude/account_data.json"
    acc2.save_to_file(file_path)

    restored = BankAccount.load_from_file(file_path)
    restored.display_info()

    # ── Самостоятельное задание 4: статистика ─────────────────────
    print(f"\n{separator}")
    print("САМОСТОЯТЕЛЬНОЕ ЗАДАНИЕ 4: СТАТИСТИКА")
    print(separator)
    acc2.show_stats()


if __name__ == "__main__":
    run_tests()

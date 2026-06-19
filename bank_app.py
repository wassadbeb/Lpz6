"""
Интерактивное консольное приложение для управления банковскими счетами.
Лабораторная работа 6 — Часть 4.

Запуск:  python bank_app.py
"""

from bank_account import BankAccount, SavingsAccount, CreditAccount, DepositAccount
from datetime import date


class BankApplication:
    """Консольное приложение для работы с банковскими счетами."""

    def __init__(self):
        self.accounts = {}        # номер → объект BankAccount
        self.current_account = None

    # ──────────────────────────────────────────────────────────────
    #  Меню
    # ──────────────────────────────────────────────────────────────

    def print_menu(self):
        print("\n" + "=" * 50)
        print("🏦  БАНКОВСКОЕ ПРИЛОЖЕНИЕ")
        print("=" * 50)
        print("1.  Создать новый счёт")
        print("2.  Выбрать счёт")
        print("3.  Внести деньги")
        print("4.  Снять деньги")
        print("5.  Перевести деньги")
        print("6.  Показать информацию о счёте")
        print("7.  Показать историю операций")
        print("8.  Показать все счета")
        print("9.  Начислить проценты")
        print("10. Изменить процентную ставку")
        print("11. Показать статистику")
        print("12. Сохранить счёт в файл")
        print("13. Загрузить счёт из файла")
        print("14. Закрыть счёт")
        print("0.  Выход")
        print("=" * 50)

    # ──────────────────────────────────────────────────────────────
    #  Вспомогательные функции
    # ──────────────────────────────────────────────────────────────

    def _require_account(self):
        """Проверяет, выбран ли счёт. Возвращает False если нет."""
        if not self.current_account:
            print("❌ Сначала выберите счёт (пункт 2)")
            return False
        return True

    def _input_amount(self, prompt="Введите сумму: "):
        """Запрашивает сумму у пользователя. Возвращает float или None."""
        try:
            return float(input(prompt))
        except ValueError:
            print("❌ Неверный формат суммы")
            return None

    # ──────────────────────────────────────────────────────────────
    #  Пункты меню
    # ──────────────────────────────────────────────────────────────

    def create_account(self):
        print("\n--- СОЗДАНИЕ НОВОГО СЧЁТА ---")

        account_number = input("Введите номер счёта: ").strip()
        if not account_number:
            print("❌ Номер счёта не может быть пустым")
            return
        if account_number in self.accounts:
            print("❌ Счёт с таким номером уже существует")
            return

        owner = input("Введите имя владельца: ").strip()
        if not owner:
            print("❌ Имя владельца не может быть пустым")
            return

        try:
            initial_balance = float(input("Начальный баланс (по умолчанию 0): ") or "0")
        except ValueError:
            print("❌ Неверный формат числа")
            return

        currency = input("Валюта (по умолчанию RUB): ").strip().upper() or "RUB"

        print("\nТип счёта:")
        print("  1 — Обычный (BankAccount)")
        print("  2 — Сберегательный (SavingsAccount)")
        print("  3 — Кредитный (CreditAccount)")
        print("  4 — Депозитный (DepositAccount)")
        acc_type = input("Выберите тип (1–4, по умолчанию 1): ").strip() or "1"

        try:
            if acc_type == "1":
                account = BankAccount(account_number, owner, initial_balance, currency)

            elif acc_type == "2":
                rate = float(input("Процентная ставка (% годовых, по умолчанию 5): ") or "5")
                limit = int(input("Макс. снятий в месяц (по умолчанию 3): ") or "3")
                account = SavingsAccount(account_number, owner, initial_balance,
                                         currency, rate, limit)

            elif acc_type == "3":
                credit = float(input("Кредитный лимит (по умолчанию 50000): ") or "50000")
                account = CreditAccount(account_number, owner, initial_balance,
                                        currency, credit)

            elif acc_type == "4":
                rate = float(input("Процентная ставка (% годовых, по умолчанию 10): ") or "10")
                end_str = input("Дата окончания депозита ГГГГ-ММ-ДД (Enter — без ограничения): ").strip()
                end_date = date.fromisoformat(end_str) if end_str else None
                account = DepositAccount(account_number, owner, initial_balance,
                                         currency, rate, end_date)
            else:
                print("❌ Неверный тип, создаётся обычный счёт")
                account = BankAccount(account_number, owner, initial_balance, currency)

        except (ValueError, TypeError) as e:
            print(f"❌ Ошибка при создании счёта: {e}")
            return

        self.accounts[account_number] = account

    def select_account(self):
        if not self.accounts:
            print("❌ Нет созданных счетов")
            return

        print("\n--- ДОСТУПНЫЕ СЧЕТА ---")
        for num, acc in self.accounts.items():
            status = "✅" if acc.is_active else "🔒"
            print(f"  {status} {num} — {acc.owner} ({acc.balance} {acc.currency})")

        number = input("\nВведите номер счёта: ").strip()
        if number in self.accounts:
            self.current_account = self.accounts[number]
            print(f"✅ Выбран счёт: {number}")
            self.current_account.display_info()
        else:
            print("❌ Счёт не найден")

    def deposit(self):
        if not self._require_account():
            return
        amount = self._input_amount("Введите сумму для внесения: ")
        if amount is None:
            return
        description = input("Описание (необязательно): ").strip()
        self.current_account.deposit(amount, description)

    def withdraw(self):
        if not self._require_account():
            return
        amount = self._input_amount("Введите сумму для снятия: ")
        if amount is None:
            return
        description = input("Описание (необязательно): ").strip()
        self.current_account.withdraw(amount, description)

    def transfer(self):
        if not self._require_account():
            return
        if len(self.accounts) < 2:
            print("❌ Нужно минимум 2 счёта для перевода")
            return

        print("\n--- СЧЕТА ПОЛУЧАТЕЛЕЙ ---")
        for num, acc in self.accounts.items():
            if num != self.current_account.account_number:
                print(f"  {num} — {acc.owner} ({acc.balance} {acc.currency})")

        to_num = input("\nНомер счёта получателя: ").strip()
        if to_num not in self.accounts:
            print("❌ Счёт получателя не найден")
            return
        if to_num == self.current_account.account_number:
            print("❌ Нельзя перевести деньги на тот же счёт")
            return

        amount = self._input_amount("Введите сумму перевода: ")
        if amount is None:
            return
        description = input("Описание (необязательно): ").strip()
        self.current_account.transfer(self.accounts[to_num], amount, description)

    def show_info(self):
        if not self._require_account():
            return
        self.current_account.display_info()

    def show_history(self):
        if not self._require_account():
            return
        last_n_str = input("Сколько последних операций показать (Enter — все): ").strip()
        try:
            last_n = int(last_n_str) if last_n_str else None
        except ValueError:
            print("❌ Неверное число")
            return
        self.current_account.show_history(last_n)

    def show_all_accounts(self):
        if not self.accounts:
            print("❌ Нет созданных счетов")
            return
        print("\n" + "=" * 60)
        print(f"ВСЕ СЧЕТА (всего: {len(self.accounts)})")
        print("=" * 60)
        for num, acc in self.accounts.items():
            status = "✅ Активен" if acc.is_active else "🔒 Закрыт"
            print(f"{num} | {acc.owner} | {acc.balance} {acc.currency} | {status}")
        print("=" * 60)

    def add_interest(self):
        if not self._require_account():
            return
        self.current_account.add_interest()

    def change_interest_rate(self):
        if not self._require_account():
            return
        try:
            rate = float(input("Новая процентная ставка (% годовых): "))
            self.current_account.set_interest_rate(rate)
        except ValueError:
            print("❌ Неверный формат числа")

    def show_stats(self):
        if not self._require_account():
            return
        self.current_account.show_stats()

    def save_account(self):
        if not self._require_account():
            return
        filename = input("Введите имя файла (например: account.json): ").strip()
        if not filename:
            filename = f"{self.current_account.account_number}.json"
        self.current_account.save_to_file(filename)

    def load_account(self):
        filename = input("Введите имя файла для загрузки: ").strip()
        if not filename:
            print("❌ Имя файла не может быть пустым")
            return
        try:
            account = BankAccount.load_from_file(filename)
            self.accounts[account.account_number] = account
            self.current_account = account
            account.display_info()
        except (FileNotFoundError, KeyError, ValueError) as e:
            print(f"❌ Ошибка при загрузке: {e}")

    def close_account(self):
        if not self._require_account():
            return
        print(f"\n⚠️  Вы собираетесь закрыть счёт {self.current_account.account_number}")
        confirm = input("Вы уверены? (да/нет): ").strip().lower()
        if confirm == "да":
            if self.current_account.close_account():
                self.current_account = None
        else:
            print("Операция отменена")

    # ──────────────────────────────────────────────────────────────
    #  Главный цикл
    # ──────────────────────────────────────────────────────────────

    def run(self):
        print("=" * 60)
        print("   ДОБРО ПОЖАЛОВАТЬ В БАНКОВСКОЕ ПРИЛОЖЕНИЕ")
        print("=" * 60)

        actions = {
            "1":  self.create_account,
            "2":  self.select_account,
            "3":  self.deposit,
            "4":  self.withdraw,
            "5":  self.transfer,
            "6":  self.show_info,
            "7":  self.show_history,
            "8":  self.show_all_accounts,
            "9":  self.add_interest,
            "10": self.change_interest_rate,
            "11": self.show_stats,
            "12": self.save_account,
            "13": self.load_account,
            "14": self.close_account,
        }

        while True:
            self.print_menu()
            if self.current_account:
                print(f"Текущий счёт: {self.current_account.account_number} "
                      f"({self.current_account.owner}) — "
                      f"{self.current_account.balance} {self.current_account.currency}")

            choice = input("\nВыберите действие (0–14): ").strip()

            if choice == "0":
                print("\n👋 До свидания!")
                break
            elif choice in actions:
                actions[choice]()
            else:
                print("❌ Неверный выбор. Введите число от 0 до 14.")


if __name__ == "__main__":
    app = BankApplication()
    app.run()

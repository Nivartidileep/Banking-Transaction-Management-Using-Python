import json
import math
import os
import random
from datetime import datetime

from account import Account
from config import ADMIN_PASSWORD, MIN_BALANCE, TRANSACTION_DETAILS


class Bank:
    def __init__(self, filename=TRANSACTION_DETAILS):
        self.filename = filename
        self.accounts = {}
        self.load()

    def load(self):
        if not os.path.exists(self.filename):
            self.accounts = {}
            return

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("The transactions file must contain a JSON object.")

            loaded_accounts = {}
            for details in data.values():
                if not isinstance(details, dict):
                    raise ValueError("Invalid account record in transactions file.")
                # Old records without status are treated as ACTIVE.
                details.setdefault("status", "ACTIVE")
                account = Account(**details)
                loaded_accounts[account.acc_no] = account

            self.accounts = loaded_accounts

        except (json.JSONDecodeError, ValueError, TypeError, KeyError) as error:
            print("WARNING: Bank data could not be loaded:", error)
            print("Please keep a backup of transactions.txt and check its JSON format.")
            self.accounts = {}

    def save(self):
        folder = os.path.dirname(os.path.abspath(self.filename))
        os.makedirs(folder, exist_ok=True)

        data = {
            str(acc_no): account.to_dict()
            for acc_no, account in self.accounts.items()
        }
        temp_file = self.filename + ".tmp"

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        os.replace(temp_file, self.filename)

    def get_active_account(self, acc_no):
        account = self.accounts.get(int(acc_no))
        if account is None or account.status != "ACTIVE":
            return None
        return account

    def generate_acc_no(self):
        while True:
            acc_no = random.randint(1000000000, 9999999999)
            if acc_no not in self.accounts:
                return acc_no

    @staticmethod
    def valid_amount(amount):
        try:
            amount = float(amount)
            return math.isfinite(amount) and amount > 0
        except (TypeError, ValueError):
            return False

    def login(self, acc_no, pin):
        try:
            acc_no = int(acc_no)
        except (TypeError, ValueError):
            return None, "Invalid account number."

        account = self.accounts.get(acc_no)
        if account is None:
            return None, "Account not found."

        if account.status == "CLOSED":
            return None, "ACCOUNT CLOSED! This account is permanently closed."

        if account.pin != str(pin):
            return None, "Incorrect PIN."

        return account, "OK"

    def create_account(self, name, phone, acc_type, pin, initial):
        name = str(name).strip()
        phone = str(phone).strip()
        acc_type = str(acc_type).strip().capitalize()
        pin = str(pin).strip()

        if not name or not name.replace(" ", "").isalpha():
            return False, "Name must contain only letters and spaces."
        if not (phone.isdigit() and len(phone) == 10):
            return False, "Phone number must be exactly 10 digits."
        if acc_type not in ("Savings", "Current"):
            return False, "Account type must be Savings or Current."
        if not (pin.isdigit() and len(pin) == 4):
            return False, "PIN must contain exactly 4 digits."
        try:
            initial = float(initial)
        except (TypeError, ValueError):
            return False, "Invalid opening deposit."
        if not math.isfinite(initial) or initial < MIN_BALANCE:
            return False, f"Minimum opening deposit is Rs.{MIN_BALANCE:,.2f}."

        acc_no = self.generate_acc_no()
        account = Account(
            acc_no=acc_no,
            name=name.title(),
            phone=phone,
            acc_type=acc_type,
            pin=pin,
            balance=initial,
            created=datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        )
        account.add_transaction("OPENING", initial, "Account opened")
        self.accounts[acc_no] = account
        self.save()
        return True, acc_no

    def deposit(self, account, amount):
        if self.get_active_account(account.acc_no) is not account:
            return False, "ACCOUNT CLOSED! Deposit is not allowed."
        if not self.valid_amount(amount):
            return False, "Amount must be a valid number greater than zero."

        amount = float(amount)
        account.balance += amount
        account.add_transaction("DEPOSIT", amount, "Cash deposit")
        self.save()
        return True, account.balance

    def withdraw(self, account, amount):
        if self.get_active_account(account.acc_no) is not account:
            return False, "ACCOUNT CLOSED! Withdrawal is not allowed."
        if not self.valid_amount(amount):
            return False, "Amount must be a valid number greater than zero."

        amount = float(amount)
        available = max(account.balance - MIN_BALANCE, 0)
        if amount > available:
            return False, (
                f"Insufficient balance. You must maintain Rs.{MIN_BALANCE:,.2f}. "
                f"Available to withdraw: Rs.{available:,.2f}."
            )

        account.balance -= amount
        account.add_transaction("WITHDRAW", amount, "Cash withdrawal")
        self.save()
        return True, account.balance

    def transfer(self, sender, receiver_no, amount):
        if self.get_active_account(sender.acc_no) is not sender:
            return False, "ACCOUNT CLOSED! Sender account cannot transfer."

        try:
            receiver_no = int(receiver_no)
        except (TypeError, ValueError):
            return False, "Invalid receiver account number."

        if not self.valid_amount(amount):
            return False, "Amount must be a valid number greater than zero."
        if sender.acc_no == receiver_no:
            return False, "Cannot transfer money to the same account."

        receiver = self.get_active_account(receiver_no)
        if receiver is None:
            closed_receiver = self.accounts.get(receiver_no)
            if closed_receiver and closed_receiver.status == "CLOSED":
                return False, "ACCOUNT CLOSED! Receiver cannot receive money."
            return False, "Receiver account not found."

        amount = float(amount)
        available = max(sender.balance - MIN_BALANCE, 0)
        if amount > available:
            return False, f"Insufficient balance. Available to transfer: Rs.{available:,.2f}."

        sender.balance -= amount
        receiver.balance += amount
        sender.add_transaction("TRANSFER OUT", amount, f"To A/C {receiver.acc_no}")
        receiver.add_transaction("TRANSFER IN", amount, f"From A/C {sender.acc_no}")
        self.save()
        return True, sender.balance

    def check_balance(self, account):
        if self.get_active_account(account.acc_no) is not account:
            return False, "ACCOUNT CLOSED! Balance enquiry is not allowed."
        return True, account.balance

    def transaction_history(self, account):
        if self.get_active_account(account.acc_no) is not account:
            return False, "ACCOUNT CLOSED! Transaction history is not available."
        return True, account.transactions

    def change_pin(self, account, new_pin):
        if self.get_active_account(account.acc_no) is not account:
            return False, "ACCOUNT CLOSED! PIN change is not allowed."
        new_pin = str(new_pin).strip()
        if not (new_pin.isdigit() and len(new_pin) == 4):
            return False, "PIN must contain exactly 4 digits."
        if new_pin == account.pin:
            return False, "New PIN must be different from the old PIN."

        account.pin = new_pin
        self.save()
        return True, "PIN changed successfully."

    def close_account(self, account):
        if self.get_active_account(account.acc_no) is not account:
            return False, "Account is already closed or not found."

        account.add_transaction(
            "CLOSE", account.balance, "Account permanently closed"
        )
        account.status = "CLOSED"
        self.save()
        return True, account.balance

    def view_all_accounts(self, password):
        if str(password) != ADMIN_PASSWORD:
            return False, "Incorrect admin password."
        return True, list(self.accounts.values())

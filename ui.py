import math

from config import MIN_BALANCE
from display import banner


def read_int(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        return None


def read_amount(prompt):
    try:
        amount = float(input(prompt).strip())
        if not math.isfinite(amount):
            return None
        return amount
    except ValueError:
        return None


def authenticate(bank):
    acc_no = read_int("Enter Account Number: ")
    if acc_no is None:
        print("Invalid account number.")
        return None

    pin = input("Enter 4-digit PIN: ").strip()
    account, message = bank.login(acc_no, pin)
    if account is None:
        print("Login failed:", message)
    return account


def ui_create(bank):
    banner("CREATE NEW ACCOUNT")
    name = input("Full Name: ").strip()
    phone = input("Phone (10 digits): ").strip()
    acc_type = input("Account Type (Savings/Current): ").strip()
    pin = input("Set 4-digit PIN: ").strip()
    initial = read_amount(f"Opening Deposit (Minimum Rs.{MIN_BALANCE:,.2f}): ")

    if initial is None:
        print("Invalid amount.")
        return

    ok, result = bank.create_account(name, phone, acc_type, pin, initial)
    if ok:
        print("\nAccount created successfully!")
        print("Account Number:", result)
        print("Please keep your account number safe.")
    else:
        print(result)


def ui_deposit(bank):
    banner("DEPOSIT MONEY")
    account = authenticate(bank)
    if account is None:
        return
    amount = read_amount("Enter deposit amount: Rs.")
    if amount is None:
        print("Invalid amount.")
        return
    ok, result = bank.deposit(account, amount)
    if ok:
        print("Deposit successful!")
        print(f"Available Balance: Rs.{result:,.2f}")
    else:
        print(result)


def ui_withdraw(bank):
    banner("WITHDRAW MONEY")
    account = authenticate(bank)
    if account is None:
        return
    amount = read_amount("Enter withdrawal amount: Rs.")
    if amount is None:
        print("Invalid amount.")
        return
    ok, result = bank.withdraw(account, amount)
    if ok:
        print("Withdrawal successful!")
        print(f"Available Balance: Rs.{result:,.2f}")
    else:
        print(result)


def ui_balance(bank):
    banner("BALANCE ENQUIRY")
    account = authenticate(bank)
    if account is None:
        return
    ok, result = bank.check_balance(account)
    if ok:
        print("Account Number :", account.acc_no)
        print("Account Holder :", account.name)
        print(f"Available Balance: Rs.{result:,.2f}")
    else:
        print(result)


def ui_transfer(bank):
    banner("MONEY TRANSFER")
    account = authenticate(bank)
    if account is None:
        return
    receiver_no = read_int("Enter Receiver Account Number: ")
    if receiver_no is None:
        print("Invalid receiver account number.")
        return
    amount = read_amount("Enter transfer amount: Rs.")
    if amount is None:
        print("Invalid amount.")
        return
    ok, result = bank.transfer(account, receiver_no, amount)
    if ok:
        print("Transfer successful!")
        print(f"Your Available Balance: Rs.{result:,.2f}")
    else:
        print(result)


def ui_history(bank):
    banner("TRANSACTION HISTORY")
    account = authenticate(bank)
    if account is None:
        return
    ok, transactions = bank.transaction_history(account)
    if not ok:
        print(transactions)
        return
    if not transactions:
        print("No transactions found.")
        return

    print("Showing latest 10 transactions:")
    for item in transactions[-10:]:
        print("-" * 50)
        print("Date       :", item.get("time", ""))
        print("Type       :", item.get("type", ""))
        print(f"Amount     : Rs.{item.get('amount', 0):,.2f}")
        print(f"Balance    : Rs.{item.get('balance', 0):,.2f}")
        print("Description:", item.get("note", ""))


def ui_change_pin(bank):
    banner("CHANGE PIN")
    account = authenticate(bank)
    if account is None:
        return
    new_pin = input("Enter New 4-digit PIN: ").strip()
    ok, message = bank.change_pin(account, new_pin)
    print(message)


def ui_close(bank):
    banner("PERMANENT ACCOUNT CLOSURE")
    account = authenticate(bank)
    if account is None:
        return

    print("\nAccount Details")
    print("Account Number :", account.acc_no)
    print("Account Holder :", account.name)
    print(f"Current Balance: Rs.{account.balance:,.2f}")
    print("\nClosing the account will permanently disable all account operations.")
    print("This demo program records the remaining balance; it does not pay it out.")

    confirmation = input("Type YES to permanently close this account: ").strip().upper()
    if confirmation != "YES":
        print("Account closing cancelled.")
        return

    ok, result = bank.close_account(account)
    if ok:
        print("\nACCOUNT CLOSED successfully.")
        print("This account cannot be used again.")
        print("Its record is retained with CLOSED status.")
    else:
        print(result)


def ui_admin(bank):
    banner("ADMIN PANEL")
    password = input("Enter Admin Password: ").strip()
    ok, result = bank.view_all_accounts(password)
    if not ok:
        print(result)
        return
    if not result:
        print("No accounts found.")
        return

    print("\nALL BANK ACCOUNTS")
    active_balance_total = 0.0
    for account in result:
        print("-" * 50)
        print("Account Number :", account.acc_no)
        print("Account Holder :", account.name)
        print("Account Type   :", account.acc_type)
        print(f"Balance        : Rs.{account.balance:,.2f}")
        print("Status         :", account.status)
        if account.status == "ACTIVE":
            active_balance_total += account.balance

    print("-" * 50)
    print(f"Total balance in ACTIVE accounts: Rs.{active_balance_total:,.2f}")

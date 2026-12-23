from bank import Bank
from display import banner
from ui import (
    ui_create,
    ui_deposit,
    ui_withdraw,
    ui_balance,
    ui_transfer,
    ui_history,
    ui_change_pin,
    ui_close,
    ui_admin,
)


MENU = """
1. Create Account
2. Deposit Money
3. Withdraw Money
4. Check Balance
5. Transfer Money
6. Transaction History
7. Change PIN
8. Close Account Permanently
9. Admin - View All Accounts
0. Exit
"""


def main():
    bank = Bank()
    actions = {
        "1": ui_create,
        "2": ui_deposit,
        "3": ui_withdraw,
        "4": ui_balance,
        "5": ui_transfer,
        "6": ui_history,
        "7": ui_change_pin,
        "8": ui_close,
        "9": ui_admin,
    }

    banner("WELCOME TO BANKING MANAGEMENT SYSTEM")
    while True:
        print(MENU)
        try:
            choice = input("Enter your choice (0-9): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you. Goodbye!")
            break

        if choice == "0":
            print("\nThank you for banking with us. Goodbye!\n")
            break

        action = actions.get(choice)
        if action:
            action(bank)
        else:
            print("Invalid choice. Please enter a number from 0 to 9.")


if __name__ == "__main__":
    main()

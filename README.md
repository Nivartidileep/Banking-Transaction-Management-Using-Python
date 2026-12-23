# Banking Management System (Python)

Console-based educational banking project using Python OOP and JSON file handling.

## Files
- `main.py` - application menu and starting point
- `bank.py` - banking rules and operations
- `account.py` - Account class and transaction records
- `ui.py` - user input and screen functions
- `display.py` - reusable screen banner
- `config.py` - minimum balance and admin password
- `transactions.txt` - created automatically when the first account is saved

## Features
1. Create Savings or Current account
2. Deposit money
3. Withdraw money
4. Check balance
5. Transfer money
6. View latest 10 transactions
7. Change PIN
8. Permanently close account
9. Admin view of all accounts and active account balances
0. Exit

## Validation
- Name: letters and spaces only
- Phone: exactly 10 digits
- PIN: exactly 4 digits
- Minimum opening balance: Rs. 500
- At least Rs. 500 must remain after withdrawal or transfer
- Transaction amount must be greater than zero
- Closed accounts cannot log in or perform any banking operation
- Closed account records remain in `transactions.txt` with status `CLOSED`

## Run
Open PowerShell in this folder and run:

```powershell
python main.py
```

## Admin login
Default demo password: `admin123`
Change it in `config.py`.

## Existing data warning
If you already have a `transactions.txt` containing your accounts, keep a backup and do not replace it with another file. This project supports older records that do not yet contain a `status` field and treats them as `ACTIVE`.

## Important
This is an educational demonstration only, not a real banking system. Do not use real customer details or PINs.

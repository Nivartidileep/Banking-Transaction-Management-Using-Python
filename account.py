from datetime import datetime


class Account:
    def __init__(
        self, acc_no, name, phone, acc_type, pin, balance, created,
        transactions=None, status="ACTIVE"
    ):
        self.acc_no = int(acc_no)
        self.name = str(name)
        self.phone = str(phone)
        self.acc_type = str(acc_type)
        self.pin = str(pin)
        self.balance = float(balance)
        self.created = str(created)
        self.transactions = list(transactions) if transactions is not None else []
        self.status = str(status).upper()

    def add_transaction(self, transaction_type, amount, note=""):
        self.transactions.append({
            "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            "type": transaction_type,
            "amount": float(amount),
            "balance": float(self.balance),
            "note": note,
        })

    def to_dict(self):
        return {
            "acc_no": self.acc_no,
            "name": self.name,
            "phone": self.phone,
            "acc_type": self.acc_type,
            "pin": self.pin,
            "balance": self.balance,
            "created": self.created,
            "transactions": self.transactions,
            "status": self.status,
        }

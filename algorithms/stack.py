#Billing
"""Stack used -Billing staff often need to undo the LAST item added if there's a mistake, not the first one
Most recent action behaviour is what Stack gives us
-> push() add a new line item on top
-> pop() remove the most recently added item(undo) """

from datetime import datetime

class BillingStack:
    def __init__(self, customer_id, service_id):
        self.customer_id=customer_id
        self.service_id=service_id
        self._stack = [] #list used as stack: append=push and pop() =pop

    def push(self, item_name, amount, item_type="charge"):
        """Add a new billing line item on top of the stack"""
        entry={
            "item" : item_name,
            "amount": amount,
            "type": item_type,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


        }
        self._stack.append(entry)
        return entry

    def pop(self):
        """Undo most recently added line item"""
        if not self._stack:
            return None
        return self._stack.pop()

    def peek(self):
        if not self._stack:
            return None
        return self._stack[-1]

    def apply_discount(self, amount, reason="Discount"):
        """Push discount as a negative line item"""
        return self.push(reason, -abs(amount), item_type="discount")

    def calculate_total(self):
        """Unwind the stack to compute the final bill """
        total=0
        for entry in self._stack:
            total+=entry["amount"]
        return max(total, 0) #never show a negative bill

    def get_items(self):
        """return line items top to bottom (most recent first) for display"""
        return list(reversed(self._stack))

    def is_empty(self):
        return len(self._stack) ==0

    def size(self):
        return len(self._stack)
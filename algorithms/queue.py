#Vehicle Servicing line
"""Vehicles must be serviced in the order they arrive -first come,first served.
enqueue() ->vehicle joins at the back
dequeeue() -> the vehicle that arrived earliest leaves first"""

from collections import deque
from datetime import datetime

class ServiceQueue:
    def __init__(self):
        self._queue=deque()

    def enqueue(self, vehicle_id, customer_id, customer_name, reg_number, service_type):
        """Add a vehicle to the back of the queue. 0(1)"""
        entry={
            "vehicle_id": vehicle_id,
            "customer_id": customer_id,
            "customer_name": customer_name,
            "reg_number": reg_number,
            "service_type": service_type,
            "queued_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

        }
        self._queue.append(entry)
        return entry

    def dequeue(self):
        """Remove and return the vehicle that has waited longest"""
        if not self._queue:
            return None
        return self._queue.popleft()

    def peek(self):
        """Look at the next vehicle without removing it."""
        if not self._queue:
            return None
        return self._queue[0]

    def is_empty(self):
        return len(self._queue) == 0

    def size(self):
        return len(self._queue)

    def get_all(self):
        """Return the queue as a list, front first, for displaying"""
        return list(self._queue)

    def remove_vehicle(self, vehicle_id):
        """Remove a specific vehicle from the queue(when customer cancels)"""
        for entry in self._queue:
            if entry["vehicle_id"] == vehicle_id:
                self._queue.remove(entry)
                return True
        return False
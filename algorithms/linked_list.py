#Service history-One linked list per Customer, stored in a dictionary

from datetime import datetime

class ServiceNode:
    def __init__(self,service_id, vehicle_id, service_type,description,cost,status,timestamp=None):
        self.service_id=service_id
        self.vehicle_id=vehicle_id
        self.service_type=service_type
        self.description=description
        self.cost=cost
        self.status=status
        self.timestamp=timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.next=None #pointer to the next node

    def to_dict(self):
        return {
            "service_id": self.service_id,
            "vehicle_id": self.vehicle_id,
            "service_type": self.service_type,
            "description": self.description,
            "cost": self.cost,
            "status": self.status,
            "timestamp": self.timestamp
        }

class ServiceHistoryLinkedList:
    """Singly linked list holding one customer's service history
    Insertion at Head, so the most recent service always appears first when traversing- no sorting needed"""

    def __init__(self, customer_id):
        self.customer_id = customer_id
        self.head=None
        self._size = 0

    def insert(self,service_id, vehicle_id,service_type,description,cost, status="Pending", timestamp=None):
        """Insert a new servicec record at the head 0(1)"""
        new_node=ServiceNode(service_id, vehicle_id,service_type,description,cost,status,timestamp)
        new_node.next =self.head
        self.head=new_node
        self._size+=1
        return new_node

    def traverse(self):
        """Return the full history as a list of dicts,newest first"""
        records=[]
        current=self.head
        while current:
            records.append(current.to_dict())
            current = current.next
        return records

    def update_status(self, service_id, new_status):
        """Finding a service record by id and updating its status"""
        current=self.head
        while current:
            if current.service_id ==service_id:
                current.status=new_status
                return True
            current=current.next
        return False

    def size(self):
        return self._size


class ServiceHistoryManager:
    """Holds a separate ServiceHistoryLinkedlist for every customer"""
    def __init__(self):
        self.histories={} #customer_id -> ServiceHistoryLinkedList

    def add_service(self, customer_id,service_id,vehicle_id,service_type,description,cost,status="Pending",timestamp=None):
        if customer_id not in self.histories:
            self.histories[customer_id]=ServiceHistoryLinkedList(customer_id)
        return self.histories[customer_id].insert(
            service_id,vehicle_id,service_type,description,cost,status,timestamp
        )

    def get_history(self, customer_id):
        if customer_id not in self.histories:
            return[]
        return self.histories[customer_id].traverse()

    def update_status(self, customer_id, service_id, new_status):
        if customer_id not in self.histories:
            return False
        return self.histories[customer_id].update_status(service_id, new_status)

    def load_from_dataframe(self, df):
        """Populate linked lists from a pandas DataFrame (services.csv)
        Insert in reverse order of timestamp so the Latest ends up at head
        after all insertions -insert() always pushes to head"""
        df_sorted = df.sort_values("timestamp", ascending=True)
        for _, row in df_sorted.iterrows():
            self.add_service(
                customer_id=row["customer_id"],
                service_id=row["service_id"],
                vehicle_id=row["vehicle_id"],
                service_type=row["service_type"],
                description=row["description"],
                cost=row["cost"],
                status=row["status"],
                timestamp=row["timestamp"],
            )
    

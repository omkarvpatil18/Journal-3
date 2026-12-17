"""mock_erp.py -- a simulated ERP system for the RPA proof of concept.

Stands in for the ERP transactions an RPA bot would use (production
orders and routings, machine master data, event notifications, schedule
update). JSON-backed, in memory. Not a commercial ERP system.
"""
import copy, itertools, json


class MockERP:
    def __init__(self, orders, machines, schedule, notifications, fail_writes=0):
        self.orders = orders            # {job: [(op, machine, duration), ...]}
        self.machines = machines        # {machine: {"criticality": w}}
        self.schedule = schedule        # {"version": n, "sequences": {m: [ops]}}
        self.notifications = notifications
        self._fail_writes = fail_writes # simulate transient write failures
        self._doc = itertools.count(4500001)
        self.posted = []
        self.history = {schedule["version"]: copy.deepcopy(schedule)}

    # ---- read transactions (A1) ----
    def read_orders(self):          return copy.deepcopy(self.orders)
    def read_machine_master(self):  return copy.deepcopy(self.machines)
    def read_schedule(self, version=None):
        return copy.deepcopy(self.history[version] if version else self.schedule)
    def read_open_notifications(self):
        return [n for n in self.notifications if n["status"] == "open"]

    def close_notification(self, nid, status):
        for n in self.notifications:
            if n["id"] == nid:
                n["status"] = status

    # ---- write transaction (A6) ----
    def write_schedule(self, sequences, reason):
        if self._fail_writes > 0:                 # transient system error
            self._fail_writes -= 1
            raise ConnectionError("ERP not reachable (simulated)")
        self.schedule = {"version": self.schedule["version"] + 1,
                         "sequences": copy.deepcopy(sequences)}
        self.history[self.schedule["version"]] = copy.deepcopy(self.schedule)
        doc = next(self._doc)
        self.posted.append({"doc": doc, "version": self.schedule["version"], "reason": reason})
        return doc

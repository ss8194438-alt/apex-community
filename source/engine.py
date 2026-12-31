"""APEX Community lab. Fixed fictional inputs, no tool execution or remote calls."""
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from threading import RLock
from time import monotonic

CLIENTS = {"store-a": "Neem Retail", "gym-b": "Orbit Fitness", "school-c": "Riverbend School"}
ROLES = ("Manager", "Monitor", "Backup", "Access", "Reporter")
RULES = {
    "backup_failed": ("Backup", "Backup failed", "Confirm the last successful restore point. Data loss is unconfirmed."),
    "access_changed": ("Access", "Access changed", "Match the change to an approved request. Escalate if unmatched."),
    "no_telemetry": ("Monitor", "No telemetry", "Check the reporting source. Security status is unknown."),
}
LIMIT = 64

class Denied(Exception):
    pass

def require(condition):
    if not condition:
        raise Denied("Operation unavailable in this scope")

@dataclass(frozen=True)
class Worker:
    uid: str
    tenant: str
    role: str
    supervisor: str
    status: str = "active"
    version: int = 1

@dataclass
class Space:
    staff: dict
    events: dict = field(default_factory=dict)
    queue: list = field(default_factory=list)
    findings: dict = field(default_factory=dict)
    reviews: dict = field(default_factory=dict)
    audit: list = field(default_factory=list)
    closed: bool = False

def make_space(tenant):
    workers = {}
    for role in ROLES:
        uid = tenant + "/" + role
        boss = "APEX" if role == "Manager" else tenant + "/Manager"
        workers[role] = Worker(uid, tenant, role, boss)
    return Space(workers)

def checksum(values):
    return sha256(json.dumps(values, separators=(",",":")).encode()).hexdigest()

class Lab:
    """One local operator, scoped worker calls and serialized dispatch."""
    def __init__(self):
        self.spaces = {t: make_space(t) for t in CLIENTS}
        self.lock = RLock()
        self.stopped = True
        self.epoch = 0

    def _log(self,t,who,event):
        space = self.spaces[t]
        log = space.audit
        if len(log) >= 512:
            self.stopped = True
            raise Denied("History full. Restart the fictional lab.")
        stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        row = (t, len(log)+1, stamp, who, event, log[-1][-1] if log else "start")
        log.append(row + (checksum(row),))

    def intact(self,t):
        last = "start"
        for i, row in enumerate(self.spaces[t].audit,1):
            if len(row)!=7 or row[0]!=t or row[1]!=i or row[-2]!=last or checksum(row[:-1])!=row[-1]:
                return False
            last=row[-1]
        return True

    def stop(self):
        with self.lock:
            self.stopped = True
            self.epoch += 1
            for s in self.spaces.values():
                s.queue.clear()
            for t in self.spaces:
                self._log(t,"operator","Emergency stop. Pending jobs cleared")

    def start(self):
        with self.lock:
            require(self.stopped and all(self.intact(t) for t in CLIENTS))
            self.epoch += 1
            for t,s in self.spaces.items():
                if not s.closed:
                    self._log(t,"operator","Local simulation started")
            self.stopped = False

    def _scope(self,t):
        require(t in CLIENTS and not self.stopped and not self.spaces[t].closed)
        if not self.intact(t):
            self.stopped=True
            raise Denied("Audit mismatch. Review required.")
        return self.spaces[t]

    def _check(self,t,worker,role):
        s=self._scope(t)
        require(role in ROLES and isinstance(worker,Worker) and worker.tenant==t and
                s.staff[role] is worker and worker.status=="active" and s.staff["Manager"].status=="active")
        return s

    def lifecycle(self,t,role,status):
        with self.lock:
            s=self._scope(t)
            require(role in ROLES)
            old=s.staff[role]
            transitions={"active":{"suspended"}, "suspended":{"active","retired"}}
            require(status in transitions.get(old.status,set()))
            self._log(t,"operator",role+" changed to "+status)
            s.staff[role]=replace(old,status=status,version=old.version+1)
            s.queue.clear()

    def offboard(self,t):
        with self.lock:
            s=self._scope(t)
            self._log(t,"operator","Fictional client offboarded")
            s.closed=True
            s.queue.clear()
            s.staff={r:replace(w,status="retired",version=w.version+1) for r,w in s.staff.items()}

    def enqueue(self,t,manager,events):
        with self.lock:
            s=self._check(t,manager,"Manager")
            require(type(events) is list and len(events)<=LIMIT and not s.queue)
            staged=dict(s.events)
            for e in events:
                require(type(e) is dict and set(e)=={"tenant","id","kind"} and e["tenant"]==t)
                key=e["id"]
                kind=e["kind"]
                require(type(key) is str and key.isascii() and key.isdigit() and 1<=len(key)<=12)
                require(kind in ("backup_failed","access_changed") and staged.get(key,kind)==kind)
                staged[key]=kind
            require(len(staged)<=LIMIT)
            self._check(t,s.staff["Monitor"],"Monitor")
            todo=[]
            for key,kind in (staged or {"gap":"no_telemetry"}).items():
                if key in s.findings: continue
                role=RULES[kind][0]
                worker=s.staff[role]
                self._check(t,worker,role)
                todo.append((self.epoch,worker,key,kind,monotonic()+30))
            self._log(t,manager.uid,f"{len(todo)} queued, {len(events)-len(staged)+len(s.events)} repeats ignored")
            if staged:
                s.findings.pop("gap",None)
                s.reviews.pop("gap",None)
            s.events=staged
            s.queue=todo

    def step(self,t):
        with self.lock:
            s=self._scope(t)
            if not s.queue: return False
            epoch,worker,key,kind,expires=s.queue[0]
            self._check(t,worker,RULES[kind][0])
            require(epoch==self.epoch and monotonic()<expires)
            self._log(t,worker.uid,"Review requested for "+key+" / "+kind)
            s.findings[key]=kind
            s.reviews[key]="pending"
            s.queue.pop(0)
            return True

    def review(self,t,key,choice):
        with self.lock:
            s=self._scope(t)
            require(s.reviews.get(key)=="pending" and choice in ("acknowledged","escalated"))
            self._log(t,"demo operator",key+" "+choice+" (simulation only)")
            s.reviews[key]=choice

    def report(self,t,reporter):
        with self.lock:
            s=self._check(t,reporter,"Reporter")
            require(not s.queue and s.findings)
            rows=[(key,kind,s.reviews[key]) for key,kind in s.findings.items()]
            self._log(t,reporter.uid,"Prepared scoped report")
            return rows

    def simulate(self,events):
        require(type(events) is list and len(events)<=LIMIT and all(
            type(e) is dict and e.get("tenant") in CLIENTS for e in events))
        for t,s in self.spaces.items():
            if s.closed or any(w.status!="active" for w in s.staff.values()): continue
            self.enqueue(t,s.staff["Manager"],[e for e in events if e["tenant"]==t])
            while self.step(t): pass



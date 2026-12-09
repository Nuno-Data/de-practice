# ACID and Transactions

## Summary

A transaction groups operations into one unit. **ACID** describes guarantees that keep the unit reliable.

## Key Concepts

| Property | Meaning |
|---|---|
| Atomicity | All changes happen or none do |
| Consistency | Defined rules remain valid |
| Isolation | Concurrent work does not interfere beyond the chosen level |
| Durability | Committed changes survive the failures covered by the system |

- A **savepoint** allows part of a transaction to be rolled back
- Keep transactions short
- ACID consistency is different from consistency in CAP

## Deep Dive

**A transaction is a promise about failure**

Transfer 100 euros: subtract from A, add to B. If the process dies between the two, money disappears. A transaction promises that both happen or neither. Without it, every program would need to foresee every crash at every line. That is the real value: you reason about the successful case, and the database handles the rest.

**Atomicity**

All or nothing, inside one database. It does not cover an email sent, a file written or a message published in the middle. This limit is the cause of many incidents: the database rolled back, but the customer received the confirmation.

**Consistency**

The database moves from one valid state to another, according to constraints you declared. It only knows the rules that you gave it. If you never declared that a balance must be nonnegative, a negative one is consistent. The C depends on you.

**Isolation**

Transactions that run at the same time should not disturb each other. Full isolation is expensive, so databases offer levels. The default in most is weaker than people believe. This is the letter with most real bugs.

**Durability**

After commit, the change survives a crash. It normally means that the log has reached stable storage, perhaps on more than one machine. Settings can weaken it for speed: asynchronous commit may lose the last moments. And durable is not the same as backed up: a deleted table is durably deleted.

**How atomicity works inside**

The log records changes before the pages are written. On rollback, the database uses old versions or undo information. After a crash it repeats committed work and ignores or undoes the rest. Nothing magical, only careful order: log first, data later.

**Short transactions**

A transaction holds locks and prevents cleanup. Do not call an API, wait for a user or process a file inside one. Prepare first, then open the transaction, write, commit. For large changes use batches with a recorded position, and make each batch repeatable, so a failure in the middle does not mean starting over.

**The unknown outcome**

The connection fails during commit. Did it happen? You cannot know from the client. Use a unique operation ID, stored in the same transaction. On retry, the database finds it and does nothing. This combines transactions with idempotency, and is what interviewers want to hear.

**Two systems: no shared transaction**

Write to the database and publish to Kafka. Any order can fail in between. Two-phase commit coordinates both, but blocks when the coordinator fails and is rarely supported. The outbox pattern writes the event into a table in the same transaction, and a separate process publishes it at least once. The consumer removes duplicates. For long business processes, a saga uses a sequence of local transactions with compensating actions, such as refund for charge. Compensation is not rollback: others may have seen the intermediate state.

**ACID in lakehouses and warehouses**

| System | Typical scope |
|---|---|
| PostgreSQL | Many tables, many rows |
| Delta or Iceberg | Usually one table per commit |
| Kafka transactions | Topics and offsets in Kafka |
| DynamoDB | Limited number of items |
| BigQuery | Multi-statement transactions, with limits |

Always ask about scope: ACID for what, and across what? Some catalogs and platforms now add transactions over several tables, so check yours.

**Optimistic concurrency**

Table formats let writers work without locks, and check at commit if someone else changed the same files. If so, one must retry. It is efficient with few conflicts and poor when many jobs update the same part. Partition the work so they touch different files.

**Retry after an unknown commit**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE account(id TEXT PRIMARY KEY, balance INT CHECK (balance >= 0));
CREATE TABLE done(op TEXT PRIMARY KEY);
INSERT INTO account VALUES ('A', 100), ('B', 0);
""")

def transfer(op, amount):
    try:
        with db:
            db.execute("INSERT INTO done VALUES (?)", (op,))
            db.execute("UPDATE account SET balance = balance + ? WHERE id = 'B'", (amount,))
            db.execute("UPDATE account SET balance = balance - ? WHERE id = 'A'", (amount,))
        return "applied"
    except sqlite3.IntegrityError as error:
        return "rejected: " + str(error).split(" ")[0]

print(transfer("op1", 60), transfer("op1", 60), transfer("op2", 60))
print(db.execute("SELECT * FROM account").fetchall())
db.close()
```

**Output:** applied, rejected: UNIQUE, rejected: CHECK, and balances A 40 and B 60. In the third call B had already been increased, and the rollback removed it.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Relational transactions | RDS, Aurora | Cloud SQL, AlloyDB |
| Distributed SQL transactions | Aurora DSQL | Spanner |
| NoSQL transactions | DynamoDB transactions | Firestore transactions |
| Warehouse transactions | Redshift | BigQuery multi-statement transactions |

## Examples

**Roll back a failed transfer**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
db.executemany("INSERT INTO accounts VALUES (?, ?)", [(1, 100), (2, 50)])
db.commit()

try:
    with db:
        db.execute("UPDATE accounts SET balance = balance + 200 WHERE id = 2")
        db.execute("UPDATE accounts SET balance = balance - 200 WHERE id = 1")
except sqlite3.IntegrityError:
    print("rolled back")
print(db.execute("SELECT balance FROM accounts ORDER BY id").fetchall())
```

**Output:** rolled back, then [(100,), (50,)]

**Use a savepoint**

```sql
CREATE TABLE items (id INTEGER);
BEGIN;
INSERT INTO items VALUES (1);
SAVEPOINT before_second;
INSERT INTO items VALUES (2);
ROLLBACK TO before_second;
INSERT INTO items VALUES (3);
COMMIT;
SELECT id FROM items ORDER BY id;
```

**Result:** 1, 3

**Transactional outbox**

```sql
CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE outbox (event_id TEXT PRIMARY KEY, body TEXT, published INTEGER DEFAULT 0);
BEGIN;
INSERT INTO orders VALUES (10, 50);
INSERT INTO outbox (event_id, body) VALUES ('e1', '{"order_id":10}');
COMMIT;
SELECT event_id, body FROM outbox WHERE published = 0;
```

**Result:** e1 is ready to publish. Consumers still need to handle duplicate delivery.

## Common Pitfalls

- Calling an external service while holding a transaction open
- Assuming a database transaction also covers a message queue
- Retrying an uncertain commit without idempotency
- Forgetting to handle rollback errors

## Interview Questions

**1. Explain ACID.**

Atomicity, consistency, isolation and durability.

**2. Why use an outbox?**

To save a business change and its event intent in one transaction.

**3. What is a savepoint?**

A point inside a transaction to which work can be rolled back.

## Interview Answers in Depth

**Explain ACID with a concrete example.**

**Strong answer:** In a transfer, atomicity means both updates or none, consistency means declared rules such as no negative balance hold, isolation means a concurrent report does not see half of it, according to the level, and durability means it survives a crash after commit. Then I mention limits: external effects are not included, and the default isolation may be weak.

**Trap:** explaining consistency as replicas being equal. That is the C of CAP.

**How do you update a database and publish an event reliably?**

**Strong answer:** I use a transactional outbox: the business change and the event row commit together. A relay or change data capture publishes with at-least-once delivery, and consumers are idempotent. I monitor the age of unpublished rows.

**Follow-up: why not publish first?** The transaction may fail, and an event for something that never happened exists.

**How do you delete 500 million rows safely?**

**Strong answer:** In batches by key or by dropping partitions, with short transactions, recorded progress and pauses for replication and cleanup. I check foreign keys and indexes, test a restore, and compare counts. If most rows go, I may copy the rest to a new table and switch.

## Links

- Isolation Levels and Locking
- Idempotency and Reprocessing

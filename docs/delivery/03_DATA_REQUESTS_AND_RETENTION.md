# Data requests, retention and deletion

Status: NEEDS PROFESSIONAL REVIEW
Retention periods are open (C-010). The app never deletes client data by itself.

## Data request (access, correction, export, deletion)

1. Record a Data request (Admin > Governance > Data requests).
2. Check authority: is the requester the client's named contact, or a data subject through the client? Record how you checked.
3. Scope it: which data assets, which records.
4. Derrick approves.
5. A human performs the export, correction or deletion outside the app (or deletes records in the admin) and records exactly what was done.
6. Close with a note to the requester (sent by a human).

## Retention review (monthly)

Open `/retention/`. For each asset past its date: return, delete or extend (with the client's written agreement). Record the decision as a data request. Assets without a retention date block a real pilot from starting.

## Backups

Backups contain client data. Keep them encrypted, off-laptop, and apply the same retention. When a client's data is deleted, note that it remains in older backups until they expire, and tell the client that.

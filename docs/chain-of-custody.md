# Chain of Custody (MVP)

The goal is to show professional DFIR practice:

1) **Evidence intake**:
   - Evidence ZIP uploaded via API.
2) **Hashing**:
   - API computes SHA-256 and stores it with the Evidence record.
3) **Storage**:
   - Blob stored in MinIO with immutable key.
4) **Validation**:
   - Worker recomputes SHA-256 during processing and logs mismatch to AuditLog.
5) **Audit log**:
   - Every stage writes `AuditLog` entries.

Future improvements:
- Signed manifests (hash list), timestamping, append-only audit store, and role-based access.

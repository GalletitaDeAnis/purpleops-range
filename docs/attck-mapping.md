# ATT&CK Mapping (Safe Scenarios)

Scenarios are **benign** and generate synthetic logs only.

## S01 Auth anomaly
- ATT&CK:
  - T1110 (Brute Force) — *simulated via failure burst flag*
  - T1078 (Valid Accounts) — *contextual*

## S02 Persistence simulation
- ATT&CK:
  - T1053.005 (Scheduled Task/Job: Scheduled Task)
  - T1547 (Boot or Logon Autostart Execution) — *future extension*

## S03 Discovery simulation
- ATT&CK:
  - T1082 (System Information Discovery)
  - T1087 (Account Discovery)

## S04 Exfil simulation
- ATT&CK:
  - T1041 (Exfiltration Over C2 Channel) — *simulated outbound spike marker*

Rules in `packages/detection/detection/rules/` reference tags like `attack.t1110`.

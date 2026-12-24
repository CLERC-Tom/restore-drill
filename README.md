# Restore Drill

A service came back in 24 minutes, within its 30-minute recovery target. Its restored data stopped eight minutes before the outage. With a five-minute data loss budget, the exercise missed its second target by three minutes.

Restore Drill evaluates both targets from one JSON record. It runs offline with Python 3.11 or later and uses only the standard library.

## Reproduce the result

```sh
python3 -m unittest -v
python3 drill.py example.json
```

The [fictional exercise](example.json) intentionally exits with code 1.

| Objective | Measurement | Target | Observed | Overrun |
| --- | --- | ---: | ---: | ---: |
| Recovery time (RTO) | Outage to validated service recovery | 30 min | 24 min | 0 min |
| Recovery point (RPO) | Last recovered data point to outage | 5 min | 8 min | 3 min |

Change `rpo_s` to 480 to reproduce a passing exercise exactly at the limit.

## Input contract

Supply three ISO 8601 timestamps with explicit UTC offsets or Z. The tool converts them to UTC before subtracting them, including across daylight saving changes.

- `recovered_through` is the latest point through which restored data is known to be complete.
- `outage` marks the start of service disruption.
- `validated` marks successful service validation after recovery.
- `rto_s` and `rpo_s` are non-negative integer limits in seconds.

The timestamps must follow the order above. Duplicate, missing and unexpected fields are rejected.

## Automation

Valid records produce JSON on standard output with actual, target and excess seconds per objective. Exit 0 means both targets were met. Exit 1 means at least one target was missed. Exit 2 indicates bad input and sends diagnostics to standard error.

This tool evaluates supplied measurements. It does not access backups, restore data or verify the operator’s evidence.

## From remote access to recovery testing

[Remote access](https://github.com/CLERC-Tom/Personnal_VPN_Tunnel) → [FinSec-Auditor](https://github.com/CLERC-Tom/Finsec-Auditor) → [Evidence Ledger](https://github.com/CLERC-Tom/evidence-ledger) → **Restore Drill**

A recent exercise can still miss a recovery target. In this example, record December 24 as the observation date in [Evidence Ledger](https://github.com/CLERC-Tom/evidence-ledger) and keep the overrun of three minutes in the drill report. The inventory tracks how recent the evidence is, regardless of the result.

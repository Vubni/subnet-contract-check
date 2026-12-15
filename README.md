# Subnet Contract Check

A read-only preflight for developers using Chutes (Bittensor SN64). Before you change a production model, check whether the live catalog still advertises a route matching your context window, modalities, structured-output support and budget. Compare captures to distinguish disappearance, price changes and capability drift.

This is developer tooling, best aligned with **Developer Tools & Infrastructure**. It checks the public catalog, not inference quality, miner behavior, on-chain state, uptime or actual bills. No calls to inference, wallet, transactions, secrets, or hosting services are needed. Date and latency in included evidence refer to one cloud-side sample, not a network-wide SLA.

## Run (Python 3.10+, standard library)

```sh
python -m unittest -v test_contract
python contract_check.py --capture catalog.json --json report.json --html report.html
python contract_check.py --baseline catalog.json --html drift.html
```

Open the HTML file locally. Exit 0 means the catalog passed the checks and has a matching route; exit 1 also produces a report. A price estimate is computed from token counts in `policy.json` and prices **advertised** by Chutes; caches and actual charges are not simulated. Use `models` in the policy to pin acceptable model IDs instead of allowing an unreviewed route.

## Reproducible checkpoint evidence

```sh
python contract_check.py --input chutes-live-catalog.json --html replay.html
python contract_check.py --input simulated-drift.json --baseline chutes-live-catalog.json --json failed.json
```

The second command is expected to **exit 1**. The intentionally modified fixture removes all candidates matching the default policy; it is not an observed Chutes incident. Original measurements are in `live-report.json`. Screens in the accompanying walkthrough were generated from those actual reports. The source catalog is public; no user or provider credentials are bundled.

Official references: [Chutes model inference](https://chutes.ai/inference/), [Chutes SN64](https://bittensor.ai/subnets/64), [HackQuest](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon).

[Watch the 25-second walkthrough](demo.mp4).

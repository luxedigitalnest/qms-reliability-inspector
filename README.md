# QMS Testnet Reliability Inspector — public proof of concept

Purpose: distinguish documented network identity from direct evidence; classify a timestamped explorer-head comparison without presenting it as chain-wide health.

## Demo

The static [sample report](https://luxedigitalnest.github.io/qms-reliability-inspector/) is a historical read-only demonstration, not a live feed.

## Run (Python standard library only)
```
python inspector.py
python inspector.py captured_observation.json
python -m unittest -v
```
The CLI is deliberately offline: a JSON fixture is the only input. No requests, credentials, wallets, signers, transactions, dependency installation or paid APIs. A caller can pass a JSON fixture using stdin (`python inspector.py -`). Use a current evaluation timestamp for current freshness assessment; the default historical fixture retains its original evaluation timestamp to avoid falsely presenting archived evidence as live.

## Evidence (captured on 26 Dec 2026)
Official documentation: https://docs.qms.finance/for-developers/network-and-rpc/
Expected chain ID: 19480 (0x4c18), not independently verified. Earlier direct eth_chainId probes returned HTTP 403 (not retried by this project).
Official explorer: https://testnet.qmsscan.io/api?module=block&action=eth_block_number
Observed heights 224702 and 224704 on 2026-12-26 14:28:33.980517 and 14:28:46.220017 UTC, with HTTP 200 and 377/239 ms reported request latency. The input fixture preserves these facts. The classifier reports progressed explorer head while direct RPC remains unavailable and chain identity unverified.

## Classification
Expected vs verified/reported chain ID, available/unavailable/invalid response, progressing/no progress/regression/stale/invalid explorer data. Staleness uses a 120-second sample-age cutoff relative to explicit evaluation time. Results do not imply block finality, network-wide uptime, reward, commercial adoption or investment recommendation. Single explorer head measurements cannot establish chain ID. Next: verify direct RPC only when authorized access becomes available; add independent endpoints and user feedback. This is a public preview of the existing offline prototype. The QMS Builder application is being prepared; no final submission or on-chain deployment is asserted.

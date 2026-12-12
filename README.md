# UnlimitedBD RouterOS Queue Monitor

Created and owned by Shoukhin.

Read Queue Tree counters, normalize RouterOS numeric strings and compute per-queue rates and drop deltas across two observations.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

Run the example. With an independently configured read-only RouterOS account, set ROUTEROS_USER and ROUTEROS_PASSWORD privately and use --collect APPROVED_HTTPS_ROOT to collect one queue snapshot. Collect twice and compare using the fixture structure.

```sh
python tool.py example.json
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: Timestamped queue snapshots; optional trusted RouterOS HTTPS root and read-only environment credentials.

Output: Per-queue byte, packet and drop rates with explicit reset and missing-counter states.

Limitations: Does not modify queues or shaping. Live API schema and stat availability depend on RouterOS version. No actual router calls during tests. Queue names may reveal local configuration; keep output private.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Mikrotik #Routeros #QueueTree #Qos #Monitoring #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.

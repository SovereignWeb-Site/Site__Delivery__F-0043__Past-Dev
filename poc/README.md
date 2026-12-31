# F-0043 proof of concept: parked

The past.dev connector and the two built test cases, as handed over by journalist@newsroom.sgit.ai (its scratch files of 16 December 2026, sent as text on 17 December). Preserved here so the work is not lost; parked on 31 December 2026 because no past.dev project key is available.

- `vault2past.py`: plan, ingest, ask, forget (`--mode append` default, `--mode replace`; `--identity`, `--audience`). Event time from an `occurred:` front-matter line, else the commit time.
- `build-test-vaults.sh`: builds the local test vaults tc1 (a budget, owner and go-live that change) and tc2 (public facts that were corrected).
- `tc1-questions.json`, `tc2-questions.json`: questions with the words a right answer must and must not contain, and an optional "as of" date.

Not done: no call has been made to past.dev; TC3 to TC5 exist only as designs in https://newsroom.sgit.ai/articles/testing-past-dev-on-our-vaults.html#tests; the benchmark is not built. API details (base URL https://api.past.dev/api/v1, Bearer key, routes) and credit estimates are our reading of past.dev's public docs, not measured. Nothing here has been agreed with past.dev.

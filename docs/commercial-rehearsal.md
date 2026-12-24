<!-- coderabbit-ai-generated:v1 -->

# Micro Web commercial rehearsal

This local operator exercise reads a retained, synthetic-authorized U06 Web build. It never calls a payment provider, dispatches a worker or serves a download. The sample amount (100 USD minor units) is test data. No advertising, credentials or customer data.

From the Factory checkout, using the previously retained [Proof World record](MAX-NATIVE-FIRST-PARTY-WEB-MANUFACTURING-001.md) and a trusted evidence directory:

```sh
PYTHONPATH=src python3 -m tools.commercial_rehearsal \
  "$EVIDENCE/proof-world-web-qualification.json" \
  1a2d8c6c2d6af32d1892c2926989a09cde0ec6ba498b3d37c1d81b497678d0ae \
  "$EVIDENCE/proof-world-web.zip"
PYTHONPATH=src:tests python3 -m unittest -v test_commercial_rehearsal
```

Use an independently retained qualification hash, never one computed from a submitted record at intake. The tool verifies the package, reports U06 gaps and connection discrepancies, and exercises checkout → simulated payment → local byte read → simulated delivery → full refund. Replay the ordered event list with `reconcile(offer, events)`. Identical event retries are ignored. A conflicting event, price, currency or release fails. Refunds remove future simulated access; they cannot recall bytes already delivered. This is an in-memory rehearsal without durable state, concurrency control, partial refunds or customer identity. Never connect this module to live events.

## Release handoff

1. Obtain a separate product repository, rights and U01 source snapshot for each product. Record Micro manufacturing separately from the MAX-GAMES capability classification. Verify [AUTH-0 through AUTH-2](governance/manufacturing-authorization-policy.md) and current scoped Governor decisions. Portal Runner remains on hold.
2. Require an explicitly reviewed U02 recipe for the exact source and U03 Web build. The fixture-only static adapter and Proof World pin do not admit arbitrary product scripts. Keep U04 and U05 native branches independent. Require U06 security, privacy, accessibility, compatibility, performance, licenses, version recovery and product-specific checks; games also need human playtesting. Retain Gate A separately from authorization.
3. Require an approved merchant, offer version, terms, currency, price, refund policy, support owner, host and exact AUTH-3/4 permissions. Bind publication evidence to destination, release and artifact. Reconcile Gate B with the destination response, never the package alone.
4. Require independently verified payment and settlement evidence. Match merchant, live mode, order, customer entitlement, offer, version, amount and currency. Never deliver from a redirect alone. Deduplicate provider events durably and atomically record delivery attempts. Reconcile captured, refunded, disputed and settled amounts separately per currency. Retain support and refund receipts. A simulated balance is never revenue.
5. For maintenance, preserve prior immutable releases, qualify each update anew, test restore and rollback, and confirm entitlement continuity. A new build cannot inherit the earlier authorization.
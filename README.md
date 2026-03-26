# Agent Tool-Integration Audit Replay Pipeline

A CLI tool for generating deterministic audit replays of agent-tool integrations. It connects ledger data, contract schemas, and optional sandbox execution into a single repeatable audit artifact.

## What It Does

1. Accepts an agent ledger (tool call records) and a tool contract (schema)
2. Filters calls by agent ID, run IDs, or time window
3. Validates each tool call against the contract schema (required arguments, type checking)
4. Optionally executes calls in a sandbox environment using an external replayer
5. Generates a comprehensive audit report with pass/fail status and violations

## Installation

No installation required. Requires Python 3.8+ with standard library.

## Usage

```bash
# Basic validation-only audit (dry-run)
python3 main.py --ledger ledger.json --contract contract.json --output audit.json

# Filter by agent ID
python3 main.py --ledger ledger.json --contract contract.json --agent-id agent_123 --output audit.json

# Filter by specific run IDs
python3 main.py --ledger ledger.json --contract contract.json --run-ids run_abc run_def --output audit.json

# Filter by time window (ISO format)
python3 main.py --ledger ledger.json --contract contract.json --time-window "2025-01-01T00:00:00Z/2025-01-31T23:59:59Z" --output audit.json

# Execute in sandbox (if sandbox replayer is available)
python3 main.py --ledger ledger.json --contract contract.json --mode execute-sandbox --output audit.json

# With custom output path
python3 main.py --ledger ledger.json --contract contract.json --output reports/audit_2025.json
```

## Input Formats

**Ledger JSON** must contain a `tool_calls` or `calls` array. Each call object should have:
- `call_id` (optional but recommended)
- `tool_name` (the tool identifier)
- `arguments` (object with arguments)
- `timestamp` (ISO format, optional for filtering)
- `run_id` (optional, for filtering)
- `metadata.agent_id` (optional for filtering)

**Contract JSON** can be in one of these formats:
- Single tool spec: `{"name": "echo", "parameters": {...}, "returns": {...}}`
- Multiple tools (mapping): `{"echo": {...}, "add": {...}}`
- Registry format: `{"tools": {"echo": {...}, "add": {...}}}`

## Output Report

The generated audit report is a JSON file with:
- `metadata`: generation timestamp, counts, dry_run flag, etc.
- `summary`: total calls, passed, failed, violations
- `results`: per-call status including:
  - `status`: "passed" or "failed"
  - `error` / `error_type`: if failed (missing_contract, schema_violation)
  - `validation_errors`: if schema validation fails

If `--mode execute-sandbox` is used and the sandbox replayer is available, the report will include extended results from the replayer and an `audit_metadata` entry.

## Return Codes

- `0`: All calls passed (no failures)
- `1`: One or more calls failed validation or execution
- `2`: Error (invalid input, missing files, etc.)

## Sandbox Integration

When `--mode execute-sandbox` is specified, the tool attempts to invoke the sandbox replayer at `../create-a-tool-call-sandbox-replayer-for/main.py`. If found, it delegates the replay to that tool for full execution and side-effect detection. If not found or if it fails, it falls back to dry-run validation only.

## Limitations

- Contract validation is limited to required field presence and basic type checking (string, integer, number, boolean, object, array). No complex schema validation.
- Time window filtering uses ISO 8601 format with timezone support (Z or offset).
- The tool is designed for deterministic replay; non-deterministic tool outputs may cause false positives in idempotency checks when using a full replayer.

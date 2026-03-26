# Step 1: Create CLI for Audit Replay Pipeline

**File to create:** `main.py`
**Estimated size:** ~200 lines

## Instructions

Write a Python script that implements a CLI for the audit replay pipeline. The CLI should accept the following arguments: (1) agent ID or agent toolchain manifest, (2) time window or specific run IDs, (3) integration-contract version(s) to target, (4) replay mode (dry-run vs execute-in-sandbox). The script should parse these arguments and prepare the environment for the next steps. BUDGET: ≤50 LOC, 1 file only.

## Verification

Run: `python3 main.py --help`

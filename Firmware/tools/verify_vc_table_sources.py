# SPDX-License-Identifier: GPL-3.0-or-later
"""Check embedded tables against recovered preferred generator without changing tables."""
from pathlib import Path
import re
from generate_vc_gate_table import generate

def table(text):
    matches = re.findall(r"inline constexpr GateTableEntry gate_table\[gate_table_size\]\s*=\s*\{(.*?)\n\s*\};",text,re.S)
    if len(matches) != 1:
        raise ValueError("Expected exactly one gate table")
    rows = [re.sub(r"\s+","",line) for line in matches[0].splitlines() if line.strip()]
    if len(rows) != 2001:
        raise ValueError(f"Expected 2001 table entries; got {len(rows)}")
    return rows

def main():
    firmware = Path(__file__).resolve().parents[1]
    expected = table(generate())
    for name in ("Spikeling_V2","Spikeling_V2.5","Spikeling_V3"):
        path = firmware / name / "VoltageClamp_functions.h"
        if table(path.read_text(encoding="utf-8-sig")) != expected:
            raise SystemExit(f"Gate table differs: {name}")
        print(f"PASS {name}: 2,001 embedded entries match recovered generator (whitespace-normalized literals)")
if __name__ == "__main__":
    main()

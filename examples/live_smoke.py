"""Opt-in test for a disposable LiveFixed.ft open in the real desktop app."""
import json
import sys
import tempfile
from pathlib import Path

from ftgateway.live import session, write_field
from ftgateway.project import ProjectError


def smoke(port):
    with session(port) as call, tempfile.TemporaryDirectory() as tmp:
        records = call()
        (ws,) = [r for r in records if any(b["type"] == "motor_set_speed" for b in r["blocks"])]
        (number,) = [b for b in ws["blocks"] if b["id"] == "mathNumber00000001"
                     and b["fields"].get("NUM") == 250]
        args = (ws["id"], number["id"], "NUM")
        path = Path(tmp) / "before.json"
        path.write_text(json.dumps(records), encoding="utf8")
        write_field(call, "edit", *args, "250", "320")
        try:
            if "320" not in next(r["xml"] for r in call() if r["id"] == ws["id"]):
                raise AssertionError("Edit did not persist")
            try:
                write_field(call, "edit", *args, "250", "320")
            except ProjectError as exc:
                if "Stale" not in str(exc):
                    raise
            else:
                raise AssertionError("Expected stale write rejection")
        finally:
            write_field(call, "restore", *args, "320", path)
        if call() != records:
            raise AssertionError("Unexpected workspace changes")
        print("Edit, stale-write rejection and field restore passed")


if __name__ == "__main__":
    smoke(int(sys.argv[1]))

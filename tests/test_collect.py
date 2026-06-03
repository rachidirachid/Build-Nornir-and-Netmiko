from pathlib import Path

from nornir.core.exceptions import NornirSubTaskError

from collect import parse_args, write_results, base_dir, resolve_path


class FakeResultItem:
    def __init__(self, result=None, exception=None, failed=False):
        self.result = result
        self.exception = exception
        self.failed = failed


class FakeMultiResult(list):
    @property
    def failed(self):
        return any(item.failed for item in self)

    @property
    def exception(self):
        for item in self:
            if item.failed:
                return item.exception
        return None


def test_parse_args_defaults():
    args = parse_args([])
    assert args.devices == "devices.csv"
    assert args.commands_dir == "commands"
    assert args.outdir == "out"
    assert args.workers == 10
    assert args.timeout == 30
    assert args.verbose is False


def test_parse_args_overrides():
    args = parse_args(["--devices", "d.csv", "--workers", "4", "--timeout", "60", "--verbose"])
    assert args.devices == "d.csv"
    assert args.workers == 4
    assert args.timeout == 60
    assert args.verbose is True


def test_resolve_path_relative_joins_base_dir():
    # Un chemin relatif est résolu sous le dossier de collect.py / collect.exe
    assert resolve_path("devices.csv") == base_dir() / "devices.csv"


def test_resolve_path_absolute_is_unchanged():
    abs_path = Path("C:/tmp/x.csv") if Path("C:/").exists() else Path("/tmp/x.csv")
    assert resolve_path(str(abs_path)) == abs_path


def test_write_results_writes_files_and_summary(tmp_path):
    # Build a genuine NornirSubTaskError wrapper without triggering its heavy __init__
    wrapper = NornirSubTaskError.__new__(NornirSubTaskError)

    types_by_host = {"PE_OK": "ASR-920", "PE_KO": "ME-3600X"}
    agg = {
        "PE_OK": FakeMultiResult([FakeResultItem(result="PE_OK#show version\nX\n\n")]),
        # Real nornir ordering: wrapper NornirSubTaskError at index 0, real cause appended last
        "PE_KO": FakeMultiResult([
            FakeResultItem(exception=wrapper, failed=True),                        # wrapper at index 0
            FakeResultItem(exception=OSError("TCP connect timed out"), failed=True),  # real cause, last
        ]),
    }
    successes, failures = write_results(agg, types_by_host, tmp_path)

    assert successes == ["PE_OK"]
    assert failures and failures[0][0] == "PE_KO"
    ok_file = Path(tmp_path) / "ASR-920" / "PE_OK.txt"
    assert ok_file.read_text(encoding="utf-8") == "PE_OK#show version\nX\n\n"
    summary = (Path(tmp_path) / "_run_summary.txt").read_text(encoding="utf-8")
    assert "OK (1):" in summary
    assert "ECHECS (1):" in summary
    assert "PE_KO" in summary
    # Must report the real cause, not the opaque wrapper
    assert "TCP connect timed out" in summary
    assert "NornirSubTaskError" not in summary

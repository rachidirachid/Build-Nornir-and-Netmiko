import pytest

from collector.tasks import collect_commands


class FakeResult:
    def __init__(self, result):
        self.result = result


class FakeHost:
    def __init__(self, name, device_type):
        self.name = name
        self.data = {"type": device_type}


class FakeTask:
    """Imite l'API Nornir Task utilisée par collect_commands."""
    def __init__(self, host, outputs):
        self.host = host
        self._outputs = outputs
        self.calls = []

    def run(self, task, command_string, read_timeout):
        self.calls.append((command_string, read_timeout))
        return FakeResult(self._outputs[command_string])


def test_collect_commands_runs_each_command_and_assembles_output():
    host = FakeHost("PE_AGREB", "ASR-920")
    fake = FakeTask(host, {"show version": "A\n", "show inventory": "B\n"})
    commands_by_type = {"ASR-920": ["show version", "show inventory"]}

    text = collect_commands(fake, commands_by_type=commands_by_type, timeout=30)

    assert fake.calls == [("show version", 30), ("show inventory", 30)]
    assert text == "PE_AGREB#show version\nA\n\nPE_AGREB#show inventory\nB\n\n"


def test_collect_commands_raises_when_type_has_no_commands():
    host = FakeHost("PE_FES", "ME-3600X")
    fake = FakeTask(host, {})
    with pytest.raises(ValueError):
        collect_commands(fake, commands_by_type={"ASR-920": ["show version"]}, timeout=30)

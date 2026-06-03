import pytest

from collector.inventory import (
    resolve_platform,
    read_devices,
    build_inventory,
)


def test_resolve_platform_explicit_column_wins():
    row = {"type": "ASR-920", "platform": "cisco_xe"}
    assert resolve_platform(row) == "cisco_xe"


def test_resolve_platform_falls_back_to_type_mapping():
    assert resolve_platform({"type": "ASR-920", "platform": ""}) == "cisco_ios"
    assert resolve_platform({"type": "ME-3600X"}) == "cisco_ios"


def test_resolve_platform_unknown_type_defaults_to_cisco_ios():
    assert resolve_platform({"type": "INCONNU"}) == "cisco_ios"


def test_read_devices_parses_rows(tmp_path):
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        "hostname,ip,type,username,password\n"
        "PE_AGREB,10.0.0.1,ASR-920,admin,secret\n",
        encoding="utf-8",
    )
    devices = read_devices(csv_file)
    assert len(devices) == 1
    d = devices[0]
    assert d["hostname"] == "PE_AGREB"
    assert d["ip"] == "10.0.0.1"
    assert d["type"] == "ASR-920"
    assert d["username"] == "admin"
    assert d["password"] == "secret"
    assert d["platform"] == "cisco_ios"


def test_read_devices_raises_on_missing_columns(tmp_path):
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text("hostname,ip\nPE_A,10.0.0.1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_devices(csv_file)


def test_build_inventory_sets_host_attributes_and_groups():
    devices = [
        {"hostname": "PE_AGREB", "ip": "10.0.0.1", "type": "ASR-920",
         "username": "admin", "password": "secret", "platform": "cisco_ios"},
        {"hostname": "PE_FES", "ip": "10.0.0.2", "type": "ME-3600X",
         "username": "admin", "password": "secret", "platform": "cisco_ios"},
    ]
    inv = build_inventory(devices)
    assert set(inv.hosts) == {"PE_AGREB", "PE_FES"}
    h = inv.hosts["PE_AGREB"]
    assert h.hostname == "10.0.0.1"
    assert h.username == "admin"
    assert h.platform == "cisco_ios"
    assert h.data["type"] == "ASR-920"
    assert "ASR-920" in inv.groups
    assert "ASR-920" in [g.name for g in h.groups]

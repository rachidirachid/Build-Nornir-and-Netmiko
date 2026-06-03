from pathlib import Path

from collector.commands import (
    normalize_type,
    command_filename,
    load_commands_file,
    load_commands_by_type,
)


def test_normalize_type_lowercases_and_hyphenates():
    assert normalize_type("ASR-920") == "asr-920"
    assert normalize_type("ME-3600X") == "me-3600x"
    assert normalize_type("PE Route Reflector") == "pe-route-reflector"
    assert normalize_type("  Type.Avec.Points  ") == "type-avec-points"


def test_command_filename():
    assert command_filename("PE Route Reflector") == "pe-route-reflector.txt"


def test_load_commands_file_skips_blanks_and_comments(tmp_path):
    f = tmp_path / "asr-920.txt"
    f.write_text(
        "show version\n"
        "\n"
        "# un commentaire\n"
        "   show running-config   \n",
        encoding="utf-8",
    )
    assert load_commands_file(f) == ["show version", "show running-config"]


def test_load_commands_by_type_maps_existing_files_only(tmp_path):
    (tmp_path / "asr-920.txt").write_text("show version\n", encoding="utf-8")
    # Pas de fichier pour "ME-3600X"
    result = load_commands_by_type(tmp_path, ["ASR-920", "ME-3600X", "ASR-920"])
    assert result == {"ASR-920": ["show version"]}

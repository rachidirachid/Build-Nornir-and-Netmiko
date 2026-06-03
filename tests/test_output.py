from pathlib import Path

from collector.output import (
    format_block,
    assemble_device_output,
    output_path,
    write_device_output,
    write_summary,
)


def test_format_block_prefixes_prompt_and_trailing_blank_line():
    block = format_block("PE_AGREB", "show version", "Cisco IOS\nVersion 15.5\n")
    assert block == "PE_AGREB#show version\nCisco IOS\nVersion 15.5\n\n"


def test_assemble_device_output_concatenes_blocks_in_order():
    pairs = [("show version", "A"), ("show inventory", "B")]
    text = assemble_device_output("PE_FES", pairs)
    assert text == "PE_FES#show version\nA\n\nPE_FES#show inventory\nB\n\n"


def test_output_path_uses_type_subfolder():
    p = output_path("out", "ASR-920", "PE_AGREB")
    assert Path(p) == Path("out") / "ASR-920" / "PE_AGREB.txt"


def test_write_device_output_creates_folder_and_file(tmp_path):
    p = write_device_output(tmp_path, "ASR-920", "PE_AGREB", "contenu\n")
    assert Path(p).read_text(encoding="utf-8") == "contenu\n"
    assert Path(p).parent.name == "ASR-920"


def test_write_summary_lists_ok_and_failures(tmp_path):
    write_summary(tmp_path, ["PE_A", "PE_B"], [("PE_C", "timeout")])
    content = (Path(tmp_path) / "_run_summary.txt").read_text(encoding="utf-8")
    assert "OK (2):" in content
    assert "  PE_A" in content
    assert "ECHECS (1):" in content
    assert "  PE_C: timeout" in content

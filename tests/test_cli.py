import json
import subprocess
import sys

from disputeguard import cli


def test_cli_rules_only_json_output(tmp_path):
    evidence_file = tmp_path / "evidence.json"
    evidence_file.write_text(
        json.dumps({"avs_match": "matched", "cvv_match": "", "customer_history": "3 orders"})
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "disputeguard.cli",
            "check",
            str(evidence_file),
            "--reason-code",
            "10.4",
            "--deadline",
            "2099-01-01",
            "--json",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["verdict"] == "missing-required"
    assert any("CVV match" in item for item in payload["action_items"])


def test_cli_human_readable_output_contains_verdict(tmp_path, capsys, monkeypatch):
    # Run in-process (not a subprocess) so we can force isatty()=True and
    # exercise the human-readable branch — a piped subprocess is always
    # non-tty, which is the correct real-world behavior but not what this
    # test wants to exercise.
    evidence_file = tmp_path / "evidence.json"
    evidence_file.write_text(json.dumps({"avs_match": "matched"}))

    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    exit_code = cli.main(
        ["check", str(evidence_file), "--reason-code", "10.4", "--deadline", "2099-01-01"]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Verdict:" in captured.out

import subprocess


def test_installed_cli_displays_help() -> None:
    result = subprocess.run(
        ["agromonitoring", "--help"],
        capture_output=True,
        check=True,
        text=True,
        timeout=10,
    )

    assert "usage: agromonitoring" in result.stdout
    assert "Satellite-based agricultural monitoring" in result.stdout

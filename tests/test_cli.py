import subprocess


def test_installed_cli_displays_help() -> None:
    # Запускаем установленную команду и тем самым проверяем точку входа пакета.
    # При ненулевом коде выхода check=True сразу завершит тест с ошибкой.
    result = subprocess.run(
        ["agromonitoring", "--help"],
        capture_output=True,
        check=True,
        text=True,
        timeout=10,
    )

    assert "usage: agromonitoring" in result.stdout
    assert "Satellite-based agricultural monitoring" in result.stdout

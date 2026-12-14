"""Command-line entry point for AgroMonitoring."""

import argparse


def main() -> None:
    """Display help for the processing CLI."""
    parser = argparse.ArgumentParser(
        prog="agromonitoring",
        description="Satellite-based agricultural monitoring",
    )
    # argparse сам добавляет -h и --help. При их обработке он печатает справку
    # и завершает команду до перехода к следующей строке.
    parser.parse_args()

    # При запуске без аргументов выводим ту же справку явно.
    parser.print_help()

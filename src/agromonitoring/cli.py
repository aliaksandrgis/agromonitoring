"""Command-line entry point for AgroMonitoring."""

import argparse


def main() -> None:
    """Display help for the processing CLI."""
    parser = argparse.ArgumentParser(
        prog="agromonitoring",
        description="Satellite-based agricultural monitoring",
    )
    parser.parse_args()
    parser.print_help()

import argparse


def parse_args(
    argv: list | None = None, version: str | None = None
) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="SaveTheWorldClaimer",
        description="Fortnite STW Claimer for free Llamas, manager for your Daily Quests, Backpack items, and more.",
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"Save the World Claimer v{version}",
    )

    parser.add_argument(
        "-l",
        "--loop",
        type=float,
        default=0.0,
        metavar="<minutes>",
        help="Runs the program in a loop every X minutes (0 disables looping).",
    )

    parser.add_argument(
        "-sc",
        "--skip-to-claimer",
        action="store_true",
        help="Skips the Main Menu and starts the claimer loop.",
    )

    parser.add_argument(
        "-dssl",
        "--disable-ssl",
        action="store_true",
        help="Disables SSL certificate verification for HTTP requests. Use at your own risk and only when needed.",
    )

    args = parser.parse_args(argv)

    if args.loop < 0:
        parser.error("--loop cannot be < 0")

    return args

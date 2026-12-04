import argparse

from .app import run


def main():
    parser = argparse.ArgumentParser(description="Run the fictional calculation demo locally.")
    parser.add_argument("--port", type=int, default=5000, help="Local port (default: 5000).")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535.")
    run(port=args.port)


if __name__ == "__main__":
    main()

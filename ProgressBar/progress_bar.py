"""Animate a percentage in the terminal or Jupyter."""

from time import sleep


def progress_bar(value: int, maximum: int) -> None:
    """Draw at most 100 steps, including a visible bar for zero progress."""
    if maximum <= 0 or not 0 <= value <= maximum:
        raise ValueError(
            "Use a positive maximum and a value between 0 and the maximum."
        )

    percentage = value * 100 // maximum
    for step in range(percentage + 1):
        if step:
            sleep(0.3)
        bar = "█" * step + "▬" * (100 - step)
        status = "Loaded" if step == percentage else "Loading"
        print(f"▌{bar}▌ {step}% {status} ", end="\r", flush=True)
    print()


def main() -> None:
    try:
        value, maximum = map(int, input("Input value & maximum = ").split())
        progress_bar(value, maximum)
    except ValueError as error:
        raise SystemExit(
            f"Enter two whole numbers, for example 40 200. {error}"
        ) from error


if __name__ == "__main__":
    main()

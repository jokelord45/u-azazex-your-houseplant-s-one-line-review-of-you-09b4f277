"""Write the houseplant's one-line review to /output/entry.txt."""

import os

LINE = (
    "★★★☆☆ — Ignores me for weeks, then floods me, drags me into "
    "blinding sun, and apologizes; I stay green out of spite, not care."
)


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    text = LINE.strip()
    assert 1 <= len(text) <= 199, len(text)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    print(path)


if __name__ == "__main__":
    main()

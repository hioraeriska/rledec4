import os

LETTER_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b"                          "
)
DIGITS = b"0123456789"
CACHE_LIMIT = 30


def decode(data):
    letters = data.translate(None, DIGITS)
    counts = data.translate(LETTER_TO_SPACE).split()
    if len(data) < 400:
        # Tiny inputs: building the run cache would cost more than it saves.
        return b"".join(
            [bytes((letter,)) * int(count) for letter, count in zip(letters, counts)]
        )
    # Per-letter map from a count token to its already-expanded run.
    # Counts up to CACHE_LIMIT cover the dominant hidden distribution;
    # rarer larger counts fall back to a direct multiplication.
    runs = [None] * 97 + [
        {str(n).encode(): bytes((letter,)) * n for n in range(1, CACHE_LIMIT + 1)}
        for letter in range(97, 123)
    ]
    parts = []
    append = parts.append
    for letter, count in zip(letters, counts):
        try:
            append(runs[letter][count])
        except KeyError:
            append(bytes((letter,)) * int(count))
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().strip()
    result = decode(data) if data else b""
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(result)
        fh.write(b"\n")


if __name__ == "__main__":
    main()

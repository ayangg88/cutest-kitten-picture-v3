from pathlib import Path
import os
import shutil


MAX_SIZE = 1_048_576
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return the dimensions from the first JPEG start-of-frame marker."""
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("picture is not a JPEG")

    position = 2
    sof_markers = set(range(0xC0, 0xC4)) | set(range(0xC5, 0xC8))
    sof_markers |= set(range(0xC9, 0xCC)) | set(range(0xCD, 0xD0))
    while position < len(data):
        while position < len(data) and data[position] != 0xFF:
            position += 1
        while position < len(data) and data[position] == 0xFF:
            position += 1
        if position >= len(data):
            break
        marker = data[position]
        position += 1
        if marker in (0xD8, 0xD9):
            continue
        if marker == 0xDA:
            break
        if position + 2 > len(data):
            break
        segment_length = int.from_bytes(data[position : position + 2], "big")
        if segment_length < 2 or position + segment_length > len(data):
            break
        if marker in sof_markers:
            if segment_length < 7:
                break
            height = int.from_bytes(data[position + 3 : position + 5], "big")
            width = int.from_bytes(data[position + 5 : position + 7], "big")
            return width, height
        position += segment_length
    raise ValueError("JPEG frame header not found")


def validate(data: bytes) -> None:
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("picture is not a JPEG")
    if len(data) > MAX_SIZE:
        raise ValueError("picture exceeds size limit")
    if jpeg_dimensions(data) != EXPECTED_SIZE:
        raise ValueError("picture is not 1024x1024")


def main() -> None:
    source = Path(__file__).resolve().parent / "assets" / "kitten.jpg"
    data = source.read_bytes()
    validate(data)

    output_dir = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    written = destination.read_bytes()
    if written != data:
        raise RuntimeError("written picture differs from source")
    print(f"Wrote byte-identical kitten picture ({len(written)} bytes) to {destination}")


if __name__ == "__main__":
    main()

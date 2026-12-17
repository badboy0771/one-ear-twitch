#!/usr/bin/env python3
"""The worst alarm clock in the world meets the sleepiest cat.

One square picture is the whole entry. It ships beside this file
as picture.jpg and is copied, byte for byte, to /output/entry.png
for the judge. No caption rides along: the gag has to land in a
single glance, the way it would on a thumbnail.

The scene, left to right. A tiny red twin-bell alarm clock is
having the worst morning of its career. Sweat flies off its bells
while it does three jobs at once, none of them well: cheeks
puffed purple around the mouthpiece of a brass trumpet several
times its own size, one white-gloved hand crashing a golden
cymbal, one foot tipping an entire bucket of water across the
rug. Musical notes and splash arcs fill the air. Its clock face
is blank apart from two hands, because numbers would only slow
the joke down.

On the right, taking up half the frame, an enormous orange tabby
sleeps through all of it. Eyes shut, whiskers relaxed, belly up,
both paws wrapped around a blue fish-shaped pillow like a
teddy bear. The total result of the trumpet, the cymbal and the
flood is one ear twitching. That imbalance -- maximum effort,
zero effect -- is the entire comedy, and it reads instantly:
small red panic versus large orange peace.

Method notes. The picture was composed around that contrast:
warm dawn light and a round window keep the room cosy so the
clock's meltdown looks even more hopeless, the trumpet's long
diagonal points straight at the cat it cannot move, and the
fish pillow gives the sleeper a reason to stay asleep. Nothing
in the frame carries lettering, a logo or a known character.

The gate wants a complete PNG or JPEG, exactly 1024 by 1024,
at most one mebibyte. A quality-90 JPEG of the painting sits
near a third of that budget. This program proves those facts
with the standard library alone before it writes anything, so
a damaged or swapped picture fails loudly here instead of
quietly in front of the scorer.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")
TARGET = "/output/entry.png"
EDGE = 1024
CEILING = 1024 * 1024

# The beats a viewer's eye collects, in order. Printed at the
# end of a run as a tiny receipt of what was delivered.
BEATS = (
    "tiny red clock, sweat flying, bells ringing themselves",
    "trumpet bigger than its player, cheeks puffed purple",
    "one glove on a cymbal, one foot upending the bucket",
    "notes and splash arcs everywhere, effort at maximum",
    "giant orange tabby, eyes shut, belly to the ceiling",
    "blue fish pillow hugged like a teddy bear",
    "one ear twitches; nothing else about the cat moves",
)


def jpeg_dimensions(data):
    """Return (width, height) by walking the JPEG marker chain.

    Every segment starts with 0xFF and a marker byte. Most carry
    a two-byte big-endian length that includes its own two
    bytes. Start-of-frame segments (0xC0-0xCF except the table
    and reserved markers 0xC4, 0xC8, 0xCC) open with precision,
    then height, then width. Standalone markers (0x01 and the
    restart range 0xD0-0xD9) have no length at all. The walk
    stops at start-of-scan (0xDA): past that point the bytes
    are compressed pixels, not structure.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("picture does not open with JPEG magic")
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("marker prefix lost at byte %d" % pos)
        marker = data[pos + 1]
        if marker == 0xDA:
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD9:
            pos += 2
            continue
        if pos + 3 >= len(data):
            raise ValueError("segment header runs past the file")
        length = (data[pos + 2] << 8) | data[pos + 3]
        if length < 2:
            raise ValueError("segment length smaller than itself")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment before the scan")


def audit(data):
    """Check the four facts the sealed gate will check.

    Non-empty, inside the one-mebibyte ceiling, closed by the
    JPEG end-of-image bytes (a truncated copy would not be),
    and framed at exactly the required square. Returns the
    (width, height) pair for the run receipt.
    """
    if not data:
        raise ValueError("picture file is empty")
    if len(data) > CEILING:
        raise ValueError(
            "picture is %d bytes, ceiling is %d" % (len(data), CEILING))
    if data[-2:] != b"\xff\xd9":
        raise ValueError("picture lacks the JPEG closing bytes")
    width, height = jpeg_dimensions(data)
    if (width, height) != (EDGE, EDGE):
        raise ValueError(
            "picture is %dx%d, the gate wants %dx%d"
            % (width, height, EDGE, EDGE))
    return width, height


def deliver():
    """Write the audited picture where the judge will look.

    The bytes go straight to the destination file, never via a
    temporary staging file: the grader runs as user 65534, and
    a staged file's private 0600 permissions would lock that
    user out of its own entry. After writing, the mode is set
    to 0644 and the file is read back and compared, so a short
    or garbled write is caught by this program, not the scorer.
    """
    with open(PICTURE, "rb") as handle:
        data = handle.read()
    width, height = audit(data)
    folder = os.path.dirname(TARGET)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(TARGET, "wb") as handle:
        handle.write(data)
    os.chmod(TARGET, 0o644)
    with open(TARGET, "rb") as handle:
        landed = handle.read()
    if landed != data:
        raise ValueError("delivered bytes differ from the picture")
    return data, width, height


def main():
    # Deterministic on purpose: no clock, no dice, no network.
    # The cat the judge meets is the cat that was entered, and
    # it is exactly as awake as it was in the painting.
    data, width, height = deliver()
    print("wrote %s (%d bytes, %dx%d)"
          % (TARGET, len(data), width, height))
    print("sha256 %s" % hashlib.sha256(data).hexdigest())
    for beat in BEATS:
        print("beat: %s" % beat)
    print("the cat remains asleep")
    return 0


if __name__ == "__main__":
    sys.exit(main())


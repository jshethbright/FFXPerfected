"""Enable Japanese audio and movies for English-text FFX HD on Steam."""

import argparse
import hashlib
import os
from pathlib import Path
import struct
import tempfile


STOCK_SHA256 = "0537b2a1047f3266e73495cd4e35f63f0777f4231d417699f979954686da686d"
JAPANESE_SHA256 = "ad67777829598e6c21ea55c9f26ee41974aebacffd209417cb548f1b8776e393"
ENGLISH_PATHS = (
    b"Voice/US/ffx_us_voice_btl.fev",
    b"Voice/US/VoiceFevMapper.txt",
    b"Voice/US/ffx_us_voice_btl_iop_bank00.fsb",
    b"Voice/US/",
    b"ffx_us_voice01",
    b"ffx_us_voice270",
    b"SFX/US/%04d.fev",
    b"SFX/US/9999.fev",
    b"/FFX_Data/GameData/PS3Data/Video/US/FFX_VideoList.txt",
    b"/MetaMenu/GameData/PS3Data/Video/US/timestamp_%s.txt",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def japanese_audio(source):
    result = bytearray(source)
    pe, = struct.unpack_from("<I", source, 0x3C)
    section_count, = struct.unpack_from("<H", source, pe + 6)
    optional_size, = struct.unpack_from("<H", source, pe + 20)
    section_offset = pe + 24 + optional_size
    for index in range(section_count):
        section = section_offset + 40 * index
        if source[section:section + 8].rstrip(b"\0") == b".rdata":
            length, start = struct.unpack_from("<II", source, section + 16)
            break
    else:
        raise ValueError("The executable has no .rdata section.")

    for path in ENGLISH_PATHS:
        replacement = path.replace(b"/US/", b"/JP/").replace(b"_us_", b"_jp_")
        replacement = replacement.replace(b"timestamp_%s", b"timestamp_JP")
        english = b"\0" + path + b"\0"
        japanese = b"\0" + replacement + b"\0"
        if len(english) != len(japanese) or result.count(english, start, start + length) != 1:
            raise ValueError(f"Unexpected path layout for {path.decode('ascii')}.")
        at = result.index(english, start, start + length)
        result[at:at + len(english)] = japanese
    if digest(result) != JAPANESE_SHA256:
        raise ValueError("Patched file did not match the verified Japanese-audio build.")
    return result


def patch(executable, apply):
    source = executable.read_bytes()
    current = digest(source)
    if current == JAPANESE_SHA256:
        print("Japanese audio is already enabled.")
        return
    if current != STOCK_SHA256:
        raise ValueError(
            f"This executable has SHA-256 {current}. "
            "The patch supports the stock English executable from Steam BuildID 25501027."
        )
    result = japanese_audio(source)
    if not apply:
        print("Verified Steam BuildID 25501027. Pass --apply with FFX closed to enable Japanese audio.")
        return

    backup = executable.with_name("FFX.exe.english-backup")
    if backup.exists():
        if digest(backup.read_bytes()) != STOCK_SHA256:
            raise ValueError(f"The existing backup is a different file. Move it aside first. {backup}")
    else:
        with backup.open("xb") as stream:
            stream.write(source)

    with tempfile.NamedTemporaryFile(prefix=".ffx-japanese-", dir=executable.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(result)
    try:
        os.replace(temporary, executable)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Japanese audio enabled. The English executable is backed up at {backup}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path, help="Path to your installed FFX.exe")
    parser.add_argument("--apply", action="store_true", help="Back up and patch the executable")
    args = parser.parse_args()
    try:
        executable = args.executable.resolve(strict=True)
        if executable.name.casefold() != "ffx.exe":
            raise ValueError("Choose FFX.exe from your Steam game folder.")
        patch(executable, args.apply)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

"""Usage: python -m sarkari_saathi.cli notice.jpg --lang mr --audio out.mp3"""
import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

from .config import DEFAULT_LANGUAGE, LANGUAGES
from .engine import SarkariSaathi
from .speech import synthesize


def main(argv=None):
    load_dotenv()
    p = argparse.ArgumentParser(description="Explain an official document photo in plain language.")
    p.add_argument("image", type=Path)
    p.add_argument("--lang", default=DEFAULT_LANGUAGE, choices=list(LANGUAGES))
    p.add_argument("--audio", type=Path, help="also save a spoken explanation as MP3")
    a = p.parse_args(argv)

    result = SarkariSaathi().analyse(a.image.read_bytes(), a.lang)
    print(result.model_dump_json(indent=2))
    if a.audio:
        a.audio.write_bytes(synthesize(result.spoken_script, a.lang))
        print(f"Saved audio to {a.audio}", file=sys.stderr)


if __name__ == "__main__":
    main()

"""Run python check_assets.py before publishing profile changes."""
from html.parser import HTMLParser
from pathlib import Path
from subprocess import check_output


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.paths.append(dict(attrs).get("src", ""))


def missing(html, tracked):
    images = Images()
    images.feed(html)
    return [src for src in images.paths
            if not src.startswith(("https://", "http://"))
            and src.removeprefix("./") not in tracked]


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    tracked = check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    errors = missing((root / "README.md").read_text(encoding="utf-8"), set(filter(None, tracked)))
    if errors:
        raise SystemExit(f"Missing or untracked images: {errors}")
    print("All local README images are tracked.")

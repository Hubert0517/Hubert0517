"""Generate a card using only anonymous, public GitHub repository data."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

USERNAME = "Hubert0517"
OUT = Path(__file__).resolve().parents[1] / "assets" / "github-stats.svg"


def public_stats():
    repos = []
    for page in range(1, 101):
        query = urlencode({"type": "owner", "per_page": 100, "page": page})
        request = Request(
            f"https://api.github.com/users/{USERNAME}/repos?{query}",
            headers={"Accept": "application/vnd.github+json",
                     "User-Agent": "Hubert0517-public-profile"})
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Expected repository list")
        repos.extend(r for r in batch if r.get("private") is False)
        if len(batch) < 100:
            break
    else:
        raise RuntimeError("Pagination limit reached")
    originals = [r for r in repos if r.get("fork") is False]
    return len(repos), len(originals), sum(r["stargazers_count"] for r in originals)


def render(stats, date):
    if len(stats) != 3 or any(type(n) is not int or n < 0 for n in stats):
        raise ValueError("Expected three non-negative integer counts")
    if stats[1] > stats[0]:
        raise ValueError("Non-fork count exceeds public count")
    labels = ("PUBLIC REPOS", "NON-FORK REPOS", "STARS ON NON-FORKS")
    blocks = []
    for i, (label, value) in enumerate(zip(labels, stats)):
        x = 25 + i * 240
        blocks.append(f'<rect x="{x}" y="58" width="230" height="78" rx="10" fill="#203A80"/>'
                      f'<text x="{x+115}" y="82" font-size="13" fill="#B2EFFF">{label}</text>'
                      f'<text x="{x+115}" y="117" font-size="30" font-weight="700" fill="#FFFFFF">{value:,}</text>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="760" height="180" viewBox="0 0 760 180" role="img" aria-labelledby="title desc">'
           '<title id="title">Public GitHub repository statistics</title>'
           f'<desc id="desc">{stats[0]} public repositories, {stats[1]} non-fork repositories, {stats[2]} stars on non-fork repositories.</desc>'
           '<rect width="760" height="180" rx="18" fill="#0B193F"/>'
           '<g font-family="system-ui,Segoe UI,Arial,sans-serif" text-anchor="middle">'
           '<text x="380" y="34" font-size="15" letter-spacing="2" fill="#67E8F9">PUBLIC GITHUB / REPOSITORIES</text>'
           + "".join(blocks) +
           f'<text x="380" y="160" font-size="12" fill="#C7D6FF">Public data only · Updated {date.isoformat()} UTC</text>'
           '</g></svg>\n')
    ET.fromstring(svg)
    return svg


if __name__ == "__main__":
    svg = render(public_stats(), datetime.now(timezone.utc).date())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")

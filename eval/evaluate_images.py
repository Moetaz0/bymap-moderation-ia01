"""Choose and test the hash threshold. Run: python eval/evaluate_images.py"""
import io
import sys
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.image_hash import THRESHOLD, build_index, phash  # noqa: E402

ORIGINALS = Path("data/images/originals")


def jpeg(im, quality):
    buffer = io.BytesIO()
    im.save(buffer, "JPEG", quality=quality)
    return Image.open(buffer)


def crop(im, share):
    dx, dy = int(im.width * share), int(im.height * share)
    return im.crop((dx, dy, im.width - dx, im.height - dy))


COPIES = {
    "jpeg quality 30": lambda im: jpeg(im, 30),
    "resize 50%": lambda im: im.resize((im.width // 2, im.height // 2)),
    "brighter 20%": lambda im: ImageEnhance.Brightness(im).enhance(1.2),
    "crop 3% per side": lambda im: crop(im, 0.03),
    "crop 10% per side": lambda im: crop(im, 0.10),
}

index = build_index(ORIGINALS)
copies = {name: [] for name in COPIES}
for file, h in index.items():
    with Image.open(ORIGINALS / file) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")
        for name, change in COPIES.items():
            copies[name].append(int(h - phash(change(im))))

different = {f"{a} / {b}": int(index[a] - index[b]) for a, b in combinations(index, 2)}
every_copy = [d for distances in copies.values() for d in distances]

lines = [f"# Image reuse evaluation ({len(index)} originals, threshold {THRESHOLD})",
         "", "| threshold | copies found | different images wrongly matched |", "|---|---|---|"]
for t in (2, 4, 6, 8, 10, 12, 16, 20):
    lines.append(f"| {t} | {sum(d <= t for d in every_copy)}/{len(every_copy)} | "
                 f"{sum(d <= t for d in different.values())}/{len(different)} |")
lines += ["", f"| change | found at {THRESHOLD} | distances |", "|---|---|---|"]
for name, distances in copies.items():
    lines.append(f"| {name} | {sum(d <= THRESHOLD for d in distances)}/{len(distances)} | {sorted(distances)} |")
lines += ["", "Closest different images: " + ", ".join(
    f"{k} = {v}" for k, v in sorted(different.items(), key=lambda x: x[1])[:5])]

report = "\n".join(lines) + "\n"
Path("report").mkdir(exist_ok=True)
Path("report/image_evaluation.md").write_text(report, encoding="utf-8")
print(report)

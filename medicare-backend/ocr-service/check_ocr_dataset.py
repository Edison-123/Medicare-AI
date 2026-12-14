
import json
from pathlib import Path
from PIL import Image, ImageOps

from train_demo import crop_lines, BACKEND_ROOT

root = BACKEND_ROOT / "training-data" / "ocr"

print(f"Dataset: {root}\n")

total_images = 0
total_lines = 0
issues = []

for folder in sorted(root.iterdir()):
    if not folder.is_dir() or folder.name.startswith(".demo-run-"):
        continue

    label_path = folder / "labels.json"

    if not label_path.is_file():
        issues.append(f"{folder.name}: missing labels.json")
        continue

    try:
        data = json.loads(label_path.read_text(encoding="utf-8"))
        image_name = data.get("imageFile", "")

        if not image_name or Path(image_name).name != image_name:
            issues.append(f"{folder.name}: invalid imageFile")
            continue

        image_path = folder / image_name

        if not image_path.is_file():
            issues.append(f"{folder.name}: missing image {image_name}")
            continue

        labels = [
            line.strip()
            for line in data.get("transcription", "").splitlines()
            if line.strip()
        ]

        with Image.open(image_path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            detected_lines = crop_lines(image)

        total_images += 1
        total_lines += len(labels)

        status = "OK" if len(labels) == len(detected_lines) else "MISMATCH"

        print(
            f"{folder.name}: {status}; "
            f"label lines={len(labels)}, "
            f"image lines={len(detected_lines)}"
        )

        if status != "OK":
            issues.append(
                f"{folder.name}: label/image line count mismatch"
            )

    except Exception as error:
        issues.append(f"{folder.name}: {type(error).__name__}: {error}")

print(f"\nValid image files checked: {total_images}")
print(f"Total labeled lines: {total_lines}")
print(f"Issues found: {len(issues)}")

for issue in issues:
    print(" -", issue)

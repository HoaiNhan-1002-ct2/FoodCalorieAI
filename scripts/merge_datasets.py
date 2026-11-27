from pathlib import Path
from collections import Counter
import hashlib
import json
import shutil
import yaml

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / 'dataset' / 'uecfood256_yolo'
VIET = ROOT / 'dataset' / 'vietnamese_food_15'
OUT = ROOT / 'dataset' / 'foodcalorie_v2'
EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}


def names_list(raw):
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        return [raw[i] if i in raw else raw[str(i)] for i in range(len(raw))]
    raise ValueError('Invalid names field')


def get_config(path):
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f)

old_names = names_list(get_config(OLD / 'data.yaml')['names'])
viet_names = names_list(get_config(VIET / 'data.yaml')['names'])
assert len(old_names) == 20 and len(viet_names) == 15
assert old_names[4].lower() == 'fried rice'
assert viet_names[5].lower() == 'fried rice'

new_names = old_names + [n.strip().lower() for i, n in enumerate(viet_names) if i != 5]
new_names = ['steamed chicken with lime leaves' if n == 'steaned chicken with lime leaves' else n for n in new_names]
remap = {i: (4 if i == 5 else 20 + i - (1 if i > 5 else 0)) for i in range(15)}

if OUT.exists():
    raise FileExistsError(f'{OUT} already exists. Rename it first if you want to rerun.')

counts = Counter()
seen_hashes = {}
problems = []
for source, source_root in [('uec', OLD), ('viet', VIET)]:
    for split in ('train', 'val', 'test'):
        src_split = 'valid' if source == 'viet' and split == 'val' else split
        if source == 'uec':
            image_dir = source_root / 'images' / src_split
            label_dir = source_root / 'labels' / src_split
        else:
            image_dir = source_root / src_split / 'images'
            label_dir = source_root / src_split / 'labels'
        if not image_dir.is_dir() or not label_dir.is_dir():
            raise FileNotFoundError(f'Missing {image_dir} or {label_dir}')
        for img in sorted(image_dir.iterdir()):
            if img.suffix.lower() not in EXTS:
                continue
            label = label_dir / (img.stem + '.txt')
            if not label.exists():
                problems.append(f'Missing label: {img}')
                continue
            parsed = []
            valid = True
            for line_no, line in enumerate(label.read_text(encoding='utf-8-sig').splitlines(), 1):
                parts = line.strip().split()
                if not parts:
                    continue
                try:
                    if len(parts) != 5:
                        raise ValueError('Expected 5 YOLO detection values')
                    class_id = int(parts[0])
                    values = [float(v) for v in parts[1:]]
                    if class_id < 0 or class_id >= (20 if source == 'uec' else 15):
                        raise ValueError('Invalid class ID')
                    if not all(0 <= v <= 1 for v in values) or values[2] <= 0 or values[3] <= 0:
                        raise ValueError('Invalid normalized box')
                    if values[0] - values[2]/2 < -0.001 or values[0] + values[2]/2 > 1.001 or values[1] - values[3]/2 < -0.001 or values[1] + values[3]/2 > 1.001:
                        raise ValueError('Bounding box extends outside image')
                    new_id = class_id if source == 'uec' else remap[class_id]
                    parsed.append(str(new_id) + ' ' + ' '.join(parts[1:]))
                except (ValueError, IndexError) as e:
                    problems.append(f'{label}:{line_no}: {e}')
                    valid = False
            if not valid:
                continue
            digest = hashlib.sha256(img.read_bytes()).hexdigest()
            if digest in seen_hashes:
                other_split, other_file = seen_hashes[digest]
                problems.append(f'Duplicate image: {img} ({split}) == {other_file} ({other_split})')
                continue
            seen_hashes[digest] = (split, str(img))
            dest_img_dir = OUT / 'images' / split
            dest_lbl_dir = OUT / 'labels' / split
            dest_img_dir.mkdir(parents=True, exist_ok=True)
            dest_lbl_dir.mkdir(parents=True, exist_ok=True)
            filename = f'{source}_{digest[:16]}'
            shutil.copy2(img, dest_img_dir / (filename + img.suffix.lower()))
            (dest_lbl_dir / (filename + '.txt')).write_text('\n'.join(parsed) + ('\n' if parsed else ''), encoding='utf-8')
            counts[(source, split)] += 1

config = {
    'path': str(OUT).replace('\\', '/'),
    'train': 'images/train', 'val': 'images/val', 'test': 'images/test',
    'nc': len(new_names), 'names': {i: name for i, name in enumerate(new_names)}
}
with open(OUT / 'data.yaml', 'w', encoding='utf-8') as f:
    yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)
report = {'counts': {f'{src}_{split}': counts[(src, split)] for src in ('uec', 'viet') for split in ('train', 'val', 'test')}, 'class_count': len(new_names), 'issues': problems}
(OUT / 'merge_report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
print('Classes:', len(new_names))
for k, v in report['counts'].items():
    print(k, v)
print('Total exported images:', sum(counts.values()))
print('Issues (including duplicates skipped):', len(problems))
print('Report:', OUT / 'merge_report.json')

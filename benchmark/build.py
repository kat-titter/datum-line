"""Extract the v0.1 playground from the JUMP plate manifest. Run once to rebuild profiles.csv."""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import urllib.request

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
PIN = "016e865fa0691244e0860943e41c7d6a88ed2580"
GALLERY = "https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/"
DRUGS = dict(zip(
    ["JCP2022_" + key for key in "033924 037716 025848 046054 035095 064022 050797 012818 085227".split()],
    ["DMSO", "AMG 900", "dexamethasone", "FK-866", "LY2109761", "NVS-PAK1-1", "quinidine", "TC-S-7004", "aloxistatin"],
))
SHAPE = [f"{region}_AreaShape_{metric}" for region in ("Nuclei", "Cells")
         for metric in ("Area", "Eccentricity", "FormFactor", "Solidity")]
CHANNELS = [("Nuclei", "DNA"), ("Cells", "AGP"), ("Cells", "ER"), ("Cells", "Mito")]
INTENSITY = [f"{region}_Intensity_{metric}Intensity_{ch}" for region, ch in CHANNELS
             for metric in ("Mean", "Std")]
TEXTURE = [f"{region}_Texture_{metric}_{ch}_3_00_256" for region, ch in CHANNELS
           for metric in ("Entropy", "Contrast")]
FEATURES = SHAPE + INTENSITY + TEXTURE


def fetch(path, url, digest=None):
    if not path.exists():
        with urllib.request.urlopen(url, timeout=150) as response:
            content = response.read()
        if digest and hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"Source changed for {path.name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    if digest and hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path.name}")
    return path


def build(cache, metadata):
    with (HERE / "plates.csv").open() as f:
        plates = list(csv.DictReader(f))
    keys = {(p["source"], p["plate"]): {} for p in plates}
    url = f"https://raw.githubusercontent.com/jump-cellpainting/datasets/{PIN}/metadata/well.csv.gz"
    with gzip.open(fetch(metadata / "well.csv.gz", url), "rt") as f:
        rows = csv.reader(f)
        next(rows)
        for lab, plate, well, jcp in rows:
            if (lab, plate) in keys and jcp in DRUGS:
                keys[lab, plate][well] = jcp

    out = []
    for p in plates:
        lab, batch, plate = p["source"], p["batch"], p["plate"]
        assert p["url"] == f"{GALLERY}{lab}/workspace/profiles/{batch}/{plate}/{plate}.parquet"
        file = fetch(cache / lab / (plate + ".parquet"), p["url"], p["sha256"])
        ids = ["Metadata_Source", "Metadata_Plate", "Metadata_Well"]
        table = pq.ParquetFile(file).read(columns=ids + FEATURES)
        data = {}
        for row in table.to_pylist():
            assert str(row[ids[0]]) == lab and str(row[ids[1]]) == plate
            well = row[ids[2]]
            assert well not in data
            data[well] = [row[c] for c in FEATURES]
        labels = keys[lab, plate]
        assert labels.keys() <= data.keys()
        # Reproducible order independent of morphology. A smaller fit set is a prefix of the larger set.
        def order(well):
            return hashlib.sha256(f"v0.1/{lab}/{plate}/{well}".encode()).digest()
        for jcp, treatment in DRUGS.items():
            wells = sorted([w for w in labels if labels[w] == jcp], key=order)
            for rank, well in enumerate(wells, 1):
                if treatment == "DMSO":
                    role = "fit" if rank <= 16 else "check" if rank <= 32 else "extra"
                else:
                    role = "test" if rank <= 4 and treatment != "LY2109761" else "extra"
                values = np.array(data[well], dtype=float)
                # Retain the incomplete feature. The baseline scorer excludes it for all labs.
                for name, value in zip(FEATURES, values):
                    if not np.isfinite(value):
                        assert name == "Cells_AreaShape_FormFactor" and np.isnan(value)
                out.append([lab, batch, plate, p["pair"], well, jcp, treatment, role, rank,
                            *[format(x, ".10g") if np.isfinite(x) else "" for x in values]])
    assert len(out) == 2016 and sum(r[6] == "DMSO" for r in out) == 1088
    with (HERE / "profiles.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["source", "batch", "plate", "pair", "well", "jcp", "treatment", "role", "rank", *FEATURES])
        writer.writerows(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE.parent / "cache" / "playground")
    parser.add_argument("--metadata", type=Path, default=HERE.parent / "metadata")
    args = parser.parse_args()
    build(args.cache, args.metadata)

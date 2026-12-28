"""Shared loading and geometry for the analyses that place a lab's plates in the field.

The rule that matters, stated once: the lab being judged never sets its own scale.
Features are z-scored on the wells of every OTHER lab, clipped, and distances are
expressed in units of the field's mean within-plate spread.
"""
import hashlib
import itertools
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import e1_lab_classifier as e1

CLIP = 5.0
ABSURD = 1e6        # a feature that reaches this on any well is dropped for everyone
CHUNK_ROWS = 8192   # wells checked or moved at a time, so no second copy of the table is made
COLUMN_RULE = f'float32; in every plate file; finite; not constant; below {ABSURD:g} in size'     # what load_poscon keeps
COUNT = 'Nuclei_Number_Object_Number'   # mean object index per image: (n + 1) / 2 for n nuclei
_DATE = re.compile(r'(20\d{2})[_-]?(\d{2})[_-]?(\d{2})')
_SHORT_DATE = re.compile(r'^p(\d{2})(\d{2})(\d{2})')


def load():
    """Untreated wells of every cached plate, sorted so each plate's wells are contiguous."""
    d = e1.load_wells()
    # one source_11 profile names its plate 'EC000157real', which the metadata does not know;
    # a plate without a batch cannot be placed in run order, so it is left out
    unplaced = d.Metadata_Batch.isna()
    if unplaced.any():
        print(f'left out {d[unplaced].Metadata_Plate.nunique()} plate(s) with no batch in the metadata: '
              f'{sorted(d[unplaced].Metadata_Plate.unique())}', flush=True)
        d = d[~unplaced]
    d = d.sort_values(['Metadata_Source', 'Metadata_Plate', 'Metadata_Well']).reset_index(drop=True)
    X = e1.feature_matrix(d)
    X = X.loc[:, np.isfinite(X.to_numpy()).all(axis=0)]
    return d, X


def load_lab(lab):
    """One lab's untreated wells and the scale the other labs set, read one plate file at a time.

    load() holds every lab's wells at once, several GB with the copies Field makes. A comparison inside one lab needs
    only that lab's wells and each feature's mean and SD over the other labs, so this keeps running sums instead.
    The columns follow load() and Field: in every plate file, never null or infinite, and not constant, over all wells
    or over the other labs. Returns that lab's (d, X) and the scale for Field(d, X, lab, scale=...)."""
    plates = pd.read_csv('metadata/plate.csv.gz', dtype=str)
    batch_of = dict(zip(zip(plates.Metadata_Source, plates.Metadata_Plate), plates.Metadata_Batch))
    names = offset = None
    own, n = [], 0
    for f in sorted(e1.WELLS.glob('*/*.parquet')):
        t = pd.read_parquet(f)
        t['Metadata_Plate'] = t['Metadata_Plate'].astype(str)
        t['Metadata_Batch'] = [batch_of.get(key) for key in zip(t.Metadata_Source, t.Metadata_Plate)]
        t = t[t.Metadata_Batch.notna()]                 # as load(): a plate without a batch is left out
        if t.empty:
            continue
        if names is None:
            names = [c for c in t.columns if not c.startswith('Metadata_')]
            bad = np.zeros(len(names), bool)
            low, high = np.full(len(names), np.inf), np.full(len(names), -np.inf)
            ref_low, ref_high = low.copy(), high.copy()
            total, squares = np.zeros(len(names)), np.zeros(len(names))
        V = t.reindex(columns=names).apply(pd.to_numeric, errors='coerce').to_numpy('float32')
        bad |= ~np.isfinite(V).all(axis=0)
        low, high = np.minimum(low, V.min(axis=0)), np.maximum(high, V.max(axis=0))
        mine = (t.Metadata_Source == lab).to_numpy()
        if mine.any():
            own.append((t.loc[mine, ['Metadata_Source', 'Metadata_Plate', 'Metadata_Well', 'Metadata_Batch', COUNT]], V[mine]))
        R = V[~mine].astype('float64')
        if len(R):
            if offset is None:
                offset = np.nan_to_num(R.mean(axis=0), posinf=0, neginf=0)      # sums around a typical value, so squares stay exact
            ref_low, ref_high = np.minimum(ref_low, R.min(axis=0)), np.maximum(ref_high, R.max(axis=0))
            with np.errstate(invalid='ignore', over='ignore'):
                total += (R - offset).sum(axis=0)
                squares += ((R - offset) ** 2).sum(axis=0)
            n += len(R)
    with np.errstate(invalid='ignore'):
        keep = ~bad & (high > low) & (ref_high > ref_low)
        mean = total / n + offset
        sd = np.sqrt(squares / n - (total / n) ** 2)
    d = pd.concat([m for m, _ in own], ignore_index=True)
    order = d.sort_values(['Metadata_Source', 'Metadata_Plate', 'Metadata_Well']).index
    X = pd.DataFrame(np.concatenate([v for _, v in own])[order][:, keep], columns=np.array(names)[keep])
    return d.loc[order].reset_index(drop=True), X, {'mean': mean[keep].astype('float32'), 'sd': sd[keep].astype('float32'), 'n_wells': n}


def stamp(*inputs):
    """A short name for what a kept file was built from: when an input changes the name does, so nothing stale is read."""
    return hashlib.sha1(json.dumps(inputs, sort_keys=True, default=sorted).encode()).hexdigest()[:12]


def subsets(labs, m, draws, rng):
    """Up to `draws` different sets of m labs: every set when there are that few, else random ones."""
    every = list(itertools.combinations(labs, m))
    if len(every) <= draws:
        return every
    return [every[i] for i in sorted(rng.choice(len(every), draws, replace=False))]


def poscon_stamp(cache='cache/poscon'):
    """What the positive-control wells are built from: the column rule and the plate files, by name and size.
    load_poscon names its kept array by it, and anything computed from those wells carries it in its own name."""
    return stamp(COLUMN_RULE, [f'{f.parent.name}/{f.name} {f.stat().st_size}' for f in sorted(Path(cache).glob('*/*.parquet'))])


def load_poscon(cache='cache/poscon'):
    """DMSO and positive-control wells of every cached compound plate (see e8_pull_wells.py).

    The wells fill one float32 array, a plate at a time. A concat of the per-plate tables
    needs about 18 GB: one lab's profiles are stored as doubles with fewer columns, so every
    column is upcast and padded before the unusable ones can be dropped. The filled array is
    kept beside the cache, named by the plate files and the column rule it was built from, so
    the next run reads it and a change in either builds a new one.
    """
    import pyarrow.parquet as pq
    keys = ['Metadata_Source', 'Metadata_Batch', 'Metadata_Plate', 'Metadata_JCP2022']
    files = sorted(Path(cache).glob('*/*.parquet'))
    kept = Path(f'{cache}-matrix') / poscon_stamp(cache)
    if (kept / 'wells.npy').exists():
        meta = pd.read_parquet(kept / 'meta.parquet')
        return meta[keys], pd.DataFrame(np.load(kept / 'wells.npy'), columns=meta.attrs['features'], copy=False)
    # a footer of 4,767 columns takes about 15 MB once parsed: only its names and row count are kept
    names, n_rows = zip(*((m.schema.names, m.num_rows) for m in map(pq.read_metadata, files)))
    everywhere = set(names[0]).intersection(*names[1:])            # a column one lab lacks would be null there
    feats = [c for c in names[0] if c in everywhere and not c.startswith('Metadata_')]
    X = np.empty((sum(n_rows), len(feats)), 'float32')
    meta, at = [], 0
    for f in files:
        d = pq.ParquetFile(f).read(columns=keys + feats)
        X[at:at + d.num_rows] = np.stack([d.column(c).to_numpy() for c in feats], axis=1)
        meta.append(d.select(keys).to_pandas().astype(str))
        at += d.num_rows
    # what e1.feature_matrix keeps (no null, not constant), then: a few CellProfiler features
    # overflow on some plates; a non-finite or absurd value would dominate every cosine, so
    # those columns are dropped for everyone, label-free
    step = range(0, len(X), CHUNK_ROWS)
    finite = np.all([np.isfinite(X[a:a + CHUNK_ROWS]).all(axis=0) for a in step], axis=0)
    with np.errstate(invalid='ignore'):
        low, high = X.min(axis=0), X.max(axis=0)
        keep = np.flatnonzero(finite & (high > low) & (np.maximum(np.abs(low), np.abs(high)) < ABSURD))
    for a in step:                                  # packed in place: a second copy would not fit beside the first
        X[a:a + CHUNK_ROWS, :len(keep)] = X[a:a + CHUNK_ROWS, keep]
    X = pd.DataFrame(X[:, :len(keep)], columns=[feats[i] for i in keep], copy=False)
    meta = pd.concat(meta, ignore_index=True)
    kept.mkdir(parents=True, exist_ok=True)
    for old in kept.parent.iterdir():               # an array from other plate files or another rule is of no use now
        if old.is_dir() and old != kept:            # only array folders: a stray file (.DS_Store) is left alone
            shutil.rmtree(old)
    meta.attrs['features'] = list(X.columns)
    meta.to_parquet(kept / 'meta.parquet')
    with open(kept / 'wells.tmp', 'wb') as tmp:     # the array is the marker, written last and whole
        np.save(tmp, X.to_numpy())
    (kept / 'wells.tmp').replace(kept / 'wells.npy')
    return meta, X


def poscon_wells(cache='cache/poscon'):
    """The well of every row load_poscon returns, in its order, kept beside its array.

    load_poscon's kept table predates well position, and the stamp that names it does not change
    when a column is read, so the wells are their own small file: reading one column from 1,829
    plate files takes minutes because each footer names 4,767 columns."""
    import pyarrow.parquet as pq
    kept = Path(f'{cache}-matrix') / poscon_stamp(cache) / 'wells-position.parquet'
    if kept.exists():
        return pd.read_parquet(kept).Metadata_Well
    files = sorted(Path(cache).glob('*/*.parquet'))     # the order load_poscon fills its array in
    w = pd.concat([pq.read_table(f, columns=['Metadata_Plate', 'Metadata_Well']).to_pandas().astype(str) for f in files],
                  ignore_index=True)
    meta, _ = load_poscon(cache)
    if len(w) != len(meta) or not (w.Metadata_Plate.to_numpy() == meta.Metadata_Plate.to_numpy()).all():
        raise ValueError(f'wells do not line up with load_poscon: {len(w)} rows against {len(meta)}')
    kept.parent.mkdir(parents=True, exist_ok=True)
    w[['Metadata_Well']].to_parquet(kept.with_suffix('.tmp'))
    kept.with_suffix('.tmp').replace(kept)
    return w.Metadata_Well


def well_position(wells, plates):
    """Row number, column number and edge ring of each well: ring 0 is the outermost row or column
    of its plate, 1 the next, 2 everything inside. Plate size is read from the largest row and column
    seen on the plate, so a 1536-well plate (rows A to AF) is told from a 384-well one."""
    rc = pd.Series(np.asarray(wells)).str.extract(r'^([A-Z]+)(\d+)$')
    if rc.isna().any().any():
        raise ValueError(f'unreadable well names: {sorted(set(np.asarray(wells)[rc[0].isna().to_numpy()]))[:5]}')
    row = rc[0].map(lambda s: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(s)))).to_numpy()
    col = rc[1].astype(int).to_numpy()
    big = pd.Series(col).groupby(np.asarray(plates)).transform('max').to_numpy() > 24
    n_rows, n_cols = np.where(big, 32, 16), np.where(big, 48, 24)     # the plate's format, not the last well used
    ring = np.minimum.reduce([row - 1, n_rows - row, col - 1, n_cols - col]).clip(max=2)
    return row, col, ring


def batch_date(name):
    """The date a batch name carries, or None."""
    m = _SHORT_DATE.search(name)
    if m:
        return pd.Timestamp(f'20{m.group(1)}-{m.group(2)}-{m.group(3)}')
    m = _DATE.search(name)
    try:
        return pd.Timestamp(f'{m.group(1)}-{m.group(2)}-{m.group(3)}') if m else None
    except ValueError:
        return None


def ordered_batches(names):
    """Batches in run order: by date when every name carries one, else by run number."""
    names = sorted(set(names))
    dates = {n: batch_date(n) for n in names}
    if all(v is not None for v in dates.values()):
        return sorted(names, key=lambda n: (dates[n], n)), dates
    # the first number in the name is the run: CP_25_all_Phenix1 is run 25, not run 1
    number = lambda n: int(re.findall(r'\d+', n)[0]) if re.findall(r'\d+', n) else 0
    return sorted(names, key=lambda n: (number(n), n)), {n: None for n in names}


class Field:
    """Plate centroids in a space scaled on the reference labs only."""

    def __init__(self, d, X, judged_lab, clip=CLIP, drop_labs=(), keep=None, scale=None):
        """scale: the reference labs' mean, sd and within-plate spread, when d holds the judged lab alone (load_lab)."""
        lab = d.Metadata_Source.to_numpy()
        cols = np.ones(X.shape[1], bool) if keep is None else np.asarray(keep)
        Xv = X.to_numpy()[:, cols] if keep is not None else X.to_numpy()
        # judged_lab=None: nobody is being judged, so every lab is part of the reference
        ref = (lab != judged_lab) & ~np.isin(lab, list(drop_labs))
        mu, sd = (scale['mean'], scale['sd']) if scale else (Xv[ref].mean(axis=0), Xv[ref].std(axis=0))
        ok = sd > 0
        Z = (Xv[:, ok] - mu[ok]) / sd[ok]
        if clip:
            np.clip(Z, -clip, clip, out=Z)

        plate = d.Metadata_Plate.to_numpy()
        starts = np.flatnonzero(np.r_[True, plate[1:] != plate[:-1]])
        counts = np.diff(np.r_[starts, len(plate)])
        self.plates = plate[starts]
        self.cent = np.add.reduceat(Z, starts, axis=0) / counts[:, None]
        self.lab = lab[starts]
        self.batch = d.Metadata_Batch.to_numpy()[starts]
        self.n_wells = counts
        self.n_features = int(ok.sum())
        self.features = np.array(X.columns)[cols][ok]
        self.dropped = set(drop_labs)
        self.judged = judged_lab
        in_ref = ref[starts]
        spread = [np.linalg.norm(Z[s:s + n] - self.cent[k], axis=1).mean()
                  for k, (s, n) in enumerate(zip(starts, counts)) if in_ref[k]]
        self.spread = scale['spread'] if scale else float(np.mean(spread))
        cells = 2 * pd.to_numeric(d[COUNT], errors='coerce').to_numpy() - 1
        self.cells = np.add.reduceat(np.nan_to_num(cells), starts) / counts
        self.ref_labs = sorted(set(self.lab[in_ref]))
        self.lab_centre = {l: self.cent[self.lab == l].mean(axis=0) for l in self.ref_labs}

    def of(self, lab, batch=None):
        m = self.lab == lab
        return np.flatnonzero(m if batch is None else m & (self.batch == batch))

    def distance(self, rows, point):
        return np.linalg.norm(self.cent[rows] - point, axis=1) / self.spread

    def to_nearest_lab(self, rows, exclude=()):
        labs = [l for l in self.ref_labs if l not in exclude]
        D = np.stack([self.distance(rows, self.lab_centre[l]) for l in labs], axis=1)
        return D.min(axis=1), np.array(labs)[D.argmin(axis=1)]

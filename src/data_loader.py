"""File reading, automatic column detection/mapping, cleaning and quality reports."""
import re
import pandas as pd

SPEC = {
 "movies": {"req": {"movieId": ["movieid","id","mid","itemid"], "title": ["title","name","movie","movietitle"],
                    "genres": ["genres","genre","category","categories"]},
            "opt": {"poster": ["poster","posterurl","image","img"], "tags": ["tags","tag"]}},
 "ratings": {"req": {"userId": ["userid","user","uid","customerid"], "movieId": ["movieid","movie","mid","itemid","id"],
                     "rating": ["rating","score","stars","rate"]},
             "opt": {"timestamp": ["timestamp","date","time","datetime"]}},
}
_n = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())

def read_file(f):
    name = getattr(f, "name", str(f)).lower()
    if name.endswith((".xlsx", ".xls")): return pd.read_excel(f)
    if name.endswith(".csv"):
        try: return pd.read_csv(f)
        except UnicodeDecodeError:
            f.seek(0); return pd.read_csv(f, encoding="latin-1")
    raise ValueError("Unsupported file type (use CSV or Excel).")

def detect(cols, kind):
    """Guess which source column maps to each expected column."""
    spec = {**SPEC[kind]["req"], **SPEC[kind]["opt"]}; used, out = set(), {}
    for t, syn in spec.items():
        out[t] = next((c for c in cols if c not in used and _n(c) in [_n(t)] + syn), None)
        if out[t] is not None: used.add(out[t])
    return out

def _ids(s): return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)

def clean(raw, mapping, kind):
    """Return (clean_df, report). Raises ValueError with actionable guidance."""
    req = SPEC[kind]["req"]; miss = [t for t in req if not mapping.get(t)]
    if miss:
        raise ValueError(f"Missing required column(s): {', '.join(miss)}. A {kind} file needs: {', '.join(req)}. "
                         "Map them in the dropdowns above or rename the headers in your file.")
    df = pd.DataFrame({t: raw[c] for t, c in mapping.items() if c})
    rep = {"rows_in": len(raw), "cols": raw.shape[1], "missing": int(raw.isna().sum().sum()),
           "mb": raw.memory_usage(deep=True).sum() / 1e6, "invalid": 0, "duplicates": 0}
    df = df.dropna(subset=[c for c in req if c != "genres"])
    rep["invalid"] = rep["rows_in"] - len(df)
    df["movieId"] = _ids(df["movieId"])
    if kind == "movies":
        df["title"] = df["title"].astype(str).str.strip()
        rep["duplicates"] = int(df.movieId.duplicated().sum()); df = df.drop_duplicates("movieId")
        df["genres"] = df["genres"].fillna("").astype(str)
        df["genre_list"] = df.genres.apply(lambda s: [g.strip() for g in re.split(r"[|,;]", s)
                                                      if g.strip() and "no genres" not in g.lower()])
    else:
        df["userId"] = _ids(df["userId"])
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        n0 = len(df); df = df.dropna(subset=["rating"]); rep["invalid"] += n0 - len(df)
        if df.empty: raise ValueError("No numeric ratings found in the selected rating column.")
        if df.rating.max() > 5 or df.rating.min() < 0:
            raise ValueError(f"Ratings must be on a 0–5 scale (found {df.rating.min():g}–{df.rating.max():g}). Rescale and re-upload.")
        if "timestamp" in df:
            t = pd.to_numeric(df.timestamp, errors="coerce")
            df["timestamp"] = pd.to_datetime(t, unit="s", errors="coerce") if t.notna().mean() > .9 else pd.to_datetime(df.timestamp, errors="coerce")
            if df.timestamp.isna().all(): df = df.drop(columns="timestamp")
        rep["duplicates"] = int(df.duplicated(["userId", "movieId"]).sum())
        df = df.drop_duplicates(["userId", "movieId"], keep="last")
    rep["rows_out"] = len(df)
    return df.reset_index(drop=True), rep

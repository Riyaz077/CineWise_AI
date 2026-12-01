"""Generates synthetic movies/ratings sample files (CSV + one XLSX). Run: python data/sample_data/generate.py"""
import numpy as np, pandas as pd, pathlib
rng = np.random.default_rng(7); out = pathlib.Path(__file__).parent
G = ["Action","Comedy","Drama","Sci-Fi","Horror","Romance","Thriller","Animation","Documentary","Fantasy","Crime","Adventure"]
A = ["Midnight","Silent","Crimson","Last","Hidden","Electric","Broken","Golden","Neon","Lost","Rising","Frozen","Wild","Secret","Distant"]
B = ["Horizon","Protocol","Garden","Empire","Signal","Harvest","Echo","Voyage","Mirage","Orbit","Letters","Kingdom","Tide","Machine","Season"]
names = [f"{a} {b}" for a in A for b in B][:225]
movies = pd.DataFrame({"movieId": range(1, 226), "title": [f"{n} ({1985 + i % 40})" for i, n in enumerate(names)],
                       "genres": ["|".join(rng.choice(G, rng.integers(1, 4), replace=False)) for _ in range(225)]})
pop = rng.zipf(1.6, 225).clip(1, 60).astype(float); pop /= pop.sum(); rows = []
gl = movies.genres.str.split("|")
for u in range(1, 151):
    fav = set(rng.choice(G, 3, replace=False))
    for m in rng.choice(225, rng.integers(15, 60), replace=False, p=pop):
        base = 3.0 + 1.2 * len(fav & set(gl[m])) / max(1, len(gl[m])) + rng.normal(0, .6)
        rows.append((u, m + 1, float(np.clip(round(base * 2) / 2, .5, 5)), int(1.5e9 + rng.integers(0, 1.2e8))))
r = pd.DataFrame(rows, columns=["userId", "movieId", "rating", "timestamp"])
movies.to_csv(out / "movies_sample.csv", index=False); r.to_csv(out / "ratings_sample.csv", index=False)
movies.to_excel(out / "movies_sample.xlsx", index=False)

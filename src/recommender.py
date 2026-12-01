"""Multi-objective recommender: Accuracy + Diversity + Novelty, greedy list construction.
Accuracy  = 0.6*user genre affinity + 0.4*Bayesian-smoothed community rating
Novelty   = (0.7*(1-normalised log popularity) + 0.3*share of genres the user never rated) * quality gate
Diversity = fraction of a candidate's genres NOT yet covered by the list being built (marginal gain)
Total     = (wa*acc + wd*div + wn*nov) / (wa+wd+wn). Plain heuristics: no deep/reinforcement learning."""
import numpy as np
import pandas as pd

def _mm(x):
    x = np.asarray(x, float); r = x.max() - x.min()
    return (x - x.min()) / r if r > 0 else np.full_like(x, .5)

class Engine:
    def __init__(self, movies, ratings, m=10):
        mv = movies.drop_duplicates("movieId").set_index("movieId")
        r = ratings[ratings.movieId.isin(mv.index)]
        if r.empty: raise ValueError("None of the movieIds in the ratings file match the movies file. Check that both use the same IDs.")
        self.orphans = len(ratings) - len(r); self.ratings = r.reset_index(drop=True); self.movies = mv
        self.gm = r.rating.mean()
        it = mv.join(r.groupby("movieId").rating.agg(["count", "mean"]))
        it["count"] = it["count"].fillna(0); it["mean"] = it["mean"].fillna(self.gm)
        it["bayes"] = (it["count"] * it["mean"] + m * self.gm) / (it["count"] + m)
        self.items = it
        self.joined = self.ratings.join(mv[["title", "genre_list"]], on="movieId")
        self.users = sorted(r.userId.unique(), key=lambda x: (len(x), x))

    def history(self, uid): return self.joined[self.joined.userId == uid]

    def profile(self, h):
        e = h.explode("genre_list").dropna(subset=["genre_list"])
        if e.empty: return pd.DataFrame(columns=["genre", "n", "avg", "share", "score"])
        g = e.groupby("genre_list").rating.agg(n="count", avg="mean").reset_index().rename(columns={"genre_list": "genre"})
        g["share"] = g.n / g.n.sum(); g["score"] = (g.avg * g.n + h.rating.mean() * 2) / (g.n + 2) / 5
        return g.sort_values(["n", "avg"], ascending=False).reset_index(drop=True)

    def recommend(self, uid, k=10, wa=1., wd=1., wn=1., seed=0):
        h = self.history(uid)
        if h.empty: raise ValueError("Selected user has no ratings.")
        if wa + wd + wn == 0: wa = wd = wn = 1.
        tw = wa + wd + wn
        prof = self.profile(h); sc = dict(zip(prof.genre, prof.score)); pst = prof.set_index("genre")
        base = h.rating.mean() / 5 * .8
        c = self.items[~self.items.index.isin(set(h.movieId))].copy()
        if c.empty: raise ValueError("This user has already rated every movie in the catalogue.")
        L = c.genre_list.tolist()
        aff = [np.mean([sc.get(g, base) for g in l]) if l else base for l in L]
        unf = [np.mean([g not in sc for g in l]) if l else 0. for l in L]
        c["acc"] = .6 * _mm(aff) + .4 * _mm(c.bayes)
        c["nov"] = (.7 * (1 - _mm(np.log1p(c["count"]))) + .3 * np.array(unf)) * (.5 + .5 * _mm(c.bayes))
        noise = np.random.default_rng(seed).random(len(c)) * .05 if seed else np.zeros(len(c))
        c["noise"] = noise
        c["pre"] = (wa * c.acc + wn * c.nov + wd * .5) / tw + c.noise
        c = c.nlargest(1500, "pre"); n = len(c)
        G = [set(l) for l in c.genre_list]; acc, nov, nz = c.acc.values, c.nov.values, c.noise.values
        free = np.ones(n, bool); covered, rows = set(), []
        for _ in range(min(k, n)):
            best, bs, bd = -1, -1., 0.
            for i in range(n):
                if not free[i]: continue
                d = len(G[i] - covered) / len(G[i]) if G[i] else 0.
                s = (wa * acc[i] + wd * d + wn * nov[i]) / tw + nz[i]
                if s > bs: best, bs, bd = i, s, d
            new = sorted(G[best] - covered); free[best] = False; covered |= G[best]
            r = c.iloc[best]; ca, cd, cn = wa * acc[best] / tw, wd * bd / tw, wn * nov[best] / tw
            tot = ca + cd + cn or 1e-9
            lead = max([("accuracy", ca), ("diversity", cd), ("novelty", cn)], key=lambda x: x[1])[0]
            m = sorted([g for g in r.genre_list if g in sc], key=sc.get, reverse=True)
            fit = (f"Fits your {m[0]} taste (avg {pst.loc[m[0], 'avg']:.1f}★ over {int(pst.loc[m[0], 'n'])} titles)" if m
                   else "Outside the genres you usually rate")
            why = {"accuracy": f"community score {r.bayes:.1f}/5 from {int(r['count'])} ratings",
                   "diversity": f"adds {', '.join(new) if new else 'no new genres'} to this list",
                   "novelty": f"under-the-radar pick ({int(r['count'])} ratings)"}[lead]
            rows.append(dict(movieId=r.name, title=r.title, genres=r.genre_list, poster=r.get("poster"),
                             score=tot * 100, accuracy=acc[best], diversity=bd, novelty=nov[best],
                             c_acc=ca / tot * 100, c_div=cd / tot * 100, c_nov=cn / tot * 100, lead=lead,
                             why=f"{fit}. Led by {lead} ({max(ca, cd, cn) / tot * 100:.0f}% of score): {why}."))
        return pd.DataFrame(rows)

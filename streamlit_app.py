"""CineWise AI — Multi-Objective Movie Recommendation Intelligence Platform."""
import html
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from src import data_loader as dl, visualizations as viz
from src.recommender import Engine
from src.utils import kpi, show

ROOT = Path(__file__).parent; SAMPLE = ROOT / "data" / "sample_data"
st.set_page_config(page_title="CineWise AI", page_icon="🎬", layout="wide", initial_sidebar_state="collapsed")
st.markdown(f"<style>{(ROOT / 'assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
S = st.session_state
for k, v in dict(page="Overview", movies=None, ratings=None, reports={}, info={}, up_sig={}, ver=0, eng_ver=-1,
                 engine=None, recs=None, recs_user=None, n_recs=0, seed=0, watch={}).items():
    S.setdefault(k, v)
PAGES = ["Overview", "Data Studio", "User Insights", "Recommendations", "Analytics", "About"]
go = lambda p: S.__setitem__("page", p)

with st.container(key="topbar"):
    c1, c2 = st.columns([1, 3.2])
    c1.markdown('<div class="brand"><span class="logo">C</span><span>CINEWISE<b> AI</b></span></div>', unsafe_allow_html=True)
    c2.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed")

def refresh_engine():
    if S.movies is None or S.ratings is None or S.eng_ver == S.ver: return
    try: S.engine = Engine(S.movies, S.ratings); S.recs = None; S.watch = {}
    except Exception as e: S.engine = None; st.error(str(e))
    S.eng_ver = S.ver

def need_data():
    if S.engine is not None: return False
    st.info("No dataset loaded yet. Upload a movies and a ratings file in Data Studio, or load the bundled sample data.")
    st.button("Open Data Studio", on_click=go, args=("Data Studio",)); return True

def set_data(kind, df, rep, name):
    S[kind] = df; S.reports[kind] = rep; S.info[kind] = dict(name=name, at=datetime.now().strftime("%d %b %H:%M")); S.ver += 1

def load_sample():
    for kind in ("movies", "ratings"):
        raw = pd.read_csv(SAMPLE / f"{kind}_sample.csv"); df, rep = dl.clean(raw, dl.detect(raw.columns, kind), kind)
        set_data(kind, df, rep, f"{kind}_sample.csv")
    S.up_sig = {}

def upload_block(kind, label, hint):
    f = st.file_uploader(label, type=["csv", "xlsx", "xls"], key=f"up_{kind}", help=hint)
    if f is None: return
    try: raw = dl.read_file(f)
    except Exception as e: st.error(f"Could not read **{f.name}**: {e}"); return
    det = dl.detect(raw.columns, kind); opts = ["— none —"] + [str(c) for c in raw.columns]; tag = f"{f.name}{f.size}"
    mp = {}
    for col, (t, c) in zip(st.columns(len(det)), det.items()):
        v = col.selectbox(t + (" *" if t in dl.SPEC[kind]["req"] else ""), opts, index=opts.index(str(c)) if c is not None else 0, key=f"map_{kind}_{t}_{tag}")
        mp[t] = None if v == "— none —" else raw.columns[opts.index(v) - 1]
    sig = (tag, tuple((k, str(v)) for k, v in mp.items()))
    if S.up_sig.get(kind) == sig: return
    try: df, rep = dl.clean(raw, mp, kind)
    except ValueError as e: st.error(f"{e}  (Previously loaded data, if any, is unchanged.)"); return
    set_data(kind, df, rep, f.name); S.up_sig[kind] = sig

def footer():
    st.markdown('<div class="foot"><h4>CINEWISE AI</h4><p>Multi-Objective Movie Recommendation Intelligence Platform.</p>'
                '<p>Designed &amp; Developed by <b>MOHAMED RIYAZ S</b></p></div>', unsafe_allow_html=True)

def genre_counts(d):
    return d.explode("genre_list").dropna(subset=["genre_list"]).genre_list.value_counts()

page = S.page
# ───────────────────────── OVERVIEW
if page == "Overview":
    refresh_engine(); eng = S.engine
    st.markdown('<div class="hero"><h1>Discover Movies. Understand Taste.<br><span>Experience Intelligence.</span></h1>'
                '<p>An intelligent multi-objective recommendation platform that transforms movie ratings into personalized cinematic discoveries.</p></div>', unsafe_allow_html=True)
    if eng is not None:
        i = S.info; st.markdown(f'<div class="status"><span class="dot"></span>Dataset active · {i["movies"]["name"]} + {i["ratings"]["name"]} · loaded {i["ratings"]["at"]}</div>', unsafe_allow_html=True)
        vals = [("Total Movies", f"{len(eng.movies):,}", ""), ("Total Ratings", f"{len(eng.ratings):,}", ""), ("Total Users", f"{len(eng.users):,}", ""),
                ("Average Rating", f"{eng.gm:.2f}", "out of 5"), ("Total Genres", len(genre_counts(eng.movies)), ""), ("Recommendations", S.n_recs, "generated this session")]
        for col, v in zip(st.columns(6), vals): col.markdown(kpi(*v), unsafe_allow_html=True)
    else:
        st.markdown('<div class="status"><span class="dot off"></span>No dataset loaded</div>', unsafe_allow_html=True)
    q = st.columns(4)
    q[0].button("Upload data", on_click=go, args=("Data Studio",)); q[1].button("Explore a user", on_click=go, args=("User Insights",))
    q[2].button("Get recommendations", on_click=go, args=("Recommendations",)); q[3].button("Open analytics", on_click=go, args=("Analytics",))
    if eng is not None:
        a, b = st.columns(2); gc = genre_counts(eng.joined)
        with a: show(viz.hist(eng.ratings.rating, "Rating distribution", "Rating", 10), "ov1")
        with b: show(viz.bar(gc.head(10).index, gc.head(10).values, "Most-rated genres", True), "ov2")
    else: need_data()

# ───────────────────────── DATA STUDIO
elif page == "Data Studio":
    st.header("Data Studio"); st.caption("Upload CSV or Excel files. Columns are detected automatically and can be re-mapped.")
    st.button("Load bundled sample data", on_click=load_sample)
    a, b = st.columns(2)
    with a: upload_block("movies", "Movies dataset", "Required: movieId, title, genres · Optional: poster, tags")
    with b: upload_block("ratings", "Ratings dataset", "Required: userId, movieId, rating (0–5) · Optional: timestamp")
    refresh_engine()
    if S.engine is not None and S.engine.orphans: st.warning(f"{S.engine.orphans:,} ratings reference movies missing from the movies file and are ignored.")
    for kind in ("movies", "ratings"):
        if S[kind] is None: continue
        r, df = S.reports[kind], S[kind]; st.subheader(f"{kind.title()} · data quality")
        for col, (l, v) in zip(st.columns(6), [("Rows read", r["rows_in"]), ("Rows kept", r["rows_out"]), ("Columns", r["cols"]), ("Missing cells", r["missing"]),
                                               ("Duplicates removed", r["duplicates"]), ("Invalid dropped", r["invalid"])]): col.metric(l, f"{v:,}")
        st.caption(f"{S.info[kind]['name']} · {r['mb']:.2f} MB in memory")
        out = df.drop(columns=[c for c in ["genre_list"] if c in df]); st.dataframe(out.head(100), hide_index=True)
        st.download_button(f"Download cleaned {kind}", out.to_csv(index=False).encode(), f"{kind}_clean.csv", "text/csv", key=f"dl_{kind}")
    if S.movies is None and S.ratings is None: st.info("Expected headers — movies: movieId, title, genres · ratings: userId, movieId, rating.")

# ───────────────────────── USER INSIGHTS
elif page == "User Insights":
    st.header("User Insights"); refresh_engine()
    if not need_data():
        eng = S.engine; uid = st.selectbox("Select user", eng.users, key="ui_user")
        h = eng.history(uid); p = eng.profile(h)
        for col, v in zip(st.columns(4), [("Movies rated", len(h), ""), ("Average rating", f"{h.rating.mean():.2f}", ""),
                                          ("Top genre", p.genre.iloc[0] if len(p) else "—", ""), ("Genres explored", len(p), "")]): col.markdown(kpi(*v), unsafe_allow_html=True)
        a, b = st.columns(2); t = p.head(8)
        with a: show(viz.radar(t.genre, t.avg.round(2), "Genre preference radar (avg rating)"), "ui1")
        with b: show(viz.bar(p.head(12).genre, p.head(12).n, "Genre distribution (titles rated)"), "ui2")
        a, b = st.columns(2)
        with a: show(viz.hist(h.rating, "This user's rating distribution", "Rating", 10), "ui3")
        with b:
            if "timestamp" in h and h.timestamp.notna().any():
                m = h.dropna(subset=["timestamp"]).groupby(h.timestamp.dt.to_period("M").astype(str)).size()
                show(viz.line(m.index, m.values, "User activity over time"), "ui4")
            else: show(viz.hist(eng.items.loc[eng.items["count"] > 0, "mean"], "Movie rating distribution (all users)", "Mean rating", 20), "ui4")
        a, b = st.columns(2); cols = ["title", "rating"]; hs = h.sort_values("rating", ascending=False)
        a.subheader("Highest rated"); a.dataframe(hs[cols].head(8), hide_index=True)
        b.subheader("Lowest rated"); b.dataframe(hs[cols].tail(8).iloc[::-1], hide_index=True)
        st.caption("Viewing profile: " + (", ".join(f"{r.genre} ({r.share:.0%})" for r in p.head(4).itertuples()) or "n/a"))

# ───────────────────────── RECOMMENDATIONS
elif page == "Recommendations":
    st.header("Recommendations"); refresh_engine()
    if not need_data():
        eng = S.engine; a, b = st.columns([1, 2])
        uid = a.selectbox("User", eng.users, key="rec_user"); k = a.slider("Number of recommendations", 3, 30, 9, key="rec_k")
        with b:
            w = st.columns(3); wa = w[0].slider("Accuracy", 0., 2., 1., .1, key="wa"); wd = w[1].slider("Diversity", 0., 2., 1., .1, key="wd"); wn = w[2].slider("Novelty", 0., 2., 1., .1, key="wn")
        def generate(seed):
            try: S.recs = eng.recommend(uid, k, wa, wd, wn, seed); S.recs_user = uid; S.seed = seed; S.n_recs += len(S.recs)
            except ValueError as e: S.recs = None; st.error(str(e))
        g1, g2 = st.columns([3, 1])
        if g1.button("GENERATE MY RECOMMENDATIONS", type="primary", key="gen"): generate(0)
        if g2.button("Refresh", key="refresh", disabled=S.recs is None): generate(S.seed + 1)
        R = S.recs
        if R is not None and len(R):
            st.caption(f"Results for user {S.recs_user} · weights A={wa} D={wd} N={wn} (weights apply on next generate)")
            f = st.columns(3); q = f[0].text_input("Search title", key="rq"); gs = f[1].multiselect("Genre", sorted({g for l in R.genres for g in l}), key="rg")
            srt = f[2].selectbox("Sort by", ["Match score", "Accuracy", "Diversity", "Novelty", "Title"], key="rs")
            V = R[R.title.str.contains(q, case=False, regex=False)] if q else R
            if gs: V = V[V.genres.apply(lambda l: bool(set(l) & set(gs)))]
            V = V.sort_values({"Match score": "score", "Accuracy": "accuracy", "Diversity": "diversity", "Novelty": "novelty", "Title": "title"}[srt], ascending=srt == "Title")
            cols = st.columns(3)
            for i, r in enumerate(V.to_dict("records")):
                with cols[i % 3]:
                    img = f'<img src="{html.escape(r["poster"])}">' if isinstance(r.get("poster"), str) and r["poster"].startswith("http") else f'<div class="ph">{html.escape(r["title"][:1])}</div>'
                    chips = "".join(f'<span class="chip">{html.escape(x)}</span>' for x in r["genres"][:4])
                    bars = "".join(f'<div class="ob"><span>{n}</span><div><i class="{c}" style="width:{r[key]:.0f}%"></i></div>{r[key]:.0f}%</div>' for n, c, key in [("Accuracy", "a", "c_acc"), ("Diversity", "d", "c_div"), ("Novelty", "n", "c_nov")])
                    st.markdown(f'<div class="rc">{img}<div class="rb"><span class="ms">{r["score"]:.0f}%</span><div class="rt">{html.escape(r["title"])}</div>{chips}<div class="why">{html.escape(r["why"])}</div>{bars}</div></div>', unsafe_allow_html=True)
                    if r["movieId"] in S.watch: st.button("Remove from watchlist", key=f"rm{r['movieId']}", on_click=S.watch.pop, args=(r["movieId"],))
                    else: st.button("Save to watchlist", key=f"sv{r['movieId']}", on_click=S.watch.__setitem__, args=(r["movieId"], r["title"]))
            if not len(V): st.info("No recommendations match the current search/filter.")
        st.subheader(f"Watchlist ({len(S.watch)})")
        if S.watch:
            st.dataframe(pd.DataFrame({"movieId": list(S.watch), "title": list(S.watch.values())}), hide_index=True)
            st.download_button("Download watchlist", pd.DataFrame({"title": list(S.watch.values())}).to_csv(index=False).encode(), "watchlist.csv", "text/csv")
        else: st.caption("Nothing saved yet.")

# ───────────────────────── ANALYTICS
elif page == "Analytics":
    st.header("Advanced Analytics"); refresh_engine()
    if not need_data():
        eng = S.engine; d = eng.joined
        with st.expander("Filters", expanded=True):
            f = st.columns(4); us = f[0].multiselect("User", eng.users, key="fu"); gsel = f[1].multiselect("Genre", sorted(genre_counts(eng.movies).index), key="fg")
            rg = f[2].slider("Rating", 0., 5., (0., 5.), .5, key="fr"); mq = f[3].text_input("Movie title contains", key="fm")
            if "timestamp" in d and d.timestamp.notna().any():
                lo, hi = d.timestamp.min().date(), d.timestamp.max().date(); dr = st.date_input("Date range", (lo, hi), min_value=lo, max_value=hi, key="fd")
                if len(dr) == 2: d = d[(d.timestamp.dt.date >= dr[0]) & (d.timestamp.dt.date <= dr[1])]
        if us: d = d[d.userId.isin(us)]
        if gsel: d = d[d.genre_list.apply(lambda l: bool(set(l) & set(gsel)))]
        d = d[d.rating.between(*rg)]
        if mq: d = d[d.title.str.contains(mq, case=False, regex=False)]
        st.caption(f"{len(d):,} ratings match the filters")
        if d.empty: st.warning("No data for these filters.")
        else:
            mm = d.groupby("title").rating.agg(n="count", avg="mean"); uu = d.groupby("userId").size(); gc = genre_counts(d)
            a, b = st.columns(2)
            with a: show(viz.hist(d.rating, "Overall rating distribution", "Rating", 10), "an1")
            with b: show(viz.bar(gc.head(12).index, gc.head(12).values, "Genre popularity"), "an2")
            a, b = st.columns(2); top = mm.n.nlargest(10)
            with a: show(viz.bar(top.index, top.values, "Most-rated movies", True, viz.PAL[0]), "an3")
            with b:
                mn = st.slider("Minimum ratings per movie", 1, int(max(mm.n.max(), 2)), min(5, int(mm.n.max())), key="minr")
                hr = mm[mm.n >= mn].avg.nlargest(10); show(viz.bar(hr.index, hr.round(2).values, f"Highest-rated (≥{mn} ratings)", True, viz.PAL[5]), "an4")
            a, b = st.columns(2)
            with a: show(viz.hist(uu.values, "User engagement distribution (ratings per user)", "Ratings", 20), "an5")
            with b: show(viz.bar(uu.nlargest(15).index, uu.nlargest(15).values, "Most active users"), "an6")
            a, b = st.columns(2)
            with a: show(viz.hist(mm.n.values, "Movie popularity distribution (ratings per movie)", "Ratings", 20), "an7")
            with b:
                if S.recs is not None and len(S.recs): R = S.recs; show(viz.bar(["Accuracy", "Diversity", "Novelty"], [R.accuracy.mean(), R.diversity.mean(), R.novelty.mean()], f"Objective comparison · last recs (user {S.recs_user})", color=viz.PAL[4]), "an8")
                else: st.info("Generate recommendations to see the objective comparison.")
            gdv = d.explode("genre_list").groupby("userId").genre_list.nunique()
            show(viz.hist(gdv.values, "Genre diversity analysis (distinct genres per user)", "Distinct genres", 12), "an9")

# ───────────────────────── ABOUT
else:
    st.header("About CineWise AI")
    st.markdown("""CineWise AI balances three objectives when building a list for a selected user, using only your uploaded data:

- **Accuracy**: blend of the user's genre affinity (smoothed average rating per genre) and each movie's Bayesian-smoothed community rating.
- **Diversity**: marginal genre gain — how many genres a candidate adds that the list does not already cover.
- **Novelty**: low popularity plus genres the user has never rated, gated by quality.

Final score = weighted average of the three using your sliders. Movies the user already rated are always excluded, and each explanation is built from the actual scores. The engine is a transparent heuristic: it does **not** use deep learning, reinforcement learning or SHAP.""")
footer()

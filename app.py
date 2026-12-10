import os
import pandas as pd
import streamlit as st
from thefuzz import fuzz

st.set_page_config(page_title="Marma Lexicon", layout="centered")
st.title("Marma Lexicon & Audio Archive")

df = pd.read_csv("marma.csv").fillna("")
query = st.text_input("Search Romanized Marma, Marma script, or English").strip().lower()
min_score = st.slider("Fuzzy match strictness", 40, 100, 65)

def match_score(row, q):
    variants = [v.strip().lower() for v in str(row["romanized"]).split("|") if v.strip()]
    targets = variants + [str(row["marma_script"]).lower(), str(row["english"]).lower()]
    best = 0
    for text in targets:
        if not text:
            continue
        if q in text:
            best = max(best, 100)
        else:
            best = max(best, fuzz.ratio(q, text), fuzz.partial_ratio(q, text))
    return best

if query:
    df["score"] = df.apply(lambda row: match_score(row, query), axis=1)
    results = df[df["score"] >= min_score].sort_values("score", ascending=False)
else:
    results = df

st.caption(f"Showing {len(results)} of {len(df)} entries")

for _, row in results.iterrows():
    st.subheader(f"{row['marma_script'] or '—'}  ·  {row['english']}")
    st.write(f"**Romanized:** {row['romanized'].replace('|', ', ')}")
    if row["notes"]:
        st.write(row["notes"])
    if "score" in row:
        st.caption(f"Match score: {int(row['score'])}")
    audio_path = str(row["audio_file"]).strip()
    if audio_path and os.path.exists(audio_path):
        st.audio(audio_path)
    st.divider()

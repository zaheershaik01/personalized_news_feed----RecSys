"""Streamlit interface for trying the local personalized news feed."""

import streamlit as st

from newsrec.runtime import create_recommender, save_bandit


@st.cache_resource
def get_model():
    """Keep the article vectors in memory while the dashboard is open."""
    return create_recommender()


st.set_page_config(page_title="Personalized News Feed", page_icon="📰", layout="wide")
st.title("Personalized News & Content Feed")
model = get_model()
st.caption(f"Data source: {model.data_source}")

known_users = sorted(model.behaviors["user_id"].dropna().astype(str).unique())
default_user = known_users[0] if known_users else "new_user"
user_id = st.selectbox(
    "Choose a demo user",
    options=known_users or [default_user],
    index=0,
)
feed_size = st.slider("Articles in feed", min_value=5, max_value=20, value=10)
explore = st.checkbox("Try a little exploration", value=False)

if st.button("Build my feed", type="primary"):
    feed = model.recommend(user_id, top_n=feed_size, explore=explore)
    if feed.empty:
        st.info("There are no article candidates for this user yet.")
    for row in feed.itertuples(index=False):
        st.subheader(row.title)
        st.caption(f"{row.category} · {row.subcategory} · relevance {row.rank_score:.3f}")
        article = model.news.loc[model.news["news_id"] == row.news_id].iloc[0]
        st.write(article["abstract"])
        left, right = st.columns([1, 8])
        if left.button("👍", key=f"click-{user_id}-{row.news_id}"):
            model.record_feedback(user_id, row.news_id, clicked=True)
            save_bandit(model)
            st.success("Click feedback saved for exploration.")
        if row.url:
            right.link_button("Open article", row.url)
        st.divider()

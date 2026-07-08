import os
import sys

import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, filter_data

st.set_page_config(page_title="AI Intelligence Report", page_icon="📝", layout="wide")
st.title("📝 AI Intelligence Report")

df = load_data()

with st.sidebar:
    st.header("Report Scope")
    min_y, max_y = int(df["year"].min()), int(df["year"].max())
    year_range = st.slider("Year range", min_y, max_y, (max(max_y - 1, min_y), max_y))
    countries = st.multiselect("Countries (optional)", sorted(df["country"].unique()))

scoped = filter_data(df, year_range=year_range, countries=countries or None)


def generate_template_report(d):
    total = len(d)
    if total == 0:
        return "No incidents match the selected scope."

    killed = int(d["killed"].sum())
    wounded = int(d["wounded"].sum())
    top_country = d["country"].value_counts().idxmax()
    top_attack = d["attack_type"].value_counts().idxmax()
    top_group = d["group_name"].value_counts().idxmax()

    return f"""
### Intelligence Summary ({year_range[0]}–{year_range[1]})

- **Total incidents recorded:** {total:,}
- **Total casualties:** {killed + wounded:,} ({killed:,} killed, {wounded:,} wounded)
- **Most affected country:** {top_country}
- **Most common attack type:** {top_attack}
- **Most active group:** {top_group}

**Assessment:** Activity in this period is concentrated around {top_country}, primarily using
{top_attack.lower()} tactics. Continued monitoring of {top_group} and similar actors is
recommended, along with reinforced protective measures in high-frequency target regions.
"""


st.subheader("Auto-Generated Report")
st.markdown(generate_template_report(scoped))

st.divider()
st.subheader("Optional: AI-Enhanced Narrative (Claude API)")
api_key = st.text_input("Anthropic API key (used only for this session, not stored)", type="password")

if api_key and st.button("Generate AI-Enhanced Report"):
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        stats_text = generate_template_report(scoped)
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{
                "role": "user",
                "content": (
                    "Turn these intelligence statistics into a concise, professional "
                    f"military intelligence briefing (3-4 short paragraphs):\n\n{stats_text}"
                ),
            }],
        )
        st.markdown(resp.content[0].text)
    except Exception as e:
        st.error(f"Could not generate AI report: {e}")

import streamlit as st
import pandas as pd
import feedparser
import urllib.parse
from bs4 import BeautifulSoup
from datetime import datetime

# Set page configuration
st.set_page_config(page_title="Live Tech Tax Law Dashboard", layout="wide", page_icon="⚖️")

# --- LIVE API DATA LAYER ---
# We use Streamlit's cache feature so it only calls the API once per hour, preventing rate-limiting.
@st.cache_data(ttl=3600)
def fetch_live_tax_cases(timeframe="1y"):
    """
    Fetches live news and legal updates using Google's RSS Search API.
    It is 100% free, requires no API key, and pulls from credible journalistic/legal sources.
    """
    # Highly specific Boolean query targeting Big Tech tax issues
    query = '("tax court" OR "IRS" OR "transfer pricing" OR "R&D tax" OR "Section 174") AND ("technology" OR "fintech" OR "intellectual property" OR "Google" OR "semiconductors")'
    encoded_query = urllib.parse.quote(query)
    
    # Construct the live API endpoint
    api_url = f"https://news.google.com/rss/search?q={encoded_query}+when:{timeframe}&hl=en-US&gl=US&ceid=US:en"
    
    # Parse the live feed
    feed = feedparser.parse(api_url)
    
    cases_data = []
    
    # Loop through the results (limit to top 20 most recent)
    for entry in feed.entries[:20]:
        # Google News embeds HTML in the description. We use BeautifulSoup to extract just the clean text.
        soup = BeautifulSoup(entry.description, "html.parser")
        clean_blurb = soup.get_text(separator=" ", strip=True)
        
        # Extract the source publisher (e.g., Bloomberg, Reuters, Forbes)
        source_name = entry.source.title if 'source' in entry else "Legal News Outlet"
        
        # Format the publication date
        try:
            parsed_date = datetime.strptime(entry.published, "%a, %d %b %Y %H:%M:%S %Z")
            formatted_date = parsed_date.strftime("%B %d, %Y")
        except:
            formatted_date = entry.published

        cases_data.append({
            "Date": formatted_date,
            "Title/Case": entry.title,
            "Source": source_name,
            "Blurb": clean_blurb,
            "URL": entry.link
        })
        
    return pd.DataFrame(cases_data)

# --- UI / PRESENTATION LAYER ---
st.title("📡 Live: Tech & IP Tax Law Tracker")
st.markdown("This dashboard connects to a **live news API**, fetching the latest tax litigation, transfer pricing disputes, and IRS regulations impacting Big Tech, FinTech, and IP management.")
st.divider()

# Sidebar controls
st.sidebar.header("Dashboard Controls")
st.sidebar.markdown("Use the dropdown to change how far back the API searches.")
time_filter = st.sidebar.selectbox("Search Timeframe", [("Past 30 Days", "30d"), ("Past 6 Months", "6m"), ("Past Year", "1y")])

# Fetch data with a visual loading spinner
with st.spinner('Fetching live cases and tax updates from the API...'):
    df = fetch_live_tax_cases(timeframe=time_filter[1])

if df.empty:
    st.warning("No recent cases found for the selected timeframe. Try expanding the search.")
else:
    # Display the live data
    st.success(f"Successfully pulled {len(df)} recent tax law updates.")
    
    for index, row in df.iterrows():
        with st.container():
            st.subheader(f"📄 {row['Title/Case']}")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown("**Overview:**")
                st.write(row['Blurb'])
                # Note: Because this is a live news feed, we dynamically provide an "assumed outcome/status" prompt
                st.info("💡 **Status:** Click the link to read the full ruling, settlement, or current litigation status.")
            
            with col2:
                st.markdown(f"**Published:** {row['Date']}")
                st.markdown(f"**Source:** `{row['Source']}`")
                st.link_button("Read Full Article 🔗", row['URL'], use_container_width=True)
            
            st.divider()

st.sidebar.markdown("---")
st.sidebar.caption("Data provided dynamically via Google News RSS Search API. 100% Free and auto-updating.")
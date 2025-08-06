# dashboard.py
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from api_scraper import ApiScraper

# --- Page Configuration ---
st.set_page_config(
    page_title="LSO Directory Scraper",
    page_icon="⚖️",
    layout="wide"
)

# --- Helper function to convert DataFrame to CSV for download ---
@st.cache_data
def convert_df_to_csv(df):
    return df.to_csv(index=False).encode('utf-8')

# --- Main App ---
st.title("⚖️ Law Society of Ontario Directory Scraper")
st.write("This tool scrapes basic profile information from the LSO public directory based on a city search.")

# --- Sidebar for Inputs ---
with st.sidebar:
    st.header("Scraping Controls")
    city_input = st.text_input("Enter City Name:", value="Toronto")
    start_button = st.button("Start Scraping", type="primary")

# --- Main content area for results ---

if 'results_df' not in st.session_state:
    st.session_state.results_df = None
    
if 'city_searched' not in st.session_state:
    st.session_state.city_searched = ""

if start_button:
    if not city_input:
        st.sidebar.error("Please enter a city name.")
    else:
        st.session_state.city_searched = city_input
        try:
            with st.spinner(f"Scraping profiles for {city_input}... This may take a moment."):
                load_dotenv()
                scraper = ApiScraper()
                results_list = scraper.get_profiles_by_city(city_input)
            
            if results_list:
                df = pd.DataFrame(results_list)
                
                # --- FIX for unhashable lists ---
                for col in df.columns:
                    if df[col].dropna().apply(lambda x: isinstance(x, list)).any():
                        df[col] = df[col].apply(lambda x: ', '.join(map(str, x)) if isinstance(x, list) else x)
                # --------------------------------

                st.session_state.results_df = df
                st.success(f"Successfully scraped {len(results_list)} profiles!")
            else:
                st.session_state.results_df = None
                st.warning(f"No profiles found for {city_input}.")

        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.session_state.results_df = None

# --- Display results if they exist in the session state ---
if st.session_state.results_df is not None:
    df = st.session_state.results_df
    
    st.markdown("---")
    st.subheader("Scraping Results")

    col1, col2 = st.columns(2)
    col1.metric("Total Profiles Found", f"{len(df)}")
    col2.metric("City Searched", st.session_state.city_searched)

    csv_data = convert_df_to_csv(df)
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv_data,
        file_name=f"{st.session_state.city_searched.lower().replace(' ', '_')}_profiles.csv",
        mime='text/csv',
    )
    
    st.dataframe(df)

else:
    st.info("Enter a city and click 'Start Scraping' to begin.")
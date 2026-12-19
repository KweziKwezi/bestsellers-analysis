import pandas as pd
import plotly.express as px
import streamlit as st

# 1. Page Configuration
st.set_page_config(
    page_title="Amazon Bestselling Books Analytics (2009–2019)",
    layout="wide",
    initial_sidebar_state="expanded",
)


# 2. Load & Prepare Data
@st.cache_data
def load_data():
  # Make sure the CSV filename matches what you upload to GitHub
  df = pd.read_csv("bestsellers with categories.csv")
  df["Year_Int"] = df["Year"].astype(int)
  return df


df = load_data()

# 3. Sidebar Filters
st.sidebar.header("Filter Bestsellers")

selected_genres = st.sidebar.multiselect(
    "Select Genre",
    options=sorted(df["Genre"].unique()),
    default=sorted(df["Genre"].unique()),
)

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=int(df["Year_Int"].min()),
    max_value=int(df["Year_Int"].max()),
    value=(int(df["Year_Int"].min()), int(df["Year_Int"].max())),
)

min_rating = st.sidebar.slider(
    "Minimum User Rating",
    min_value=float(df["User Rating"].min()),
    max_value=float(df["User Rating"].max()),
    value=3.3,
    step=0.1,
)

# Apply Filters
filtered_df = df[
    (df["Genre"].isin(selected_genres))
    & (df["Year_Int"].between(year_range[0], year_range[1]))
    & (df["User Rating"] >= min_rating)
]

# Deduplicated dataframe for title-level metrics (since books appear across multiple years)
unique_books_df = filtered_df.drop_duplicates(subset=["Name", "Author"])

# 4. Header & Top KPI Metrics
st.title("Amazon Top 50 Bestselling Books Analysis (2009–2019)")
st.markdown(
    "Interactive exploration of pricing trends, repeat bestselling authors,"
    " genre differences, and reader review dynamics."
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Bestseller Entries", f"{len(filtered_df):,}")
k2.metric("Unique Titles", f"{len(unique_books_df):,}")
k3.metric("Average List Price", f"${filtered_df['Price'].mean():.2f}")
k4.metric("Average User Rating", f"{filtered_df['User Rating'].mean():.2f} / 5.0")

st.divider()

# 5. Organized Analytical Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Pricing Trends & Genre Split",
    "Top Authors (Appearances)",
    "Most Reviewed Titles",
    "Price vs. Reviews Correlation",
])

# --- TAB 1: PRICING TRENDS & GENRE SPLIT ---
with tab1:
  c1, c2 = st.columns([2, 1])

  with c1:
    st.subheader("Mean List Price Over Time by Genre")
    price_trend = (
        filtered_df.groupby(["Year_Int", "Genre"])["Price"]
        .mean()
        .reset_index()
    )
    fig_price_line = px.line(
        price_trend,
        x="Year_Int",
        y="Price",
        color="Genre",
        markers=True,
        labels={"Year_Int": "Year", "Price": "Average List Price ($)"},
        color_discrete_sequence=["#1f77b4", "#ff7f0e"],
    )
    fig_price_line.update_xaxes(dtick=1)
    st.plotly_chart(fig_price_line, use_container_width=True)

  with c2:
    st.subheader("Total Annual List Price ($)")
    total_price_yr = (
        filtered_df.groupby("Year_Int")["Price"].sum().reset_index()
    )
    fig_total_bar = px.bar(
        total_price_yr,
        x="Year_Int",
        y="Price",
        labels={"Year_Int": "Year", "Price": "Total List Price ($)"},
        color_discrete_sequence=["#2ca02c"],
    )
    fig_total_bar.update_xaxes(dtick=1)
    st.plotly_chart(fig_total_bar, use_container_width=True)

  st.info(
      "**Key Findings:** Average bestseller list prices dropped steadily from"
      " **~$15.40 in 2009** to **~$10.08 in 2019**. Across the entire period,"
      " **Non-Fiction** books cost significantly more on average (**~$14.84**)"
      " than **Fiction** (**~$10.85**)."
  )

# --- TAB 2: TOP AUTHORS ---
with tab2:
  st.subheader("Authors with the Most Top-50 Bestseller Appearances")
  top_n_authors = st.slider("Number of Top Authors to Display", 5, 25, 10)

  author_counts = (
      filtered_df.groupby(["Author", "Genre"])
      .size()
      .reset_index(name="Appearances")
      .sort_values("Appearances", ascending=False)
      .head(top_n_authors)
  )

  fig_authors = px.bar(
      author_counts,
      x="Appearances",
      y="Author",
      color="Genre",
      orientation="h",
      text="Appearances",
      labels={"Appearances": "Total Bestseller Appearances", "Author": ""},
      color_discrete_sequence=["#1f77b4", "#ff7f0e"],
  )
  fig_authors.update_layout(yaxis={"categoryorder": "total ascending"})
  st.plotly_chart(fig_authors, use_container_width=True)

  st.success(
      "**Key Finding:** **Jeff Kinney** leads all authors with **12** top-50"
      " appearances (*Diary of a Wimpy Kid* series), followed closely by"
      " **Suzanne Collins**, **Rick Riordan**, and **Gary Chapman** with **11**"
      " appearances each."
  )

# --- TAB 3: MOST REVIEWED TITLES ---
with tab3:
  st.subheader("Most Reviewed Bestselling Books (Unique Titles)")
  top_n_books = st.slider("Number of Top Books to Display", 5, 25, 10)

  top_reviewed = unique_books_df.sort_values(
      "Reviews", ascending=False
  ).head(top_n_books)

  fig_reviews = px.bar(
      top_reviewed,
      x="Reviews",
      y="Name",
      color="Genre",
      orientation="h",
      hover_data=["Author", "User Rating", "Price"],
      labels={"Reviews": "Total Amazon Reviews", "Name": ""},
      color_discrete_sequence=["#1f77b4", "#ff7f0e"],
  )
  fig_reviews.update_layout(yaxis={"categoryorder": "total ascending"})
  st.plotly_chart(fig_reviews, use_container_width=True)

  st.info(
      "**Key Finding:** *Where the Crawdads Sing* leads with **~87,841"
      " reviews**, followed by *The Girl on the Train* (**~79,446**) and"
      " *Becoming* (**~61,133**). Notice how Fiction dominates the highest"
      " review counts despite Non-Fiction having more total entries (310 vs."
      " 240)."
  )

# --- TAB 4: PRICE VS REVIEWS CORRELATION ---
with tab4:
  st.subheader("Does Book Price Affect Review Volume?")

  pearson_r = unique_books_df["Price"].corr(
      unique_books_df["Reviews"], method="pearson"
  )
  spearman_rho = unique_books_df["Price"].corr(
      unique_books_df["Reviews"], method="spearman"
  )

  m1, m2 = st.columns(2)
  m1.metric("Pearson Correlation (r)", f"{pearson_r:.3f}")
  m2.metric("Spearman Rank Correlation (ρ)", f"{spearman_rho:.3f}")

  fig_scatter = px.scatter(
      unique_books_df,
      x="Price",
      y="Reviews",
      color="Genre",
      trendline="ols",
      hover_data=["Name", "Author", "User Rating"],
      opacity=0.65,
      labels={"Price": "List Price ($)", "Reviews": "Number of Reviews"},
      color_discrete_sequence=["#1f77b4", "#ff7f0e"],
  )
  st.plotly_chart(fig_scatter, use_container_width=True)

  st.warning(
      "**Analytical Takeaway:** Price and review count have only a very weak"
      " negative relationship (**Spearman ρ ≈ -0.15, Pearson r ≈ -0.11**)."
      " While lower-priced books attract slightly more reviews, price alone"
      " explains almost none of the variation in popularity."
  )
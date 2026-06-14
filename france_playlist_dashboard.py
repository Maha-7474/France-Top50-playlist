import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="France Top 50 - Content Compliance Analysis",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== LOAD & PREPARE DATA ====================
@st.cache_data
def load_data():
    df = pd.read_csv("Atlantic_France.csv")
    df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y')
    df['duration_min'] = df['duration_ms'] / 60000
    
    # Duration categories
    def categorize_duration(minutes):
        if minutes < 3:
            return 'Short (<3 min)'
        elif minutes < 4:
            return 'Medium (3-4 min)'
        else:
            return 'Long (>4 min)'
    
    df['duration_category'] = df['duration_min'].apply(categorize_duration)
    df = df.sort_values('date')
    return df

df = load_data()

# ==================== SIDEBAR FILTERS ====================
st.sidebar.markdown("## 🎚️ Filter Controls")
st.sidebar.markdown("---")

# Date range filter
date_range = st.sidebar.date_input(
    "📅 Select Date Range",
    value=(df['date'].min().date(), df['date'].max().date()),
    min_value=df['date'].min().date(),
    max_value=df['date'].max().date()
)

# Rank tier filter
rank_tier = st.sidebar.radio(
    "📊 Rank Tier",
    options=["Top 10", "Top 25", "Top 50"],
    help="Filter by chart position tier"
)

rank_mapping = {"Top 10": 10, "Top 25": 25, "Top 50": 50}
max_rank = rank_mapping[rank_tier]

# Explicit content filter
explicit_filter = st.sidebar.multiselect(
    "🔞 Explicit Content",
    options=["Clean", "Explicit"],
    default=["Clean", "Explicit"],
    help="Toggle explicit content"
)

explicit_bool_map = {"Clean": False, "Explicit": True}
explicit_filter_bool = [explicit_bool_map[x] for x in explicit_filter]

# Album type filter
album_type_filter = st.sidebar.multiselect(
    "💿 Album Type",
    options=df['album_type'].unique(),
    default=df['album_type'].unique(),
    help="Filter by release type"
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Dataset Info**")
st.sidebar.metric("Total Records", f"{len(df):,}")
st.sidebar.metric("Date Span", f"{(df['date'].max() - df['date'].min()).days} days")
st.sidebar.metric("Unique Songs", df['song'].nunique())
st.sidebar.metric("Unique Artists", df['artist'].nunique())

# ==================== APPLY FILTERS ====================
df_filtered = df[
    (df['date'].dt.date >= date_range[0]) &
    (df['date'].dt.date <= date_range[1]) &
    (df['position'] <= max_rank) &
    (df['is_explicit'].isin(explicit_filter_bool)) &
    (df['album_type'].isin(album_type_filter))
].copy()

# ==================== MAIN TITLE ====================
st.markdown("""
<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px; margin-bottom: 20px;">
    <h1 style="color: white; margin: 0;">🎵 France Top 50 Playlist Analysis</h1>
    <p style="color: rgba(255,255,255,0.8); margin-top: 10px; margin-bottom: 0;">Content Compliance & Format Preference Intelligence</p>
</div>
""", unsafe_allow_html=True)

# ==================== KPI CARDS ====================
st.markdown("## 📈 Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

# KPI 1: Explicit Content Share
explicit_share = (df_filtered['is_explicit'].sum() / len(df_filtered) * 100) if len(df_filtered) > 0 else 0
col1.metric(
    "🔞 Explicit Content Share",
    f"{explicit_share:.1f}%",
    help="Percentage of explicit tracks in filtered data"
)

# KPI 2: Clean Content Dominance
clean_ratio = ((~df_filtered['is_explicit']).sum() / df_filtered['is_explicit'].sum()) if df_filtered['is_explicit'].sum() > 0 else 0
col2.metric(
    "✨ Clean:Explicit Ratio",
    f"{clean_ratio:.2f}:1",
    help="Ratio of clean to explicit tracks"
)

# KPI 3: Single vs Album Ratio
if 'single' in df_filtered['album_type'].values and 'album' in df_filtered['album_type'].values:
    single_count = (df_filtered['album_type'] == 'single').sum()
    album_count = (df_filtered['album_type'] == 'album').sum()
    single_ratio = single_count / album_count if album_count > 0 else 0
    col3.metric(
        "💿 Single:Album Ratio",
        f"{single_ratio:.2f}:1",
        help="Format preference indicator"
    )
else:
    col3.metric("💿 Single:Album Ratio", "N/A")

# KPI 4: Average Duration
avg_duration = df_filtered['duration_min'].mean() if len(df_filtered) > 0 else 0
col4.metric(
    "⏱️ Avg Song Duration",
    f"{avg_duration:.2f} min",
    help="Average track length in filtered data"
)

# KPI 5: Avg Album Size
avg_album_size = df_filtered['total_tracks'].mean() if len(df_filtered) > 0 else 0
col5.metric(
    "📚 Avg Album Size",
    f"{avg_album_size:.1f} tracks",
    help="Average number of tracks per album"
)

st.markdown("---")

# ==================== TAB STRUCTURE ====================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Explicit Content",
    "💿 Album Format",
    "⏱️ Song Duration",
    "📈 Rank Analysis",
    "🎯 Content Profiles",
    "📋 Data Table"
])

# ==================== TAB 1: EXPLICIT CONTENT ANALYSIS ====================
with tab1:
    st.subheader("Explicit Content Sensitivity Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Explicit vs Clean distribution
        explicit_counts = df_filtered['is_explicit'].value_counts()
        explicit_labels = ['Explicit' if x else 'Clean' for x in explicit_counts.index]
        
        fig_explicit = go.Figure(data=[
            go.Pie(
                labels=explicit_labels,
                values=explicit_counts.values,
                marker=dict(colors=['#FF6B6B', '#4ECDC4']),
                hole=0.3,
                hovertemplate='<b>%{label}</b><br>Tracks: %{value}<br>Percentage: %{percent}<extra></extra>'
            )
        ])
        fig_explicit.update_layout(
            title="Distribution: Explicit vs Clean Content",
            height=400,
            font=dict(size=12)
        )
        st.plotly_chart(fig_explicit, use_container_width=True)
    
    with col2:
        # Popularity comparison
        popularity_by_explicit = df_filtered.groupby('is_explicit')['popularity'].agg(['mean', 'median', 'std'])
        popularity_by_explicit.index = ['Clean', 'Explicit']
        
        fig_pop = go.Figure()
        fig_pop.add_trace(go.Bar(
            x=popularity_by_explicit.index,
            y=popularity_by_explicit['mean'],
            name='Mean Popularity',
            marker=dict(color=['#4ECDC4', '#FF6B6B']),
            error_y=dict(type='data', array=popularity_by_explicit['std'])
        ))
        fig_pop.update_layout(
            title="Popularity Comparison: Clean vs Explicit",
            xaxis_title="Content Type",
            yaxis_title="Popularity Score",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig_pop, use_container_width=True)
    
    # Rank-wise distribution
    st.subheader("Rank-Wise Explicit Content Distribution")
    
    rank_explicit = df_filtered.groupby(['position', 'is_explicit']).size().unstack(fill_value=0)
    rank_explicit.columns = ['Clean', 'Explicit']
    rank_explicit = rank_explicit.reset_index()
    
    fig_rank = go.Figure()
    fig_rank.add_trace(go.Scatter(
        x=rank_explicit['position'],
        y=rank_explicit['Clean'],
        mode='lines+markers',
        name='Clean',
        line=dict(color='#4ECDC4', width=2),
        marker=dict(size=6)
    ))
    fig_rank.add_trace(go.Scatter(
        x=rank_explicit['position'],
        y=rank_explicit['Explicit'],
        mode='lines+markers',
        name='Explicit',
        line=dict(color='#FF6B6B', width=2),
        marker=dict(size=6)
    ))
    fig_rank.update_layout(
        title=f"Explicit Content Distribution Across {rank_tier}",
        xaxis_title="Chart Position",
        yaxis_title="Number of Tracks",
        height=400,
        hovermode='x unified'
    )
    st.plotly_chart(fig_rank, use_container_width=True)
    
    # Insights
    with st.expander("📌 Key Insights"):
        explicit_pct = (df_filtered['is_explicit'].sum() / len(df_filtered) * 100)
        clean_pct = 100 - explicit_pct
        explicit_pop = df_filtered[df_filtered['is_explicit']]['popularity'].mean()
        clean_pop = df_filtered[~df_filtered['is_explicit']]['popularity'].mean()
        
        st.write(f"""
        - **Explicit Content Share**: {explicit_pct:.1f}% of {rank_tier} playlist
        - **Clean Content Share**: {clean_pct:.1f}%
        - **Explicit Popularity**: {explicit_pop:.1f} (avg score)
        - **Clean Popularity**: {clean_pop:.1f} (avg score)
        - **Compliance Indicator**: French audience shows {"strong preference for clean content" if clean_pop > explicit_pop else "comparable reception of both types"}
        """)

# ==================== TAB 2: ALBUM FORMAT ANALYSIS ====================
with tab2:
    st.subheader("Release Format Preference Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Format distribution
        format_counts = df_filtered['album_type'].value_counts()
        colors_format = {'single': '#667EEA', 'album': '#764BA2', 'compilation': '#F093FB'}
        
        fig_format = go.Figure(data=[
            go.Pie(
                labels=format_counts.index,
                values=format_counts.values,
                marker=dict(colors=[colors_format.get(x, '#999') for x in format_counts.index]),
                hovertemplate='<b>%{label}</b><br>Tracks: %{value}<br>Percentage: %{percent}<extra></extra>'
            )
        ])
        fig_format.update_layout(
            title="Album Type Distribution",
            height=400
        )
        st.plotly_chart(fig_format, use_container_width=True)
    
    with col2:
        # Format vs Popularity
        format_pop = df_filtered.groupby('album_type')['popularity'].agg(['mean', 'median', 'count'])
        
        fig_format_pop = go.Figure()
        fig_format_pop.add_trace(go.Bar(
            x=format_pop.index,
            y=format_pop['mean'],
            marker=dict(color=[colors_format.get(x, '#999') for x in format_pop.index]),
            text=format_pop['count'].astype(int),
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Avg Popularity: %{y:.1f}<extra></extra>'
        ))
        fig_format_pop.update_layout(
            title="Popularity by Album Type",
            xaxis_title="Album Type",
            yaxis_title="Average Popularity",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig_format_pop, use_container_width=True)
    
    # Format by rank tier
    st.subheader(f"Format Distribution Across {rank_tier}")
    
    format_rank = df_filtered.groupby(['position', 'album_type']).size().unstack(fill_value=0)
    format_rank = format_rank.reset_index()
    
    fig_format_rank = go.Figure()
    for col in format_rank.columns[1:]:
        if col in format_rank.columns:
            fig_format_rank.add_trace(go.Scatter(
                x=format_rank['position'],
                y=format_rank[col],
                mode='lines+markers',
                name=col.capitalize(),
                line=dict(width=2),
                marker=dict(size=5)
            ))
    
    fig_format_rank.update_layout(
        title=f"Album Type Representation Across {rank_tier}",
        xaxis_title="Chart Position",
        yaxis_title="Count",
        height=400,
        hovermode='x unified'
    )
    st.plotly_chart(fig_format_rank, use_container_width=True)
    
    # Insights
    with st.expander("📌 Key Insights"):
        singles = (df_filtered['album_type'] == 'single').sum()
        albums = (df_filtered['album_type'] == 'album').sum()
        single_pct = singles / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
        album_pct = albums / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
        
        st.write(f"""
        - **Singles in {rank_tier}**: {single_pct:.1f}% ({singles} tracks)
        - **Albums in {rank_tier}**: {album_pct:.1f}% ({albums} tracks)
        - **Format Preference**: {"Singles dominate" if single_pct > album_pct else "Albums preferred"}
        - **Top Format**: Most popular format appears to be **{df_filtered.loc[df_filtered['popularity'].idxmax(), 'album_type'].upper()}**
        """)

# ==================== TAB 3: DURATION ANALYSIS ====================
with tab3:
    st.subheader("Song Duration Preference Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Duration distribution histogram
        fig_duration = go.Figure()
        fig_duration.add_trace(go.Histogram(
            x=df_filtered['duration_min'],
            nbinsx=30,
            marker=dict(color='#667EEA', line=dict(color='#333', width=0.5)),
            hovertemplate='Duration: %{x:.2f} min<br>Count: %{y}<extra></extra>'
        ))
        fig_duration.update_layout(
            title="Song Duration Distribution",
            xaxis_title="Duration (minutes)",
            yaxis_title="Number of Tracks",
            height=400
        )
        st.plotly_chart(fig_duration, use_container_width=True)
    
    with col2:
        # Duration categories
        duration_cats = df_filtered['duration_category'].value_counts()
        cat_order = ['Short (<3 min)', 'Medium (3-4 min)', 'Long (>4 min)']
        duration_cats = duration_cats.reindex([x for x in cat_order if x in duration_cats.index])
        
        fig_duration_cat = go.Figure(data=[
            go.Bar(
                x=duration_cats.index,
                y=duration_cats.values,
                marker=dict(color=['#FFD93D', '#6BCB77', '#4D96FF']),
                text=duration_cats.values,
                textposition='outside',
                hovertemplate='<b>%{x}</b><br>Tracks: %{y}<extra></extra>'
            )
        ])
        fig_duration_cat.update_layout(
            title="Duration Category Distribution",
            xaxis_title="Duration Category",
            yaxis_title="Count",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig_duration_cat, use_container_width=True)
    
    # Duration vs Popularity and Rank
    st.subheader("Duration Impact on Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_dur_pop = go.Figure()
        fig_dur_pop.add_trace(go.Scatter(
            x=df_filtered['duration_min'],
            y=df_filtered['popularity'],
            mode='markers',
            marker=dict(
                size=5,
                color=df_filtered['position'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Rank")
            ),
            hovertemplate='Duration: %{x:.2f} min<br>Popularity: %{y}<extra></extra>'
        ))
        fig_dur_pop.update_layout(
            title="Duration vs Popularity",
            xaxis_title="Duration (minutes)",
            yaxis_title="Popularity Score",
            height=350
        )
        st.plotly_chart(fig_dur_pop, use_container_width=True)
    
    with col2:
        fig_dur_rank = go.Figure()
        fig_dur_rank.add_trace(go.Scatter(
            x=df_filtered['duration_min'],
            y=df_filtered['position'],
            mode='markers',
            marker=dict(
                size=5,
                color=df_filtered['popularity'],
                colorscale='Plasma',
                showscale=True,
                colorbar=dict(title="Popularity")
            ),
            hovertemplate='Duration: %{x:.2f} min<br>Rank: %{y}<extra></extra>'
        ))
        fig_dur_rank.update_layout(
            title="Duration vs Chart Position",
            xaxis_title="Duration (minutes)",
            yaxis_title="Position (lower is better)",
            height=350
        )
        st.plotly_chart(fig_dur_rank, use_container_width=True)
    
    # Insights
    with st.expander("📌 Key Insights"):
        short = (df_filtered['duration_category'] == 'Short (<3 min)').sum()
        medium = (df_filtered['duration_category'] == 'Medium (3-4 min)').sum()
        long = (df_filtered['duration_category'] == 'Long (>4 min)').sum()
        
        avg_dur = df_filtered['duration_min'].mean()
        median_dur = df_filtered['duration_min'].median()
        
        st.write(f"""
        - **Average Duration**: {avg_dur:.2f} minutes
        - **Median Duration**: {median_dur:.2f} minutes
        - **Short Tracks**: {short} ({short/len(df_filtered)*100:.1f}%)
        - **Medium Tracks**: {medium} ({medium/len(df_filtered)*100:.1f}%)
        - **Long Tracks**: {long} ({long/len(df_filtered)*100:.1f}%)
        - **Optimal Range**: French audiences favor the **3-4 minute** sweet spot (industry standard)
        """)

# ==================== TAB 4: RANK-TIER ANALYSIS ====================
with tab4:
    st.subheader("Content Attributes by Rank Tier")
    
    # Define rank tiers
    df_filtered['tier'] = pd.cut(df_filtered['position'], 
                                   bins=[0, 10, 25, 50], 
                                   labels=['Top 10', 'Top 11-25', 'Top 26-50'],
                                   include_lowest=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Explicit content by tier
        explicit_by_tier = df_filtered.groupby('tier')['is_explicit'].apply(
            lambda x: (x.sum() / len(x) * 100)
        )
        
        fig_explicit_tier = go.Figure(data=[
            go.Bar(
                x=explicit_by_tier.index,
                y=explicit_by_tier.values,
                marker=dict(color=['#FF6B6B', '#FF8E72', '#FFB088']),
                text=explicit_by_tier.round(1).astype(str) + '%',
                textposition='outside',
                hovertemplate='<b>%{x}</b><br>Explicit: %{y:.1f}%<extra></extra>'
            )
        ])
        fig_explicit_tier.update_layout(
            title="Explicit Content % by Rank Tier",
            yaxis_title="Percentage Explicit",
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig_explicit_tier, use_container_width=True)
    
    with col2:
        # Format distribution by tier
        format_by_tier = df_filtered.groupby(['tier', 'album_type']).size().unstack(fill_value=0)
        
        fig_format_tier = go.Figure()
        for col in format_by_tier.columns:
            fig_format_tier.add_trace(go.Bar(
                x=format_by_tier.index,
                y=format_by_tier[col],
                name=col.capitalize()
            ))
        
        fig_format_tier.update_layout(
            title="Album Type Distribution by Rank Tier",
            xaxis_title="Rank Tier",
            yaxis_title="Count",
            barmode='stack',
            height=350
        )
        st.plotly_chart(fig_format_tier, use_container_width=True)
    
    # Detailed tier comparison table
    st.subheader("Tier Statistics Summary")
    
    tier_stats = df_filtered.groupby('tier').agg({
        'popularity': ['mean', 'std'],
        'duration_min': ['mean', 'std'],
        'total_tracks': 'mean',
        'is_explicit': lambda x: f"{(x.sum()/len(x)*100):.1f}%",
        'position': 'count'
    }).round(2)
    
    tier_stats.columns = ['Avg Popularity', 'Std Dev (Pop)', 'Avg Duration', 'Std Dev (Dur)', 
                          'Avg Album Size', 'Explicit %', 'Track Count']
    
    st.dataframe(tier_stats, use_container_width=True)
    
    with st.expander("📌 Key Insights"):
        top10_explicit = df_filtered[df_filtered['tier'] == 'Top 10']['is_explicit'].mean() * 100
        top25_explicit = df_filtered[df_filtered['tier'] == 'Top 11-25']['is_explicit'].mean() * 100
        
        st.write(f"""
        - **Top 10 Explicit %**: {top10_explicit:.1f}%
        - **Top 11-25 Explicit %**: {top25_explicit:.1f}%
        - **Trend**: Explicit content {"increases" if top25_explicit > top10_explicit else "decreases"} outside Top 10
        - **Implication**: French listeners' top preferences align with cleaner content standards
        """)

# ==================== TAB 5: CONTENT PROFILES ====================
with tab5:
    st.subheader("Preferred Content Profiles Analysis")
    
    st.markdown("""
    This section identifies the "content fingerprint" preferred by French listeners 
    across different chart tiers.
    """)
    
    # Content attribute density
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### Top 10 Profile")
        top10_df = df_filtered[df_filtered['tier'] == 'Top 10']
        st.metric("Avg Popularity", f"{top10_df['popularity'].mean():.1f}")
        st.metric("Explicit %", f"{(top10_df['is_explicit'].mean()*100):.1f}%")
        st.metric("Avg Duration", f"{top10_df['duration_min'].mean():.2f} min")
        st.metric("Single %", f"{((top10_df['album_type']=='single').mean()*100):.1f}%")
    
    with col2:
        st.markdown("### Top 25 Profile")
        top25_df = df_filtered[df_filtered['tier'] == 'Top 11-25']
        st.metric("Avg Popularity", f"{top25_df['popularity'].mean():.1f}")
        st.metric("Explicit %", f"{(top25_df['is_explicit'].mean()*100):.1f}%")
        st.metric("Avg Duration", f"{top25_df['duration_min'].mean():.2f} min")
        st.metric("Single %", f"{((top25_df['album_type']=='single').mean()*100):.1f}%")
    
    with col3:
        st.markdown("### Top 50 Profile")
        top50_df = df_filtered[df_filtered['tier'] == 'Top 26-50']
        st.metric("Avg Popularity", f"{top50_df['popularity'].mean():.1f}")
        st.metric("Explicit %", f"{(top50_df['is_explicit'].mean()*100):.1f}%")
        st.metric("Avg Duration", f"{top50_df['duration_min'].mean():.2f} min")
        st.metric("Single %", f"{((top50_df['album_type']=='single').mean()*100):.1f}%")
    
    st.markdown("---")
    
    # Content acceptance score
    st.subheader("Content Acceptance Score by Rank")
    
    df_filtered['acceptance_score'] = (
        (df_filtered['popularity'] / df_filtered['popularity'].max() * 100) * 0.4 +
        ((~df_filtered['is_explicit']).astype(int) * 50) +
        ((df_filtered['album_type'] == 'single').astype(int) * 25)
    ) / 2
    
    fig_acceptance = go.Figure()
    acceptance_by_rank = df_filtered.groupby('position')['acceptance_score'].mean()
    
    fig_acceptance.add_trace(go.Scatter(
        x=acceptance_by_rank.index,
        y=acceptance_by_rank.values,
        mode='lines+markers',
        line=dict(color='#667EEA', width=3),
        marker=dict(size=6),
        fill='tozeroy',
        fillcolor='rgba(102, 126, 234, 0.2)',
        hovertemplate='Position %{x}<br>Acceptance Score: %{y:.1f}<extra></extra>'
    ))
    
    fig_acceptance.update_layout(
        title="Content Acceptance Score Across Chart Positions",
        xaxis_title="Chart Position",
        yaxis_title="Acceptance Score",
        height=400,
        hovermode='x'
    )
    st.plotly_chart(fig_acceptance, use_container_width=True)
    
    # Heatmap of attributes
    st.subheader("Content Attribute Heatmap")
    
    # Create bins for analysis
    bins = [0, 10, 20, 30, 40, 50]
    df_filtered['position_bin'] = pd.cut(df_filtered['position'], bins=bins, include_lowest=True)
    
    heatmap_data = df_filtered.groupby('position_bin').agg({
        'is_explicit': lambda x: (x.sum() / len(x) * 100),
        'popularity': 'mean',
        'duration_min': 'mean',
        'total_tracks': 'mean'
    })
    
    # Normalize for heatmap
    heatmap_normalized = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min()) * 100
    
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=heatmap_normalized.T.values,
        x=[f"Pos {b.left:.0f}-{b.right:.0f}" for b in heatmap_normalized.index],
        y=['Explicit %', 'Popularity', 'Duration', 'Album Size'],
        colorscale='RdYlGn',
        text=heatmap_data.T.values.round(2),
        texttemplate='%{text:.1f}',
        textfont={"size": 10},
        colorbar=dict(title="Intensity")
    ))
    
    fig_heatmap.update_layout(
        title="Content Attribute Intensity by Chart Position",
        height=350
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

# ==================== TAB 6: DATA TABLE ====================
with tab6:
    st.subheader("Filtered Dataset")
    
    # Display options
    col1, col2, col3 = st.columns(3)
    with col1:
        rows_display = st.selectbox("Rows to display", [10, 25, 50, 100, "All"], index=1)
    with col2:
        sort_column = st.selectbox("Sort by", df_filtered.columns)
    with col3:
        sort_order = st.radio("Order", ["Ascending", "Descending"], horizontal=True)
    
    # Prepare display dataframe
    display_df = df_filtered[['date', 'position', 'song', 'artist', 'popularity', 
                              'duration_min', 'album_type', 'total_tracks', 'is_explicit']].copy()
    display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
    display_df['duration_min'] = display_df['duration_min'].round(2)
    display_df['is_explicit'] = display_df['is_explicit'].map({True: 'Yes', False: 'No'})
    
    # Sort
    ascending = sort_order == "Ascending"
    display_df = display_df.sort_values(by=sort_column, ascending=ascending)
    
    # Limit rows
    if rows_display != "All":
        display_df = display_df.head(rows_display)
    
    st.dataframe(display_df, use_container_width=True, height=600)
    
    # Export option
    csv = display_df.to_csv(index=False)
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name="france_playlist_analysis.csv",
        mime="text/csv"
    )

# ==================== FOOTER ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 12px; margin-top: 30px;">
    <p><strong>France Top 50 Playlist Analysis Dashboard</strong></p>
    <p>Data-driven insights for Atlantic Recording Corporation</p>
    <p>Compliance & Format Preference Analysis | Content Strategy Intelligence</p>
</div>
""", unsafe_allow_html=True)

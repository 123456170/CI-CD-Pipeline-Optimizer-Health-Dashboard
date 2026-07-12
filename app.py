import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="CI/CD Pipeline Optimizer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# MOCK DATA GENERATION (Simulating Pipeline History)
# ==========================================
@st.cache_data
def load_mock_data():
    # Bottleneck Data
    bottlenecks_df = pd.DataFrame({
        "Step": ["Checkout", "Install Deps", "Build Frontend", "Run Unit Tests", "Docker Build", "Deploy to Staging"],
        "Mean Duration (s)": [12, 145, 320, 410, 180, 60],
        "Std Dev (s)": [2, 45, 110, 150, 20, 10],
        "Variance Flag": ["Normal", "HIGH VARIANCE", "HIGH VARIANCE", "HIGH VARIANCE", "Normal", "Normal"],
        "Critical Path": [True, True, True, True, False, True],
        "Parallelizable": [False, False, True, True, False, False]
    })

    # Flaky Tests Data
    flaky_tests_df = pd.DataFrame({
        "Test Name": [
            "test_user_session_timeout", 
            "test_payment_gateway_callback", 
            "test_concurrent_cart_updates",
            "test_email_delivery_receipt",
            "test_dashboard_widget_render"
        ],
        "Failure Rate (%)": [14.2, 8.5, 18.1, 11.0, 5.2],
        "Time Cost (s)": [45, 120, 30, 60, 15],
        "Disruption Score": [8, 9, 7, 6, 4],
        "Root Cause": [
            "Timing-dependent", 
            "External dependency", 
            "Resource contention", 
            "External dependency", 
            "State pollution"
        ],
        "Fix Pattern": [
            "Mock time/timers, remove sleep()", 
            "Mock API responses, use VCR.py", 
            "Isolate DB transactions, use unique ports", 
            "Mock SMTP server, assert queue state", 
            "Add explicit teardown, clear global state"
        ]
    })

    # Optimization Recommendations
    optimizations = {
        "Priority 1: Immediate Wins (< 1 Hour)": {
            "config": """# .github/workflows/ci.yml
name: CI Pipeline
jobs:
  test:
    strategy:
      matrix:
        shard: [1, 2, 3, 4] # Split tests across 4 runners
    steps:
      - uses: actions/cache@v3
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
      - name: Run Tests
        run: pytest --shard-id=${{ matrix.shard }}""",
            "savings": "Expected 65% reduction in test execution time via parallel sharding and dependency caching.",
            "risk": "Cache invalidation might cause initial slow builds. Sharding requires test suite to be stateless.",
            "rollback": "Revert matrix strategy and disable cache steps in workflow YAML."
        },
        "Priority 2: Medium Effort (1 Day)": {
            "config": """# Dockerfile (Multi-stage build optimization)
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production # Audit & remove unused deps
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html""",
            "savings": "Expected 40% reduction in Docker build time and 70% smaller image size via multi-stage builds and Alpine base.",
            "risk": "Alpine uses musl libc instead of glibc; native node modules might fail to compile.",
            "rollback": "Switch base image back to `node:18` and `nginx:latest`."
        },
        "Priority 3: Architectural (1 Week)": {
            "config": """# turborepo.json / nx.json configuration
{
  "remoteCache": {
    "enabled": true,
    "provider": "aws-s3",
    "bucket": "ci-remote-cache-prod"
  },
  "pipeline": {
    "build": { "dependsOn": ["^build"] },
    "test": { "dependsOn": ["build"] }
  }
}""",
            "savings": "Expected 80% reduction in monorepo build times by skipping unchanged modules via remote caching.",
            "risk": "Requires infrastructure setup for S3 bucket and IAM roles. Cache poisoning if not secured.",
            "rollback": "Disable remote cache in config and fallback to local Turborepo/Nx cache."
        }
    }
    
    return bottlenecks_df, flaky_tests_df, optimizations

bottlenecks_df, flaky_tests_df, optimizations = load_mock_data()

# ==========================================
# HEALTH SCORE CALCULATION
# ==========================================
def calculate_health_score():
    # Simulated metrics
    mean_build_trend = 8.5  # minutes
    success_rate = 94.2     # %
    flaky_count = len(flaky_tests_df)
    p95_build_time = 14.0   # minutes
    
    # Scoring logic (0-25 points each, total 100)
    score = 0
    score += 25 if mean_build_trend < 10 else (15 if mean_build_trend < 15 else 5)
    score += 25 if success_rate > 95 else (15 if success_rate > 90 else 5)
    score += 25 if flaky_count < 3 else (15 if flaky_count < 6 else 5)
    score += 25 if p95_build_time < 15 else (15 if p95_build_time < 20 else 5)
    
    return score, mean_build_trend, success_rate, flaky_count, p95_build_time

health_score, mean_build, success_rate, flaky_count, p95_time = calculate_health_score()

# ==========================================
# UI LAYOUT
# ==========================================
st.title("🚀 CI/CD Pipeline Optimizer & Health Dashboard")
st.markdown("Data-driven analysis for bottleneck identification, flaky test resolution, and pipeline optimization.")

# Sidebar
st.sidebar.header("Pipeline Context")
st.sidebar.selectbox("Repository", ["frontend-monorepo", "backend-api", "data-pipelines"])
st.sidebar.date_input("Analysis Date", value=pd.to_datetime("2026-07-12"))
st.sidebar.metric("Developer Wait Time (Weekly)", "14.2 Hours", delta="-2.1 hrs")

# Health Score Gauge
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=health_score,
        title={'text': "Health Score"},
        gauge={'axis': {'range': [0, 100]}, 'bar': {'color': "darkblue"},
               'steps': [{'range': [0, 50], 'color': "lightgray"}, {'range': [50, 100], 'color': "lightblue"}]}))
    fig.update_layout(height=200, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

with col2: st.metric("Mean Build Time", f"{mean_build} min", "-0.5 min")
with col3: st.metric("Success Rate", f"{success_rate}%", "+1.2%")
with col4: st.metric("Flaky Tests", f"{flaky_count}", "-2")
with col5: st.metric("P95 Build Time", f"{p95_time} min", "-1.0 min")

st.divider()

# Main Tabs
tab1, tab2, tab3 = st.tabs(["🔍 Bottleneck Analysis", "🐞 Flaky Test Detection", "⚡ Optimization Plan"])

with tab1:
    st.subheader("Critical Path & Variance Analysis")
    st.markdown("Identifying sequential steps that dictate minimum build time and flagging reliability risks (Std Dev > 20% of mean).")
    
    # Highlight high variance
    def highlight_variance(val):
        return 'background-color: red; color: white' if val == "HIGH VARIANCE" else ''
        
    st.dataframe(
        bottlenecks_df.style.applymap(highlight_variance, subset=['Variance Flag']),
        use_container_width=True,
        hide_index=True
    )
    
    st.info("**Parallelization Opportunity:** 'Build Frontend' and 'Run Unit Tests' have no dependency relationship and can be executed concurrently, saving ~300s.")

with tab2:
    st.subheader("Flaky Test Triage & Root Cause Analysis")
    st.markdown("Tests failing < 20% of the time on the same code. Ranked by: `frequency × time_cost × developer_disruption`.")
    
    # Calculate composite score for sorting
    flaky_tests_df['Impact Score'] = (flaky_tests_df['Failure Rate (%)'] / 100) * flaky_tests_df['Time Cost (s)'] * flaky_tests_df['Disruption Score']
    flaky_tests_df = flaky_tests_df.sort_values(by='Impact Score', ascending=False)
    
    st.dataframe(flaky_tests_df, use_container_width=True, hide_index=True)
    
    st.subheader("Recommended Fix Patterns")
    for index, row in flaky_tests_df.iterrows():
        with st.expander(f"🛠️ {row['Test Name']} ({row['Root Cause']})"):
            st.write(f"**Root Cause:** {row['Root Cause']}")
            st.write(f"**Fix Pattern:** {row['Fix Pattern']}")

with tab3:
    st.subheader("Prioritized Optimization Roadmap")
    st.markdown("Actionable configuration changes with expected savings, risk assessments, and rollback plans.")
    
    for priority, details in optimizations.items():
        with st.expander(f"🎯 {priority}", expanded=True):
            col_cfg, col_meta = st.columns([2, 1])
            
            with col_cfg:
                st.markdown("**Configuration Change:**")
                st.code(details['config'], language='yaml')
                
            with col_meta:
                st.markdown(f"**Expected Savings:**\n\n{details['savings']}")
                st.markdown(f"**Risk Assessment:**\n\n{details['risk']}")
                st.markdown(f"**Rollback Plan:**\n\n{details['rollback']}")

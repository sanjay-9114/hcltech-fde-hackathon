import streamlit as st          # This is the web UI library (like building a webpage)
import pandas as pd             # This is for tables/spreadsheets (like a 2D vector<vector<string>>)
import plotly.express as px     # This draws interactive charts

# ─── PAGE SETUP (like setting window title) ───
st.set_page_config(page_title="Schedule Conflict Detector", layout="wide")
st.title("🚀 Sanjay's Smart Scheduler")
st.markdown("*Built for: Head of Store Operations, Appliance Repair Co.*")

# ─── SIDEBAR: ASSUMPTIONS (This is what HCLTech wants you to document!) ───
st.sidebar.header("📋 Assumptions & Trade-offs")
st.sidebar.markdown("""
**Assumptions Made:**
1. Two appointments "conflict" if they overlap in time AND share
   the same technician OR the same customer address.
2. All times are in the same timezone (IST).
3. Seed data represents one day's schedule.

**Trade-offs (due to time-box):**
- Used CSV file instead of a database (PostgreSQL in production)
- No user authentication (would add OAuth in production)
- No drag-and-drop rescheduling UI (future enhancement)

**What I'd add with more time:**
- Database backend (PostgreSQL/MySQL)
- API layer with FastAPI
- Email/SMS alerts for conflicts
- Google Calendar integration
- Role-based access control
""")

# ─── LOAD THE DATA ───
# pd.read_csv() reads a CSV file into a table (like reading a file line by line into a 2D array)
df = pd.read_csv("seed_data.csv")

# ─── SECTION 1: DATA OVERVIEW ───
st.header("📊 Today's Schedule Overview")

# st.columns(4) creates 4 boxes side by side (like a horizontal layout)
col1, col2, col3, col4 = st.columns(4)

# .metric() shows a big number with a label — very impressive in demos
col1.metric("Total Appointments", len(df))                          # len(df) = number of rows
col2.metric("Technicians on Duty", df["technician"].nunique())      # nunique() = count of unique values
col3.metric("Locations to Cover", df["address"].nunique())
col4.metric("High Priority Jobs", len(df[df["priority"] == "High"]))  # filter + count

# ─── SECTION 2: FULL SCHEDULE TABLE ───
st.header("📅 Full Schedule")
st.dataframe(df, use_container_width=True)  # displays the entire table, scrollable

# ─── SECTION 3: CONFLICT DETECTION (This is the CORE business logic!) ───
st.header("🚨 Conflict Detection")

# This is the main algorithm — checking every pair of appointments for overlaps
# In C++ terms: nested for loop over a vector, comparing pairs
conflicts = []  # empty list (like vector<map<string,string>>)

for i in range(len(df)):                    # for (int i = 0; i < df.size(); i++)
    for j in range(i + 1, len(df)):         # for (int j = i+1; j < df.size(); j++)
        row1 = df.iloc[i]                   # row1 = df[i]  (access row by index)
        row2 = df.iloc[j]

        # Skip if different dates
        if row1["date"] != row2["date"]:
            continue

        # Check time overlap: two intervals [s1,e1] and [s2,e2] overlap if s1 < e2 AND s2 < e1
        if row1["start_time"] < row2["end_time"] and row2["start_time"] < row1["end_time"]:

            # Same technician = double-booked person
            if row1["technician"] == row2["technician"]:
                conflicts.append({
                    "⚠️ Conflict Type": "🧑‍🔧 Same Technician Double-Booked",
                    "Who/Where": row1["technician"],
                    "Appointment 1": f"{row1['customer']} ({row1['start_time']}–{row1['end_time']})",
                    "Appointment 2": f"{row2['customer']} ({row2['start_time']}–{row2['end_time']})",
                })

            # Same address = two technicians sent to same place
            if row1["address"] == row2["address"] and row1["technician"] != row2["technician"]:
                conflicts.append({
                    "⚠️ Conflict Type": "📍 Same Location Overlap",
                    "Who/Where": f"{row1['address']}, {row1['city']}",
                    "Appointment 1": f"{row1['technician']} ({row1['start_time']}–{row1['end_time']})",
                    "Appointment 2": f"{row2['technician']} ({row2['start_time']}–{row2['end_time']})",
                })

# Display results
if conflicts:
    st.error(f"⚠️ Found {len(conflicts)} scheduling conflicts!")
    conflict_df = pd.DataFrame(conflicts)   # convert list of dicts to table
    st.dataframe(conflict_df, use_container_width=True)
else:
    st.success("✅ No conflicts found!")

# ─── SECTION 4: CHARTS ───
st.header("📈 Analytics")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    # Bar chart: how many appointments per technician
    tech_counts = df["technician"].value_counts().reset_index()
    tech_counts.columns = ["Technician", "Appointments"]
    fig1 = px.bar(tech_counts, x="Technician", y="Appointments",
                  title="Appointments per Technician", color="Appointments")
    st.plotly_chart(fig1, use_container_width=True)

with chart_col2:
    # Pie chart: breakdown by service type
    fig2 = px.pie(df, names="service_type", title="Service Type Distribution")
    st.plotly_chart(fig2, use_container_width=True)

# ─── SECTION 5: PRIORITY FILTER (interactive!) ───
st.header("🔍 Filter by Priority")
selected_priority = st.selectbox("Select priority level:", ["All", "High", "Medium", "Low"])

if selected_priority == "All":
    st.dataframe(df, use_container_width=True)
else:
    filtered = df[df["priority"] == selected_priority]
    st.dataframe(filtered, use_container_width=True)
    st.info(f"Showing {len(filtered)} of {len(df)} appointments")

# ─── FOOTER ───
st.markdown("---")
st.markdown("*Built by [Your Name] | HCLTech FDE Case Study Challenge | Nov 2026*")

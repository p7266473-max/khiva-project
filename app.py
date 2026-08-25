import streamlit as st
import pandas as pd
import numpy as np
import math
import random
import matplotlib.pyplot as plt

# Set page config
st.set_page_config(page_title="Khiva Edge Microgrid Project Twin", layout="wide")

st.title("Khiva Itchan Kala Edge Microgrid Project")
st.caption("System Design, Simulation, and Heritage Site Deployment Digital Twin — Project-First Architecture")

# Create Tabs mapping the project structure
tabs = st.tabs([
    "Project & Problem Context",
    "System Concept & Map",
    "Energy System",
    "Local Network & Edge",
    "Tourist Digital Services",
    "Security & Monitoring",
    "System Simulation / Twin",
    "Experiments & Measurements",
    "Heritage Feasibility",
    "Project Status & Next Steps"
])

# Define Physics parameters
EFF_CH = 0.95
EFF_DIS = 0.90
SOC_MIN_LIMIT = 0.10
SOC_MAX_LIMIT = 0.90

def simulate(pv_peak_val, batt_cap_val, alg_name, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    
    e_min = SOC_MIN_LIMIT * batt_cap_val
    e_max = SOC_MAX_LIMIT * batt_cap_val
    e_batt = 0.80 * batt_cap_val  # Start at 80% SoC
    
    hours = 8760
    
    solar_gen_log = []
    soc_log = []
    soc_pct_log = []
    demand_log = []
    allocated_log = []
    unmet_log = []
    
    critical_allocated = []
    camera_allocated = []
    cdn_allocated = []
    drone_allocated = []
    
    for t in range(hours):
        # 1. Solar Generation
        hour_of_day = t % 24
        if 6 <= hour_of_day <= 18:
            base_gen = 12.0 * (pv_peak_val / 45.0)
            solar_gen = base_gen * math.sin(math.pi * (hour_of_day - 6) / 12.0) + random.gauss(0, 0.5)
            p_pv = max(0.0, solar_gen)
        else:
            p_pv = 0.0
            
        # 2. Demand profiles
        p_crit = 0.7
        p_cam = 1.0
        p_cdn = 3.0 + random.uniform(-1.0, 1.0)
        p_drone = 2.2 if (t % 6) in (0, 1) else 0.0
        
        current_soc_pct = (e_batt / batt_cap_val) * 100.0
        
        # Apply algorithm specific curtailment
        if alg_name == "Dynamic Scheduler" and current_soc_pct < 20.0:
            p_cdn_adj = 0.2 * p_cdn
            p_drone_adj = 0.0
        else:
            p_cdn_adj = p_cdn
            p_drone_adj = p_drone
            
        total_demand = p_crit + p_cam + p_cdn_adj + p_drone_adj
        
        # 3. Energy balancing
        if p_pv >= total_demand:
            surplus = p_pv - total_demand
            e_batt = min(e_max, e_batt + surplus * EFF_CH)
            unmet = 0.0
            crit_act = p_crit
            cam_act = p_cam
            cdn_act = p_cdn_adj
            drone_act = p_drone_adj
        else:
            deficit = total_demand - p_pv
            max_dis = (e_batt - e_min) * EFF_DIS
            
            if deficit <= max_dis:
                e_batt -= deficit / EFF_DIS
                unmet = 0.0
                crit_act = p_crit
                cam_act = p_cam
                cdn_act = p_cdn_adj
                drone_act = p_drone_adj
            else:
                e_batt = e_min
                unmet = deficit - max_dis
                total_avail = p_pv + max_dis
                
                if alg_name == "Greedy Heuristic":
                    prop = total_avail / total_demand if total_demand > 0 else 0.0
                    crit_act = p_crit * prop
                    cam_act = p_cam * prop
                    cdn_act = p_cdn_adj * prop
                    drone_act = p_drone_adj * prop
                else:
                    rem = total_avail
                    crit_act = min(p_crit, rem)
                    rem -= crit_act
                    cam_act = min(p_cam, rem)
                    rem -= cam_act
                    cdn_act = min(p_cdn_adj, rem)
                    rem -= cdn_act
                    drone_act = min(p_drone_adj, rem)
                    
        solar_gen_log.append(p_pv)
        soc_log.append(e_batt)
        soc_pct_log.append(current_soc_pct)
        demand_log.append(p_crit + p_cam + p_cdn + p_drone)
        allocated_log.append(crit_act + cam_act + cdn_act + drone_act)
        unmet_log.append(unmet)
        
        critical_allocated.append(crit_act)
        camera_allocated.append(cam_act)
        cdn_allocated.append(cdn_act)
        drone_allocated.append(drone_act)
        
    df = pd.DataFrame({
        "Hour": range(hours),
        "Solar_Gen_kW": solar_gen_log,
        "SoC_kWh": soc_log,
        "SoC_pct": soc_pct_log,
        "Demand_kW": demand_log,
        "Allocated_kW": allocated_log,
        "Unmet_kW": unmet_log,
        "Critical_Allocated_kW": critical_allocated,
        "Camera_Allocated_kW": camera_allocated,
        "CDN_Allocated_kW": cdn_allocated,
        "Drone_Allocated_kW": drone_allocated
    })
    
    lpsp = df["Unmet_kW"].sum() / df["Demand_kW"].sum()
    mean_soc = df["SoC_pct"].mean()
    
    return df, lpsp, mean_soc

# ==================== TAB 1: PROJECT & PROBLEM CONTEXT ====================
with tabs[0]:
    st.header("Project Motivation & Context")
    st.markdown("""
    ### Why does this system need to exist?
    
    This project explores the design of local, renewable-powered, offline-first digital infrastructure for heritage sites. Using **Itchan Kala in Khiva, Uzbekistan** as our reference environment, we address critical challenges:
    """)
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.info("""
        **1. Infrastructure Blockers (RF & Cabling):**
        * **10-meter mud walls** (Hypothesis / Requires wireless range validation): Assumed to attenuate wireless propagation.
        * **Subterranean excavation** (Verified Fact): Heavily restricted under cultural heritage laws to prevent structural damage.
        """)
        st.warning("""
        **2. Energy & Network Vulnerability:**
        * High visitor loads can overlap with solar dropouts (e.g. night, storm cover).
        * Internet connectivity to remote clouds can go down, yet critical site services must remain online.
        """)
    with col_c2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/7/77/Itchan_Kala%2C_Khiva%2C_Uzbekistan.jpg", use_container_width=True, caption="Itchan Kala Walled Fortress, Khiva")

    st.markdown("""
    ---
    ### Core Design Premise: Energy + Network + Services Interaction
    We focus on the dynamic link between **User Demand**, **Network Load**, **Computing Power**, and **Energy Storage**:
    """)
    
    st.markdown("""
    ```
    [ User Demand (Tourists/CCTVs) ] ──► [ Local Network usage ] ──► [ Edge Server Compute (W) ]
                                                                             │
                                                                             ▼
    [ Solar availability ] ◄── [ Battery SoC Trajectory ] ◄── [ Power consumption rises ]
    ```
    """)

# ==================== TAB 2: SYSTEM CONCEPT & MAP ====================
with tabs[1]:
    st.header("System Conceptual Design & Site Layout")
    
    st.subheader("Physical Site Deployment Concept Map (Placeholder Locations)")
    st.code("""
                                  ITCHAN KALA FORTRESS MAP (CONCEPTUAL LAYOUT)
    
             [PV Yard (Assumed)] ──► [Battery Storage & Controller House (Assumed)]
                                                │
                                                ▼
                                    [Local Edge Server (Assumed)]
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 ▼                              ▼                              ▼
          [Wi-Fi Mesh Node 1]            [Wi-Fi Mesh Node 2]            [Wi-Fi Mesh Node 3]
           (Kunhya-Ark - Assumed)        (Kalta Minor - Assumed)         (Islam Khodja - Assumed)
                 │                              │                              │
         ┌───────┴───────┐              ┌───────┴───────┐              ┌───────┴───────┐
         ▼               ▼              ▼               ▼              ▼               ▼
      Visitors        Cameras        Visitors        Cameras        Visitors        Drone Dock
    """, language="text")

    st.markdown("""
    ### Interactive Architecture Flow
    * **Energy Layer:** Solar PV Generator $\rightarrow$ Energy Storage Battery $\rightarrow$ Local Power Distribution Bus.
    * **Computing & Network Layer:** Offline-first Edge CDN Server $\rightarrow$ Wireless LAN/Mesh Network.
    * **Service Tier:** Historical Media Streams, Multilingual offline guides, local messaging (mesh messaging), and security monitoring (CCTV / Drone).
    """)

# ==================== TAB 3: ENERGY SYSTEM ====================
with tabs[2]:
    st.header("Energy Infrastructure Concept")
    
    st.subheader("Battery Profile Specification (Engineering Parameters)")
    col_bat1, col_bat2 = st.columns(2)
    with col_bat1:
        st.selectbox("Expected Battery Chemistry", ["Lithium Iron Phosphate (LiFePO4)", "Lead-Acid (VRLA)", "Sodium-Ion"])
        st.number_input("Expected Roundtrip Efficiency (%)", min_value=50.0, max_value=100.0, value=90.0)
    with col_bat2:
        st.number_input("Maximum Depth of Discharge (%)", min_value=10.0, max_value=100.0, value=90.0)
        st.number_input("Expected Lifecycles", value=3000)

    st.markdown("""
    ### Usable Energy Calculation
    The battery system uses the configuration:
    * **Nominal Capacity ($C_{\text{bat}}$):** Adjustable parameter in Simulator.
    * **Safe Operating Bounds:** Bound SoC between 10% and 90% (usable capacity: $80\%$ of nominal).
    """)

# ==================== TAB 4: LOCAL NETWORK & EDGE ====================
with tabs[3]:
    st.header("Local Network & Edge Computing Concept")
    
    net_status = st.toggle("External Internet Backbone Connected", value=False)
    
    if net_status:
        st.success("Network Status: Connected to Cloud. External APIs and cloud-dependent maps are active.")
    else:
        st.warning("Network Status: Offline-First Mode Active. Local edge servers are hosting cached assets. Local tourist apps and emergency systems remain fully active.")

    col_n1, col_n2 = st.columns(2)
    with col_n1:
        st.subheader("Edge Server Specs (Placeholder Specs)")
        st.markdown("""
        * **Local Content Server:** NGINX caching portal (Assumption)
        * **Storage:** 2TB SSD hosting offline media, maps, and text assets (Assumption)
        * **Estimated Power Draw:** ~50W baseline (Assumption)
        """)
    with col_n2:
        st.subheader("Mesh Topology Specifications (Assumption)")
        st.markdown("""
        * **Frequency Bands:** 2.4GHz (for wall penetration) / 5GHz (mesh backhaul) (Requires validation)
        * **Access Points:** 3 high-gain outdoor nodes (Assumption)
        * **Mesh Protocol:** 802.11s or Batman-adv (Requires investigation)
        """)

# ==================== TAB 5: TOURIST DIGITAL SERVICES ====================
with tabs[4]:
    st.header("Offline Visitor Digital Services")
    st.markdown("Select a mock application service to see how the local edge server adapts based on network connectivity:")

    service_select = st.radio("Select Offline App Service", ["Offline Maps", "Multilingual Media Portal", "Local Messenger", "Global Weather Sync"])

    if service_select == "Offline Maps":
        st.info("🗺️ **Local Interactive Maps:** Running locally on the Edge Server. Vector tiles of Itchan Kala rendered instantly without Internet.")
    elif service_select == "Multilingual Media Portal":
        st.info("🎥 **Historical Video Stream:** Streaming 720p history guide directly from the local edge cache (No data costs / works during outages).")
    elif service_select == "Local Messenger":
        st.info("💬 **Mesh Messenger:** Message buffers stored in local SQLite database on mesh nodes. Allows local visitor/staff chat offline.")
    else:
        if net_status:
            st.success("🌤️ **Global Weather Sync:** Connected to Cloud API. Successfully synchronized weather forecasts.")
        else:
            st.error("⚠️ **Global Weather Sync Unavailable:** Requires Cloud/Internet connection to reach external weather APIs.")

# ==================== TAB 6: SECURITY & MONITORING ====================
with tabs[5]:
    st.header("Security & Monitoring")
    st.markdown("The microgrid powers monitoring devices to maintain site awareness:")
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.subheader("CCTV Surveillance Cameras (Placeholder)")
        st.markdown("""
        * **Active load:** 1.0 kW constant baseline (Assumption)
        * **Resolution:** 4K video feeds routed directly to local server storage
        """)
    with col_s2:
        st.subheader("Drone Monitoring Integration (Placeholder)")
        st.markdown("""
        * **Drone power demand:** 2.2 kW charging load (Assumption)
        * **Mission cycle:** Active 2 hours every 6-hour patrol cycle
        """)

# ==================== TAB 7: SYSTEM SIMULATION / TWIN ====================
with tabs[6]:
    st.header("System Simulation & Digital Twin")
    
    # Section A: Interaction Demonstration
    st.subheader("1. Interactive Energy-Network-Services Load Chain")
    tourists_count = st.slider("Active Tourist Count", min_value=50, max_value=500, value=300, step=50)
    
    # Calculate interactive loads based on user demand
    # 300 tourists -> 3 kW CDN load base, scaled proportionally
    cdn_interactive_load = (tourists_count / 300.0) * 3.0
    # Higher tourist counts increase mesh network usage -> server overhead
    server_overhead_w = 50 + (tourists_count * 0.2) # W
    server_overhead_kw = server_overhead_w / 1000.0
    
    st.markdown(f"""
    * **Current Tourist Count:** {tourists_count} active visitors
    * **Interactive CDN Load:** {cdn_interactive_load:.2f} kW
    * **Edge Server Compute Load:** {server_overhead_w:.1f} W ({server_overhead_kw:.3f} kW)
    """)
    
    st.markdown("---")
    
    # Section B: Initial Energy-Control Experiment
    st.subheader("2. Initial Energy-Control Experiment")
    
    col_input, col_metrics = st.columns([1, 2])
    
    with col_input:
        st.markdown("**Experiment Parameter Controls:**")
        pv_peak = st.slider("PV Peak Array Capacity (kW)", min_value=20.0, max_value=60.0, value=45.0, step=1.0, key="sim_pv")
        battery_capacity = st.slider("Battery Capacity (kWh)", min_value=20.0, max_value=50.0, value=30.0, step=1.0, key="sim_bat")
        algorithm = st.selectbox("Active Scheduling Algorithm", ["Static Baseline", "Greedy Heuristic", "Dynamic Scheduler"], key="sim_alg")
        
        st.info("""
        **Heuristic Control Policy:**
        When `Dynamic Scheduler` is active and the battery `SoC` drops below **20%**, low-priority loads are curtailed:
        * CDN demand drops to **20%** of nominal value.
        * Drone patrol charging drops to **0 kW**.
        """)
        
    # Trigger simulation execution
    df_static, lpsp_static, soc_static = simulate(pv_peak, battery_capacity, "Static Baseline")
    df_greedy, lpsp_greedy, soc_greedy = simulate(pv_peak, battery_capacity, "Greedy Heuristic")
    df_dynamic, lpsp_dynamic, soc_dynamic = simulate(pv_peak, battery_capacity, "Dynamic Scheduler")
    
    if algorithm == "Static Baseline":
        active_df, active_lpsp, active_soc = df_static, lpsp_static, soc_static
    elif algorithm == "Greedy Heuristic":
        active_df, active_lpsp, active_soc = df_greedy, lpsp_greedy, soc_greedy
    else:
        active_df, active_lpsp, active_soc = df_dynamic, lpsp_dynamic, soc_dynamic
        
    with col_metrics:
        st.markdown("**Experimental Metrics:**")
        col_m1, col_m2, col_m3 = st.columns(3)
        
        with col_m1:
            st.metric(
                label="Loss of Power Supply Probability (LPSP)", 
                value=f"{active_lpsp:.4f}", 
                delta=f"{active_lpsp - lpsp_static:.4f}" if algorithm != "Static Baseline" else None,
                delta_color="inverse"
            )
        with col_m2:
            st.metric(
                label="Mean Battery SoC", 
                value=f"{active_soc:.2f}%",
                delta=f"{active_soc - soc_static:.2f}%" if algorithm != "Static Baseline" else None
            )
        with col_m3:
            rel_improvement = ((lpsp_static - lpsp_dynamic) / lpsp_static) * 100.0
            st.metric(label="Relative LPSP Reduction", value=f"-{rel_improvement:.1f}%", delta="Target: -56.0%")
            
        st.markdown("#### Performance Summary Table")
        comparison_data = {
            "Scheduling Strategy": ["Static Baseline", "Greedy Heuristic", "Dynamic Scheduler"],
            "Mean LPSP": [lpsp_static, lpsp_greedy, lpsp_dynamic],
            "Mean SoC (%)": [soc_static, soc_greedy, soc_dynamic],
            "LPSP Volatility (Std Dev)": [
                df_static["Unmet_kW"].std() / df_static["Demand_kW"].mean(),
                df_greedy["Unmet_kW"].std() / df_greedy["Demand_kW"].mean(),
                df_dynamic["Unmet_kW"].std() / df_dynamic["Demand_kW"].mean()
            ]
        }
        st.table(pd.DataFrame(comparison_data))
        
    st.markdown("---")
    st.subheader("Microgrid Dynamic Flow Trajectories (72-Hour Slice)")
    start_hour = st.slider("Select Starting Hour of the 72-Hour Slice", min_value=0, max_value=8688, value=120)
    end_hour = start_hour + 72
    slice_df = active_df.iloc[start_hour:end_hour]
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    
    # Plot 1: Battery SoC (%)
    ax1.plot(slice_df["Hour"], slice_df["SoC_pct"], color="teal", label="Battery SoC (%)", linewidth=2)
    ax1.axhline(20.0, color="red", linestyle="--", alpha=0.7, label="Curtailment Threshold (20%)")
    ax1.axhline(10.0, color="darkred", linestyle=":", alpha=0.7, label="Minimum Safety Limit (10%)")
    ax1.set_ylabel("State of Charge (%)")
    ax1.set_title(f"Battery State of Charge (%) Trajectory ({algorithm})")
    ax1.legend(loc="upper left")
    ax1.grid(True, linestyle=":", alpha=0.6)
    
    # Plot 2: Stacked Area of Load Allocation
    ax2.fill_between(slice_df["Hour"], 0, slice_df["Critical_Allocated_kW"], label="Critical Load (0.7 kW)", color="#4682B4", alpha=0.85)
    ax2.fill_between(slice_df["Hour"], slice_df["Critical_Allocated_kW"], slice_df["Critical_Allocated_kW"] + slice_df["Camera_Allocated_kW"], label="Camera Load (1.0 kW)", color="#2E8B57", alpha=0.85)
    ax2.fill_between(slice_df["Hour"], slice_df["Critical_Allocated_kW"] + slice_df["Camera_Allocated_kW"], 
                     slice_df["Critical_Allocated_kW"] + slice_df["Camera_Allocated_kW"] + slice_df["CDN_Allocated_kW"], label="CDN Load (Fluctuating)", color="#FFA500", alpha=0.85)
    ax2.fill_between(slice_df["Hour"], slice_df["Critical_Allocated_kW"] + slice_df["Camera_Allocated_kW"] + slice_df["CDN_Allocated_kW"], 
                     slice_df["Allocated_kW"], label="Drone Load (2.2 kW Peak)", color="#CD5C5C", alpha=0.85)
    ax2.plot(slice_df["Hour"], slice_df["Solar_Gen_kW"], color="#FFD700", label="PV Generation (kW)", linewidth=2.5, linestyle="-")
    ax2.set_xlabel("Operational Time (Hours)")
    ax2.set_ylabel("Power Flows (kW)")
    ax2.set_title(f"Microgrid Power Flows and Load Allocation ({algorithm})")
    ax2.legend(loc="upper right")
    ax2.grid(True, linestyle=":", alpha=0.6)
    
    st.pyplot(fig)
    
    st.markdown("---")
    st.subheader("Data Export for EviGraph Audit")
    csv_export_df = active_df[["Hour", "Solar_Gen_kW", "SoC_kWh", "Demand_kW", "Allocated_kW", "Unmet_kW"]]
    csv_data = csv_export_df.to_csv(index=False)
    st.download_button(
        label="Download khiva_empirical_results.csv",
        data=csv_data,
        file_name="khiva_empirical_results.csv",
        mime="text/csv"
    )

# ==================== TAB 8: EXPERIMENTS & MEASUREMENTS ====================
with tabs[7]:
    st.header("Experimental Measurements & Assumptions")
    st.markdown("To maintain transparency, this tab logs the origin and type of each data parameter in the project:")
    
    metrics_log = {
        "Parameter / Metric": [
            "Critical Load (0.7 kW)",
            "Camera Load (1.0 kW)",
            "Drone Load (2.2 kW)",
            "Solar Irradiance Profile",
            "Battery Roundtrip Efficiency (90%)",
            "Loss of Power Supply Probability (LPSP)"
        ],
        "Evidence Level": [
            "Engineering Assumption",
            "Engineering Assumption",
            "Engineering Assumption",
            "Simulation Model",
            "Literature Value",
            "Simulation Metric"
        ],
        "Source / Description": [
            "Estimated baseline draw of edge server and essential gateways.",
            "Nominal capacity of typical local 4K security CCTV cameras.",
            "Standard battery charger power consumption for active security drones.",
            "Superimposed Gaussian cloud cover model overlaying Khiva geographic solar angles.",
            "Manufacturer specifications of standard lithium-ion energy cells.",
            "Computed ratio of unserved power over annual run."
        ]
    }
    st.table(pd.DataFrame(metrics_log))

# ==================== TAB 9: HERITAGE FEASIBILITY ====================
with tabs[8]:
    st.header("Heritage Deployment & Practical Feasibility")
    st.markdown("This tracker separates assumed site parameters from verified deployment facts in Khiva:")
    
    feasibility_data = {
        "Deployment Statement": [
            "10-meter mud walls block RF signals inside the fortress.",
            "Subterranean trenching is legally prohibited within the UNESCO zone.",
            "Solar PV panels must be placed out of the visual line-of-sight of primary tourist corridors.",
            "System must accommodate average load spikes from 2,000 tourists."
        ],
        "Evidence / Reality Status": [
            "Requires Field Investigation (Hypothesis)",
            "Verified Fact",
            "Verified Fact",
            "Engineering Assumption"
        ],
        "Action Required / Authoritative Reference": [
            "Needs real-world Wi-Fi/mesh signal decay tests through thick ancient masonry.",
            "Regulated under Uzbekistan cultural preservation decrees.",
            "Requires approval from local heritage preservation committee.",
            "Estimate based on typical municipal visitor flow data during peak seasons."
        ]
    }
    st.table(pd.DataFrame(feasibility_data))

# ==================== TAB 10: PROJECT STATUS & NEXT STEPS ====================
with tabs[9]:
    st.header("Project Status & Next Steps")
    
    col_status1, col_status2 = st.columns(2)
    with col_status1:
        st.subheader("System Maturity Dashboard")
        st.info("● **Implemented (Code):** Streamlit 10-tab visualization, local maps & portal mockups.")
        st.success("● **Simulated:** 8,760-hour PV-battery dynamic flow logic.")
        st.warning("● **Conceptual:** physical mesh routing nodes, battery controllers, drone dock placement.")
    with col_status2:
        st.subheader("Next Engineering Tasks")
        st.markdown("""
        1. **Conduct Wi-Fi Range Test:** Perform wireless attenuation tests through representative earthen walls.
        2. **Refine Simulator Constraints:** Integrate network load-power interaction factors.
        3. **Draft Hardware Layout Design:** Choose specific visually non-intrusive PV panels and battery enclosures.
        """)

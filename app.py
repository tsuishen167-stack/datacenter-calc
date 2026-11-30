import streamlit as st

st.set_page_config(page_title="How Many Data Centers Does the World Need?", layout="centered")

st.markdown(
    """
    <style>
    [data-testid="stMetricValue"] { font-size: 3rem; }
    [data-testid="stMetricLabel"] p { font-size: 1.2rem; }
    .compare { font-size: 1.8rem; font-weight: 600; margin-top: 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("How Many Data Centers Does the World Need?")

# --- 0. Why this matters ---
st.info(
    "**\"Compute is clearly our new utility, like electricity — more like the internet infra.\"**\n\n"
    "Like electricity and fiber internet before it, the question is no longer IF everyone gets it, "
    "but HOW MUCH must be built so everyone can use it cheaply."
)
st.caption(
    "*\"As a utility, nobody doubts it. But there is poverty — places where even water costs much to run. "
    "Free AI usage? I don't think so. Making AI a utility that everyone can use — "
    "that should be one of this generation's achievements.\"*"
)

# --- The world today ---
st.header("The world today (real numbers)")
c1, c2 = st.columns(2)
c1.metric("Total data centers", "~11,800")
c1.caption("US ~5,400")
c2.metric("Hyperscale data centers", "1,360")
c3, c4 = st.columns(2)
c3.metric("Total capacity", "~100 GW")
c4.metric("World population", "8.2 billion")

st.divider()

# --- Calculator ---
st.header("Calculator")
people_bn = st.slider("People to give AI to (billions)", 0.5, 8.2, 8.2, 0.1)

LEVELS = {
    "Light (2 watts per person: chat, translation, study)": 2,
    "Standard (10 watts)": 10,
    "Heavy (25 watts: rich-country level)": 25,
}
level = st.radio("How much AI per person", list(LEVELS.keys()), index=1)
watts = LEVELS[level]

# --- Results ---
CENTER_MW = 100
COST_PER_GW_BN = 12
TODAY_AI_GW = 40

gw = people_bn * 1e9 * watts / 1e9          # watts -> GW
centers = gw * 1000 / CENTER_MW
cost_bn = gw * COST_PER_GW_BN
times = gw / TODAY_AI_GW

st.header("Results")
r1, r2 = st.columns(2)
r1.metric("AI power needed", f"{gw:,.0f} GW")
r2.metric("Big AI data centers needed", f"{centers:,.0f}")
st.caption("1 center = 100 MW")
st.metric("Building cost", f"${cost_bn:,.0f} billion  (${cost_bn / 1000:,.1f} trillion)")
st.caption("At $12 billion per GW")

st.markdown(
    f'<div class="compare">That is about {times:,.1f} times today\'s AI capacity (40 GW).</div>',
    unsafe_allow_html=True,
)


st.divider()

# =====================================================================
# 1. How much must we provide?
# =====================================================================
st.header("How much must we provide?")

HOURS_PER_YEAR = 8760

people_served_bn = st.slider("People served (billions)", 0.5, 8.2, 8.0, 0.1,
                             help="8 billion is about everyone on Earth.")
kwh_per_person = st.slider("AI power per person per year (kWh)", 0, 250, 88, 1,
                           help="88 kWh a year is the same as 10 watts running all day, every day.")
center_mw = st.slider("Size of one data center (MW)", 10, 1000, 100, 10)

# kWh -> TWh: divide by 1,000,000,000
total_twh = people_served_bn * 1e9 * kwh_per_person / 1e9
# TWh per year -> average GW: divide by hours in a year (8,760), times 1,000
avg_gw = total_twh * 1000 / HOURS_PER_YEAR
num_centers = avg_gw * 1000 / center_mw

p1, p2 = st.columns(2)
p1.metric("Total power needed", f"{total_twh:,.0f} TWh per year")
p2.metric("Data centers needed", f"{num_centers:,.0f}")
st.caption(
    f"Math: {people_served_bn:.1f} billion people × {kwh_per_person} kWh = {total_twh:,.0f} TWh a year. "
    f"Spread over the {HOURS_PER_YEAR:,} hours in a year, that is about {avg_gw:,.0f} GW running nonstop, "
    f"or {num_centers:,.0f} data centers of {center_mw} MW."
)

IEA_2024_TWH = 415
IEA_2030_TWH = 945
st.markdown(
    f'<div class="compare">All data centers in the world used about {IEA_2024_TWH} TWh in 2024. '
    f'The IEA expects about {IEA_2030_TWH} TWh by 2030 — about as much electricity as the whole '
    f'country of Japan uses in a year.</div>',
    unsafe_allow_html=True,
)
st.write(f"Your choice above is about **{total_twh / IEA_2024_TWH:,.1f}×** the 2024 total "
         f"and **{total_twh / IEA_2030_TWH:,.1f}×** the 2030 forecast.")

st.divider()

# =====================================================================
# 2. The planet cost
# =====================================================================
st.header("The planet cost")

st.metric("Electricity", f"{total_twh:,.0f} TWh per year")

# CO2 is a choice, not a fact: it depends on how the power is made.
# These two values are assumptions the user can change.
POWER_MIX = {
    "Clean power (sun, wind, water, nuclear)": 0.05,
    "Coal-heavy power": 0.9,
}
mix = st.radio("Where does the power come from?", list(POWER_MIX.keys()), horizontal=True)
co2_per_kwh = st.number_input(
    "CO2 per kWh (kg) — an assumption, change it if you like",
    min_value=0.0, max_value=1.5, value=POWER_MIX[mix], step=0.05, key=f"co2_{mix}",
)
total_kwh = total_twh * 1e9
co2_mt = total_kwh * co2_per_kwh / 1e9   # kg -> million tonnes
st.metric("CO2 per year", f"{co2_mt:,.0f} million tonnes")
st.caption(f"Math: {total_twh:,.0f} TWh = {total_kwh:,.0f} kWh × {co2_per_kwh:.2f} kg = {co2_mt:,.0f} million tonnes. "
           "Same computers, different power — very different CO2.")

wue = st.slider("Water used per kWh (litres)", 0.0, 1.8, 0.27, 0.01,
                help="0.27 is about what Microsoft reports for its data centers.")
litres = total_kwh * wue
OLYMPIC_POOL_L = 50 * 25 * 2 * 1000   # 50 m × 25 m × 2 m deep = 2,500 m³ = 2,500,000 litres
pools = litres / OLYMPIC_POOL_L
st.metric("Water per year", f"{litres / 1e9:,.0f} billion litres")
st.caption(f"That is about {pools:,.0f} Olympic pools. "
           f"(One pool is 50 m × 25 m × 2 m = 2.5 million litres. "
           f"{total_kwh:,.0f} kWh × {wue:.2f} L = {litres:,.0f} L.)")

st.divider()

# =====================================================================
# 3. Data centers in space
# =====================================================================
st.header("Data centers in space")
st.markdown("""
- **SpaceX's "Starmind":** the FCC approved up to **1,000,000 satellites** for AI data centers in space. First launches are planned for **2027**.
- **Power is the easy part:** in space, sunlight is stronger and almost never blocked. Power is nearly free and endless.
- **Cooling is the HARD part:** space is a vacuum, and a vacuum carries NO heat away. So the satellites need huge radiator panels to get rid of their heat.
- **Scale:** tens of kilowatts per satellite × 1,000,000 satellites = tens of gigawatts. That is like adding a whole large country's data-center fleet in the sky.
""")

st.divider()

# =====================================================================
# 4. The Balance — Risks vs Protection
# =====================================================================
st.header("The Balance — Risks vs Protection")
st.write("More compute speeds up AI. That brings BOTH dangers and protections. "
         "Move the sliders and watch the balance move.")
st.warning("**A thinking tool, not a prediction.** The levels come from a simple formula (shown below), not from data.")

left, right = st.columns(2)
with left:
    st.subheader("⚠️ Threats")
    st.error("**Faster general AI** — more compute can bring 全知能AI (general / superintelligent AI) sooner, before safety is ready.")
    st.error("**Misuse by bad actors** — AI makes harmful things easier: terrorism planning, cyber attacks, and weapons that are easier to design.")
    st.error("**Attack tools for everyone** — the same AI that helps can be copied and used by anyone, anywhere.")
with right:
    st.subheader("🛡️ Protections")
    st.success("**Cyber defense** — AI watches networks and stops attacks faster than humans can.")
    st.success("**Threat detection** — AI spots dangerous research, plots, and attacks earlier.")
    st.success("**Safer science** — AI helps design medicines and safety tools, and can check dangerous work before it spreads.")

STEPS_COMPUTE = ["Slow", "Steady", "Fast", "Faster", "Very fast"]
STEPS_DELAY = ["None", "Small", "Some", "Large", "Strong pause"]
STEPS_SAFETY = ["Low", "Some", "Medium", "More", "High"]

compute = STEPS_COMPUTE.index(st.select_slider("Compute growth", STEPS_COMPUTE, value="Fast"))
delay = STEPS_DELAY.index(st.select_slider("Delay / slow-down", STEPS_DELAY, value="None"))
st.caption("Slowing AI down delays the dangers — and also delays the shields.")
safety = STEPS_SAFETY.index(st.select_slider(
    "Safety effort (money and rules for safety, testing, and control)", STEPS_SAFETY, value="Some"))

# --- The simple formula (each slider is 0 to 4) ---
# Compute raises both sides (shields a bit less, unless safety work keeps up).
# Delay lowers both sides by the same amount.
# Safety effort lowers threats and raises protections.
threat = 2 + 1.0 * compute - 0.5 * delay - 0.5 * safety
shield = 2 + 0.75 * compute - 0.5 * delay + 0.5 * safety
balance = shield - threat


def level(score):
    if score < 3:
        return "Low"
    if score < 5:
        return "Medium"
    return "High"


m1, m2 = st.columns(2)
m1.metric("Threats", level(threat))
m2.metric("Protections", level(shield))

# Marker position: balance runs from -4 (all threats) to +4 (all protections)
pos = (max(-4.0, min(4.0, balance)) + 4) / 8 * 100
st.markdown(
    f"""
    <div style="display:flex;justify-content:space-between;font-weight:700;font-size:1.1rem;margin-top:1rem;">
      <span>⚠️ THREATS</span><span>PROTECTIONS 🛡️</span>
    </div>
    <div style="position:relative;height:28px;border-radius:14px;
                background:linear-gradient(to right,#e5484d,#d9d9d9 50%,#30a46c);">
      <div style="position:absolute;left:{pos}%;top:-6px;transform:translateX(-50%);
                  width:8px;height:40px;border-radius:4px;background:#111;border:2px solid #fff;"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if balance <= -0.75:
    msg = "Right now the dangers grow faster than the shields."
elif balance >= 1.5:
    msg = "The shields are keeping up — safety effort is doing its job."
else:
    msg = "Dangers and shields are growing at about the same speed."
st.markdown(f'<div class="compare">{msg}</div>', unsafe_allow_html=True)

with st.expander("See the formula"):
    st.code(
        "Each slider goes from 0 to 4.\n"
        "Threats     = 2 + 1.00 × compute − 0.5 × delay − 0.5 × safety\n"
        "Protections = 2 + 0.75 × compute − 0.5 × delay + 0.5 × safety\n"
        "Level: under 3 = Low, 3 to under 5 = Medium, 5 or more = High\n"
        "Balance = Protections − Threats",
        language=None,
    )
    st.write("These weights are a simple guess to help you think. They are not measured.")

st.divider()
st.caption("Rough estimates for thinking, not engineering numbers.")

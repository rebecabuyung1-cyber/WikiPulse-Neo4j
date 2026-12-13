
import html
import json
import time
from datetime import datetime, timezone, timedelta

import streamlit as st
import pandas as pd
import altair as alt

from common import driver, read_query, LOG


# ==========================================================
# 01. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="WikiPulse | Graph Analytics",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

WIB = timezone(timedelta(hours=7))

BLUE = "#38BDF8"
PURPLE = "#A78BFA"
LAVENDER = "#C4B5FD"
INK = "#263457"
MUTED = "#64748B"


# ==========================================================
# 02. CUSTOM DESIGN SYSTEM
# ==========================================================


st.html("""
<style>

:root {
    --blue: #5276e7;
    --purple: #9365e9;
    --ink: #252749;
    --muted: #777d99;
}

.stApp {
    background:
        radial-gradient(
            ellipse at 95% 5%,
            #e9e2ff 0%,
            transparent 35%
        ),
        radial-gradient(
            ellipse at 10% 80%,
            #e1edff 0%,
            transparent 35%
        ),
        linear-gradient(
            145deg,
            #f7faff,
            #f4f1ff
        );
    color: #252749;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1500px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #ffffff,
        #f5f1ff
    );
    border-right: 1px solid #e6e2f4;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #353956;
}

[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 {
    color: #252749;
    letter-spacing: -0.035em;
}

[data-testid="stCaptionContainer"] {
    color: #777d99;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 8px;
    margin-bottom: 24px;
}

.brand-icon {
    width: 46px;
    height: 46px;
    flex-shrink: 0;
    display: grid;
    place-items: center;
    background: linear-gradient(
        135deg,
        #5276e7,
        #a06aea
    );
    border-radius: 15px;
    color: white;
    font-size: 25px;
    box-shadow: 0 8px 20px #8964e83b;
}

.brand-name {
    font-size: 24px;
    font-weight: 850;
    color: #252749;
    letter-spacing: -1.3px;
}

.brand-subtitle {
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 1.5px;
    color: #8585a7;
}

.sidebar-note {
    background: #ffffff;
    border: 1px solid #e6e2f4;
    border-radius: 16px;
    padding: 17px;
    font-size: 12px;
    color: #777d99;
    line-height: 1.8;
}

.hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    padding: 38px 40px;
    border-radius: 26px;
    min-height: 230px;
    background: linear-gradient(
        110deg,
        #3467d8 0%,
        #6263dd 50%,
        #a06bea 100%
    );
    box-shadow: 0 18px 45px #6759cf30;
    color: white;
    margin-bottom: 10px;
}

.hero::before {
    content: "";
    position: absolute;
    width: 320px;
    height: 320px;
    border: 1px solid #ffffff36;
    border-radius: 50%;
    right: -40px;
    top: -100px;
    box-shadow:
        0 0 0 35px #ffffff0c,
        0 0 0 70px #ffffff09,
        0 0 0 105px #ffffff06;
    z-index: -1;
}

.hero-label {
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 2.5px;
    color: #e2e6ff;
    margin-bottom: 16px;
}

.hero-title {
    font-size: clamp(29px, 3.8vw, 52px);
    line-height: 1.15;
    font-weight: 850;
    letter-spacing: -2px;
    color: #ffffff;
    margin-bottom: 12px;
}

.hero-description {
    font-size: 14px;
    color: #f0edff;
    line-height: 1.8;
    max-width: 570px;
}

.hero-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 22px;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    padding: 8px 14px;
    background: #ffffff20;
    border: 1px solid #ffffff35;
    border-radius: 99px;
    font-size: 11px;
    color: white;
}

.status-bar {
    background: #ffffff;
    border: 1px solid #e8e5f5;
    border-radius: 15px;
    padding: 14px 18px;
    display: flex;
    gap: 12px 22px;
    align-items: center;
    flex-wrap: wrap;
    font-size: 12px;
    color: #676d89;
    box-shadow: 0 5px 16px #6559a708;
}

.status-pill {
    padding: 7px 12px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 750;
}

.section-label {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.8px;
    color: #7865d7;
    margin-bottom: 6px;
}

.section-title {
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -0.8px;
    color: #252749;
    margin-bottom: 5px;
}

.section-description {
    color: #777d99;
    font-size: 12px;
    line-height: 1.6;
    margin-bottom: 15px;
}

.kpi {
    position: relative;
    overflow: hidden;
    background: #ffffff;
    border: 1px solid #e7e4f5;
    border-radius: 20px;
    padding: 20px;
    min-height: 153px;
    box-shadow: 0 7px 24px #6759a810;
    transition: transform 0.25s, box-shadow 0.25s;
}

.kpi:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 28px #6759a824;
}

.kpi::before {
    content: "";
    position: absolute;
    inset: 0 0 auto;
    height: 4px;
    background: var(--accent);
}

.kpi-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
}

.kpi-label {
    font-size: 11px;
    font-weight: 750;
    color: #7a809c;
    letter-spacing: 0.7px;
}

.kpi-icon {
    width: 38px;
    height: 38px;
    display: grid;
    place-items: center;
    border-radius: 12px;
    font-size: 20px;
    background: var(--soft);
    color: var(--accent);
}

.kpi-number {
    font-size: clamp(28px, 3vw, 39px);
    font-weight: 850;
    letter-spacing: -1.8px;
    color: #252749;
    margin-top: 9px;
}

.kpi-description {
    font-size: 11px;
    color: #8589a2;
    margin-top: 5px;
    line-height: 1.5;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.96);
    border: 1px solid #e7e4f5 !important;
    border-radius: 22px !important;
    box-shadow: 0 7px 24px #6759a80b;
}

[data-testid="stTabs"] [role="tab"] {
    font-weight: 700;
    padding-left: 12px;
    padding-right: 12px;
}

[data-testid="stTabs"] [aria-selected="true"] {
    color: #7458d5;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        110deg,
        #5276e7,
        #9365e9
    );
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    padding: 9px 18px;
    box-shadow: 0 5px 14px #7458d52b;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    color: white;
    filter: brightness(1.07);
}

.footer {
    text-align: center;
    padding: 23px;
    color: #9295ae;
    font-size: 11px;
    line-height: 1.8;
}

@media (max-width: 700px) {

    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 25px;
        min-height: auto;
    }

    .hero-title {
        letter-spacing: -1px;
    }

    .kpi {
        min-height: 130px;
    }
}

</style>
""")


# ==========================================================
# 03. HELPER FUNCTIONS
# ==========================================================

def escape(value):
    return html.escape(str(value))


def format_time(timestamp):

    if timestamp is None:
        return "Belum tersedia"

    try:

        return datetime.fromtimestamp(
            float(timestamp),
            WIB
        ).strftime("%d %b %Y, %H:%M:%S WIB")

    except (TypeError, ValueError, OSError, OverflowError):

        return "Belum tersedia"


def read_json(path):

    try:

        return json.loads(
            path.read_text(encoding="utf-8")
        )

    except (OSError, ValueError):

        return {}


def get_status(mode):

    current = read_json(LOG / "status.json")

    if (
        current.get("mode") == mode
        and not current.get("probe")
    ):
        return current, True

    if mode == "LIVE":

        files = sorted(
            LOG.glob("summary_*.json"),
            reverse=True
        )

        for path in files:

            obj = read_json(path)

            if (
                obj.get("mode") == "LIVE"
                and not obj.get("probe")
            ):
                return obj, False

    if mode == "REPLAY":

        try:

            lines = (
                LOG / "replay.jsonl"
            ).read_text(
                encoding="utf-8"
            ).splitlines()

            if lines:
                return json.loads(lines[-1]), False

        except (OSError, ValueError):

            pass

    return {}, False


@st.cache_resource
def database_connection():

    return driver()


def section(label, title, description=""):

    st.html(f"""
        <div class="section-label">
            {escape(label)}
        </div>

        <div class="section-title">
            {escape(title)}
        </div>

        <div class="section-description">
            {escape(description)}
        </div>
    """)


def metric_card(column, label, value, desc, icon, color, soft):

    column.html(f"""
        <div class="kpi"
             style="--accent:{color};--soft:{soft}">

            <div class="kpi-header">

                <span class="kpi-label">
                    {escape(label)}
                </span>

                <div class="kpi-icon">
                    {icon}
                </div>

            </div>

            <div class="kpi-number">
                {escape(value)}
            </div>

            <div class="kpi-description">
                {escape(desc)}
            </div>

        </div>
    """)


def chart_style(chart):

    return (
        chart
        .configure_view(
            strokeWidth=0
        )
        .configure_axis(
            domain=False,
            ticks=False,
            gridColor="#eeedf6",
            labelColor=MUTED,
            titleColor=MUTED,
            labelFontSize=11,
            titleFontSize=11
        )
        .configure_legend(
            labelColor=INK,
            titleColor=MUTED,
            labelFontSize=12
        )
    )


def export_csv(df, filename):

    st.download_button(
        label="↓ Unduh CSV",
        data=df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=f"{filename}.csv",
        mime="text/csv",
        key=f"download_{filename}"
    )


# ==========================================================
# 04. SIDEBAR
# ==========================================================

st.sidebar.html("""
    <div class="brand">

        <div class="brand-icon">◈</div>

        <div>
            <div class="brand-name">
                WikiPulse.
            </div>

            <div class="brand-subtitle">
                GRAPH ANALYTICS
            </div>
        </div>

    </div>
""")

st.sidebar.caption("WORKSPACE / MONITORING")

mode = st.sidebar.radio(
    "Dataset",
    ["LIVE", "REPLAY"],
    help="Pilih data langsung atau rekaman aktual."
)

if mode == "LIVE":

    reference = st.sidebar.radio(
        "Acuan waktu",
        [
            "Otomatis",
            "Waktu sekarang",
            "Akhir sesi"
        ],
        help=(
            "Akhir sesi digunakan untuk melihat "
            "hasil akuisisi yang sudah selesai."
        )
    )

else:

    reference = "Akhir sesi"


auto_refresh = st.sidebar.toggle(
    "Pembaruan otomatis",
    value=True
)

refresh_interval = st.sidebar.select_slider(
    "Interval pembaruan",
    options=[5, 10, 15, 30],
    value=5,
    format_func=lambda x: f"{x} detik",
    disabled=not auto_refresh
)

if st.sidebar.button(
    "↻ Perbarui dashboard",
    use_container_width=True
):

    st.rerun()

st.sidebar.divider()

st.sidebar.caption("SYSTEM INFORMATION")

st.sidebar.html("""
    <div class="sidebar-note">
        <b>Sumber data</b><br>
        Wikimedia Recent Changes<br><br>

        <b>Database</b><br>
        Neo4j Graph Database<br><br>

        <b>Data acquisition</b><br>
        Server-Sent Events (SSE)<br><br>

        <b>Timezone</b><br>
        WIB (UTC+7)<br><br>

        <b>Privacy</b><br>
        Identitas kontributor disamarkan.
    </div>
""")


# ==========================================================
# 05. MAIN DASHBOARD
# ==========================================================

@st.fragment(
    run_every=refresh_interval if auto_refresh else None
)
def dashboard():

    status, is_current = get_status(mode)

    state = status.get("status", "UNKNOWN")

    if (
        is_current
        and state in [
            "CONNECTED",
            "CONNECTING",
            "RECONNECTING",
            "REPLAYING"
        ]
        and time.time() - status.get("updated_ts", 0) > 60
    ):

        state = "STALE"

    status_names = {

        "CONNECTED": "Stream terhubung",

        "CONNECTING": "Menghubungkan",

        "RECONNECTING": "Menghubungkan ulang",

        "STOPPED": (
            "Sesi selesai"
            if status.get("completed")
            else "Kolektor berhenti"
        ),

        "REPLAYING": "Replay berjalan",

        "REPLAY_STOPPED": "Replay selesai",

        "STALE": "Status kedaluwarsa",

        "UNKNOWN": "Belum ada status"

    }

    status_text = status_names.get(state, state)

    if not is_current and status:

        status_text = "Riwayat: " + status_text

    if is_current and state in [
        "CONNECTED",
        "REPLAYING"
    ]:

        status_color = "#16816d"
        status_bg = "#def7ee"

    elif state in [
        "STALE",
        "RECONNECTING",
        "CONNECTING"
    ]:

        status_color = "#98641e"
        status_bg = "#fff0d7"

    else:

        status_color = "#6b56b5"
        status_bg = "#efe9ff"


    # ======================================================
    # HERO SECTION
    # ======================================================

    st.html("""
        <div class="hero">

            <div class="hero-label">
                WIKIMEDIA / NEO4J / REAL TIME
            </div>

            <div class="hero-title">
                Knowledge in motion.
            </div>

            <div class="hero-description">
                Temukan aktivitas penyuntingan Wikipedia,
                jelajahi hubungan antarhalaman,
                dan pahami peran kontributor melalui
                visualisasi basis data graf.
            </div>

            <div class="hero-badges">

                <span class="hero-badge">
                    ◈ Graph Database
                </span>

                <span class="hero-badge">
                    ↗ Wikipedia Analytics
                </span>

                <span class="hero-badge">
                    ◎ Real-Time Monitoring
                </span>

            </div>

        </div>
    """)


    # ======================================================
    # STATUS BAR
    # ======================================================

    st.html(f"""
        <div class="status-bar">

            <span class="status-pill"
                  style="
                    color:{status_color};
                    background:{status_bg};
                  ">
                ● {escape(status_text)}
            </span>

            <span>
                <b>Dataset:</b> {escape(mode)}
            </span>

            <span>
                <b>Update kolektor:</b>
                {escape(format_time(status.get("updated_ts")))}
            </span>

        </div>
    """)

    if mode == "REPLAY":

        st.warning(
            "MODE REPLAY — Data berasal dari rekaman "
            "aktual, bukan stream yang sedang berlangsung."
        )


    # ======================================================
    # READ DATA FROM NEO4J
    # ======================================================

    try:

        with database_connection().session(
            database="neo4j"
        ) as session:

            overview = session.run("""

                MATCH (e:Edit)

                WHERE
                    ($mode = 'LIVE'
                        AND e.seen_live = true)
                    OR
                    ($mode = 'REPLAY'
                        AND e.seen_replay = true)

                RETURN

                    count(e) AS total_edit,

                    count(
                        DISTINCT e.page_key
                    ) AS total_pages,

                    count(
                        DISTINCT e.anon_id
                    ) AS total_contributors,

                    sum(
                        CASE
                            WHEN e.bot = true
                            THEN 1
                            ELSE 0
                        END
                    ) AS bot_edits,

                    max(e.event_ts) AS last_event,

                    max(e.received_ts) AS last_received

            """, mode=mode).single()


            # Acuan waktu query 15 menit

            use_current_time = (

                mode == "LIVE"

                and (

                    reference == "Waktu sekarang"

                    or (

                        reference == "Otomatis"

                        and is_current

                        and state in [
                            "CONNECTED",
                            "CONNECTING",
                            "RECONNECTING"
                        ]

                    )

                )

            )

            if use_current_time:

                as_of = int(time.time())

                window_text = (
                    "15 menit terakhir dari waktu sekarang"
                )

            else:

                end_session = (

                    status.get("ended_ts")

                    if mode == "LIVE"
                    and state == "STOPPED"

                    else None

                )

                as_of = int(

                    end_session

                    or overview["last_event"]

                    or time.time()

                )

                window_text = (
                    "15 menit terakhir dari akhir sesi "
                    "atau event terakhir"
                )


            # Query wajib 1

            active = read_query(
                session,
                "01_active_pages.cypher",
                mode=mode,
                as_of=as_of
            )


            # Query wajib 2

            pairs = read_query(
                session,
                "02_shared_contributors.cypher",
                mode=mode
            )


            # Query wajib 3

            bots = read_query(
                session,
                "03_bot_proportion.cypher",
                mode=mode
            )


            # Event terbaru

            recent = read_query(
                session,
                "04_recent_events.cypher",
                mode=mode
            )

    except Exception as error:

        st.error(
            "Dashboard tidak dapat membaca Neo4j. "
            "Pastikan Docker berjalan dan .env benar."
        )

        st.caption(
            f"Jenis kesalahan: {type(error).__name__}"
        )

        return


    # ======================================================
    # DATA PREPARATION
    # ======================================================

    total = int(
        overview["total_edit"] or 0
    )

    total_pages = int(
        overview["total_pages"] or 0
    )

    contributors = int(
        overview["total_contributors"] or 0
    )

    total_bot = int(
        overview["bot_edits"] or 0
    )

    total_non_bot = total - total_bot

    bot_percentage = (

        total_bot / total * 100

        if total else 0

    )

    active_df = pd.DataFrame(
        active,
        columns=[
            "wiki",
            "halaman",
            "jumlah_edit"
        ]
    )

    pairs_df = pd.DataFrame(
        pairs,
        columns=[
            "wiki_1",
            "halaman_1",
            "wiki_2",
            "halaman_2",
            "kontributor_bersama"
        ]
    )

    bots_df = pd.DataFrame(
        bots,
        columns=[
            "wiki",
            "total_edit",
            "edit_bot",
            "persen_bot"
        ]
    )

    recent_df = pd.DataFrame(
        recent,
        columns=[
            "id_event",
            "wiki",
            "halaman",
            "kontributor_samaran",
            "bot",
            "waktu_event_utc",
            "diterima_utc"
        ]
    )

    st.caption(

        "Pembaruan dashboard: "

        + format_time(time.time())

        + "  |  Event diterima terakhir: "

        + format_time(
            overview["last_received"]
        )

    )


    # ======================================================
    # 06. OVERVIEW / KPI
    # ======================================================

    section(
        "01 / OVERVIEW",
        "Activity overview",
        "Ringkasan seluruh event pada dataset terpilih."
    )

    col1, col2, col3, col4 = st.columns(4)

    metric_card(
        col1,
        "TOTAL EDIT",
        f"{total:,}",
        "Event unik dalam database",
        "↗",
        BLUE,
        "#eaf0ff"
    )

    metric_card(
        col2,
        "HALAMAN UNIK",
        f"{total_pages:,}",
        "Halaman yang pernah disunting",
        "▤",
        "#6479dc",
        "#eceeff"
    )

    metric_card(
        col3,
        "KONTRIBUTOR",
        f"{contributors:,}",
        "Identitas samaran unik",
        "◎",
        PURPLE,
        "#f0e9ff"
    )

    # Perbaiki ikon kartu kontributor
    # dengan pemanggilan yang sesuai parameter.


    metric_card(
        col4,
        "PROPORSI BOT",
        f"{bot_percentage:.2f}%" if total else "—",
        f"{total_bot} edit bot",
        "◇",
        "#8253d4",
        "#f1e7ff"
    )

    st.html(
        "<div style='height:15px'></div>"
    )


    # ======================================================
    # 07. VISUAL ANALYTICS
    # ======================================================

    section(
        "02 / VISUAL ANALYTICS",
        "Activity intelligence",
        "Analisis aktivitas halaman dan komposisi penyuntingan."
    )

    chart_left, chart_right = st.columns(
        [1.65, 1]
    )


    # ------------------------------------------------------
    # CHART 1 - TRENDING PAGES
    # ------------------------------------------------------

    with chart_left:

        with st.container(border=True):

            section(
                "PAGE ACTIVITY",
                "Trending pages",
                window_text
            )

            st.caption(

                format_time(as_of - 900)

                + " — "

                + format_time(as_of)

            )

            if not active_df.empty:

                chart_df = active_df.copy()

                chart_df["label"] = (

                    chart_df["wiki"]

                    + " / "

                    + chart_df["halaman"]

                )

                chart_df["rank"] = range(
                    1,
                    len(chart_df) + 1
                )

                hover = alt.selection_point(
                    fields=["label"],
                    on="pointerover",
                    empty=True
                )

                bars = (

                    alt.Chart(chart_df)

                    .mark_bar(
                        cornerRadiusEnd=8,
                        size=21
                    )

                    .encode(

                        x=alt.X(
                            "jumlah_edit:Q",
                            title="Jumlah penyuntingan",
                            axis=alt.Axis(
                                tickMinStep=1
                            )
                        ),

                        y=alt.Y(
                            "label:N",
                            title=None,
                            sort=alt.SortField(
                                field="rank",
                                order="ascending"
                            ),
                            axis=alt.Axis(
                                labelLimit=190
                            )
                        ),

                        color=alt.Color(
                            "rank:Q",
                            scale=alt.Scale(
                                range=[
                                    "#5276e7",
                                    "#9365e9",
                                    "#c5b4f6"
                                ]
                            ),
                            legend=None
                        ),

                        opacity=alt.condition(
                            hover,
                            alt.value(1),
                            alt.value(0.45)
                        ),

                        tooltip=[

                            alt.Tooltip(
                                "wiki:N",
                                title="Wiki"
                            ),

                            alt.Tooltip(
                                "halaman:N",
                                title="Halaman"
                            ),

                            alt.Tooltip(
                                "jumlah_edit:Q",
                                title="Jumlah edit"
                            )

                        ]

                    )

                    .add_params(hover)

                )

                numbers = (

                    alt.Chart(chart_df)

                    .mark_text(
                        align="left",
                        dx=7,
                        color=INK,
                        fontSize=11,
                        fontWeight="bold"
                    )

                    .encode(

                        x="jumlah_edit:Q",

                        y=alt.Y(
                            "label:N",
                            sort=alt.SortField(
                                field="rank",
                                order="ascending"
                            )
                        ),

                        text="jumlah_edit:Q"

                    )

                )

                chart = (
                    bars + numbers
                ).properties(
                    height=320
                )

                st.altair_chart(
                    chart_style(chart),
                    use_container_width=True,
                    theme=None
                )

                top = active_df.iloc[0]

                st.caption(

                    f"Halaman teraktif: {top['halaman']} "

                    f"({top['jumlah_edit']} edit)."

                )

            else:

                st.info(
                    "Tidak ada event pada jendela waktu ini. "
                    "Pilih Akhir sesi untuk melihat "
                    "hasil pengamatan sebelumnya."
                )


    # ------------------------------------------------------
    # CHART 2 - DONUT CHART
    # ------------------------------------------------------

    with chart_right:

        with st.container(border=True):

            section(
                "EDIT DISTRIBUTION",
                "Bot vs non-bot",
                "Komposisi seluruh event dalam dataset."
            )

            if total > 0:

                distribution = pd.DataFrame({

                    "jenis": [
                        "Bot",
                        "Non-bot"
                    ],

                    "jumlah": [
                        total_bot,
                        total_non_bot
                    ]

                })

                distribution["persen"] = (

                    distribution["jumlah"]

                    / total

                )

                arc = (

                    alt.Chart(distribution)

                    .mark_arc(
                        innerRadius=76,
                        outerRadius=112,
                        cornerRadius=6,
                        padAngle=0.035
                    )

                    .encode(

                        theta=alt.Theta(
                            "jumlah:Q"
                        ),

                        color=alt.Color(

                            "jenis:N",

                            scale=alt.Scale(

                                domain=[
                                    "Bot",
                                    "Non-bot"
                                ],

                                range=[
                                    PURPLE,
                                    BLUE
                                ]

                            ),

                            legend=alt.Legend(
                                orient="bottom",
                                title=None
                            )

                        ),

                        tooltip=[

                            alt.Tooltip(
                                "jenis:N",
                                title="Tipe"
                            ),

                            alt.Tooltip(
                                "jumlah:Q",
                                title="Jumlah edit"
                            ),

                            alt.Tooltip(
                                "persen:Q",
                                title="Persentase",
                                format=".2%"
                            )

                        ]

                    )

                )

                center_text = (

                    alt.Chart(

                        pd.DataFrame({

                            "text": [
                                f"{bot_percentage:.1f}%"
                            ]

                        })

                    )

                    .mark_text(
                        fontSize=32,
                        fontWeight="bold",
                        color=INK
                    )

                    .encode(
                        text="text:N"
                    )

                )

                subtitle = (

                    alt.Chart(

                        pd.DataFrame({

                            "text": [
                                "BOT ACTIVITY"
                            ]

                        })

                    )

                    .mark_text(
                        fontSize=10,
                        dy=27,
                        fontWeight="bold",
                        color=MUTED
                    )

                    .encode(
                        text="text:N"
                    )

                )

                donut = (

                    arc

                    + center_text

                    + subtitle

                ).properties(
                    height=285
                )

                st.altair_chart(
                    chart_style(donut),
                    use_container_width=True,
                    theme=None
                )

                x, y = st.columns(2)

                x.metric(
                    "Bot",
                    total_bot
                )

                y.metric(
                    "Non-bot",
                    total_non_bot
                )

            else:

                st.info(
                    "Belum ada data penyuntingan."
                )


    # ======================================================
    # 08. DATA EXPLORER
    # ======================================================

    section(
        "03 / DATA EXPLORER",
        "Explore the network",
        "Eksplorasi hasil query dan event Wikipedia."
    )

    with st.container(border=True):

        tab1, tab2, tab3, tab4 = st.tabs([

            "◈ Kolaborasi",

            "↗ Halaman aktif",

            "◎ Bot per wiki",

            "◷ Event terbaru"

        ])


        # --------------------------------------------------
        # TAB 1 - SHARED CONTRIBUTORS
        # --------------------------------------------------

        with tab1:

            st.subheader(
                "Hubungan antarhalaman"
            )

            st.caption(
                "Pasangan halaman berbeda yang disunting "
                "oleh kontributor yang sama."
            )

            search = st.text_input(
                "Cari pasangan halaman",
                placeholder="Masukkan judul halaman...",
                key="search_pairs"
            )

            minimum = st.selectbox(
                "Minimal kontributor bersama",
                options=[1, 2, 3, 4, 5],
                index=0
            )

            filtered = pairs_df.copy()

            if not filtered.empty:

                filtered = filtered[

                    filtered[
                        "kontributor_bersama"
                    ] >= minimum

                ]

                if search:

                    filtered = filtered[

                        filtered[
                            "halaman_1"
                        ].str.contains(
                            search,
                            case=False,
                            regex=False,
                            na=False
                        )

                        |

                        filtered[
                            "halaman_2"
                        ].str.contains(
                            search,
                            case=False,
                            regex=False,
                            na=False
                        )

                    ]

            st.caption(

                f"Menampilkan {len(filtered)} "

                f"dari {len(pairs_df)} pasangan halaman."

            )

            if not filtered.empty:

                st.dataframe(

                    filtered,

                    hide_index=True,

                    use_container_width=True,

                    column_config={

                        "wiki_1": "Wiki 1",

                        "halaman_1": "Halaman pertama",

                        "wiki_2": "Wiki 2",

                        "halaman_2": "Halaman kedua",

                        "kontributor_bersama":
                            st.column_config.NumberColumn(
                                "Kontributor bersama",
                                format="%d"
                            )

                    }

                )

                export_csv(
                    filtered,
                    "kontributor_bersama"
                )

            else:

                st.info(
                    "Tidak ada pasangan halaman "
                    "yang sesuai dengan filter."
                )


        # --------------------------------------------------
        # TAB 2 - ACTIVE PAGES
        # --------------------------------------------------

        with tab2:

            st.subheader(
                "Peringkat halaman aktif"
            )

            st.caption(window_text)

            if not active_df.empty:

                st.dataframe(

                    active_df,

                    hide_index=True,

                    use_container_width=True,

                    column_config={

                        "wiki": "Wikipedia",

                        "halaman": "Judul halaman",

                        "jumlah_edit":
                            st.column_config.NumberColumn(
                                "Jumlah edit",
                                format="%d"
                            )

                    }

                )

                export_csv(
                    active_df,
                    "halaman_aktif"
                )

            else:

                st.info(
                    "Belum ada halaman aktif "
                    "dalam periode tersebut."
                )


        # --------------------------------------------------
        # TAB 3 - BOT PROPORTION
        # --------------------------------------------------

        with tab3:

            st.subheader(
                "Proporsi bot setiap Wikipedia"
            )

            if not bots_df.empty:

                st.dataframe(

                    bots_df,

                    hide_index=True,

                    use_container_width=True,

                    column_config={

                        "wiki": "Wikipedia",

                        "total_edit": "Total edit",

                        "edit_bot": "Edit bot",

                        "persen_bot":
                            st.column_config.ProgressColumn(

                                "Persentase bot",

                                min_value=0,

                                max_value=100,

                                format="%.2f%%"

                            )

                    }

                )

                export_csv(
                    bots_df,
                    "proporsi_bot"
                )

            else:

                st.info(
                    "Belum ada data bot."
                )


        # --------------------------------------------------
        # TAB 4 - RECENT EVENTS
        # --------------------------------------------------

        with tab4:

            st.subheader(
                "Aktivitas penyuntingan terbaru"
            )

            event_filter = st.selectbox(

                "Tipe penyuntingan",

                [
                    "Semua event",
                    "Bot",
                    "Non-bot"
                ],

                key="event_type"

            )

            events = recent_df.copy()

            if not events.empty:

                if event_filter == "Bot":

                    events = events[
                        events["bot"] == True
                    ]

                elif event_filter == "Non-bot":

                    events = events[
                        events["bot"] == False
                    ]

                for source, target in [

                    (
                        "waktu_event_utc",
                        "waktu_event_wib"
                    ),

                    (
                        "diterima_utc",
                        "diterima_wib"
                    )

                ]:

                    events[target] = (

                        pd.to_datetime(

                            events[source],

                            utc=True,

                            errors="coerce",

                            format="mixed"

                        )

                        .dt.tz_convert(WIB)

                        .dt.strftime(
                            "%d/%m/%Y %H:%M:%S"
                        )

                    )

                events["jenis"] = events["bot"].map({

                    True: "Bot",

                    False: "Non-bot"

                })

                events["kontributor_samaran"] = (

                    events[
                        "kontributor_samaran"
                    ].str.slice(0, 12)

                    + "…"

                )

                events = events[[

                    "id_event",

                    "wiki",

                    "halaman",

                    "kontributor_samaran",

                    "jenis",

                    "waktu_event_wib",

                    "diterima_wib"

                ]]

            st.caption(
                "Filter diterapkan pada 20 event terbaru."
            )

            if not events.empty:

                st.dataframe(

                    events,

                    hide_index=True,

                    use_container_width=True

                )

                export_csv(
                    events,
                    "event_terbaru"
                )

            else:

                st.info(
                    "Tidak ada event yang sesuai."
                )


    # ======================================================
    # 09. FOOTER
    # ======================================================

    st.html("""
        <div class="footer">

            <b>WikiPulse — Graph Analytics Platform</b>

            <br>

            Wikimedia Recent Changes
            · Python SSE
            · Neo4j
            · Streamlit

            <br>

            Tugas Besar Pemrosesan Data Real Time

        </div>
    """)


# ==========================================================
# 10. RUN APPLICATION
# ==========================================================

dashboard()

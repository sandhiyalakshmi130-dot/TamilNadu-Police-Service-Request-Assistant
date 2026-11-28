import html
import streamlit as st
from api_client import (
    login,
    get_staff_profile,
    get_dashboard,
    create_request,
    get_requests,
    get_request,
    add_request_note,
    get_request_notes,
    submit_decision,
    execute_request,
    generate_ai_draft,
    get_request_drafts,
    submit_draft_approval,
    get_request_audit_logs,
    get_knowledge_documents,
    search_knowledge,
)

st.set_page_config(
    page_title="TN Police Service & Knowledge Assistant",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Global Background & Typography */
        .stApp {
            background-color: #f4f7fb;
        }
        .block-container {
            padding-top: 1.4rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1420px;
        }

        /* Official TN Police Command Banner */
        .tnp-banner {
            background: linear-gradient(135deg, #0b1f3a 0%, #163a6b 60%, #1e4985 100%);
            border-bottom: 4px solid #d4af37;
            border-radius: 12px;
            padding: 20px 26px;
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 8px 20px rgba(11, 31, 58, 0.16);
            margin-bottom: 20px;
        }
        .tnp-banner-left {
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .tnp-crest {
            width: 54px;
            height: 54px;
            border-radius: 12px;
            background: rgba(212, 175, 55, 0.18);
            border: 2px solid #d4af37;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
        }
        .tnp-title {
            font-size: 21px;
            font-weight: 800;
            letter-spacing: 0.4px;
            margin: 0;
            color: #ffffff;
        }
        .tnp-subtitle {
            font-size: 13px;
            color: #cbd5e1;
            margin-top: 3px;
        }
        .tnp-badges {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            justify-content: flex-end;
        }
        .tnp-badge-gold {
            background: rgba(212, 175, 55, 0.22);
            border: 1px solid #d4af37;
            color: #fef08a;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 700;
        }
        .tnp-badge-live {
            background: rgba(16, 185, 129, 0.2);
            border: 1px solid #34d399;
            color: #a7f3d0;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 700;
        }

        /* Executive KPI Cards */
        .kpi-card {
            background: #ffffff;
            border-radius: 10px;
            padding: 16px 18px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            margin-bottom: 14px;
        }
        .kpi-label {
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            color: #64748b;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 28px;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.1;
        }
        .kpi-sub {
            font-size: 12px;
            color: #475569;
            margin-top: 6px;
        }

        /* Section Cards */
        .section-card {
            background: #ffffff;
            border-radius: 10px;
            padding: 18px 20px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            margin-bottom: 16px;
        }
        .section-header {
            font-size: 16px;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 10px;
            border-bottom: 2px solid #f1f5f9;
            padding-bottom: 8px;
        }

        /* LangGraph Pipeline Visualizer */
        .lg-pipeline {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            background: #0f172a;
            padding: 14px 18px;
            border-radius: 10px;
            border: 1px solid #1e293b;
            margin: 12px 0 18px 0;
            overflow-x: auto;
        }
        .lg-step {
            flex: 1;
            min-width: 125px;
            padding: 9px 10px;
            border-radius: 8px;
            text-align: center;
            font-size: 12px;
            font-weight: 700;
        }
        .lg-step-done {
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid #10b981;
            color: #6ee7b7;
        }
        .lg-step-paused {
            background: rgba(245, 158, 11, 0.22);
            border: 2px solid #f59e0b;
            color: #fde68a;
        }
        .lg-step-pending {
            background: rgba(148, 163, 184, 0.12);
            border: 1px dashed #475569;
            color: #94a3b8;
        }
        .lg-step-rejected {
            background: rgba(239, 68, 68, 0.22);
            border: 1px solid #ef4444;
            color: #fca5a5;
        }
        .lg-arrow {
            color: #64748b;
            font-weight: 800;
            font-size: 15px;
        }

        /* Styled Data Tables */
        .tnp-table-wrap {
            overflow-x: auto;
            max-height: 410px;
            overflow-y: auto;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            background: #ffffff;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            margin-bottom: 14px;
        }
        .tnp-table {
            width: 100%;
            border-collapse: collapse;
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        }
        .tnp-table th {
            position: sticky;
            top: 0;
            background: #0f2547;
            color: #ffffff;
            text-align: left;
            padding: 10px 12px;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-bottom: 2px solid #d4af37;
            z-index: 1;
        }
        .tnp-table td {
            padding: 9px 12px;
            border-bottom: 1px solid #e2e8f0;
            font-size: 13px;
            color: #1e293b;
            vertical-align: middle;
        }
        .tnp-table tr:nth-child(even) {
            background-color: #f8fafc;
        }
        .tnp-table tr:hover {
            background-color: #eff6ff;
        }

        /* Status & Category Pills */
        .pill {
            display: inline-block;
            padding: 3px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.3px;
            white-space: nowrap;
        }
        .pill-submitted { background: #e0e7ff; color: #3730a3; border: 1px solid #a5b4fc; }
        .pill-under_review { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
        .pill-needs_information { background: #ffedd5; color: #9a3412; border: 1px solid #fdba74; }
        .pill-approved { background: #d1fae5; color: #065f46; border: 1px solid #6ee7b7; }
        .pill-completed { background: #ccfbf1; color: #115e59; border: 1px solid #5eead4; }
        .pill-rejected { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
        .pill-ta { background: #fae8ff; color: #86198f; border: 1px solid #e879f9; }
        .pill-en { background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }
        .pill-ref {
            font-family: monospace;
            background: #f1f5f9;
            color: #0f172a;
            padding: 2px 7px;
            border-radius: 5px;
            border: 1px solid #cbd5e1;
            font-weight: 700;
            font-size: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str | int, subtitle: str, accent_color: str = "#1d4ed8") -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 5px solid {accent_color};">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(str(value))}</div>
            <div class="kpi-sub">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _format_cell_html(col_name: str, val: object) -> str:
    if val is None:
        return "<span style='color:#94a3b8;font-style:italic;'>—</span>"
    raw = str(val)
    col_lower = col_name.lower()

    if col_lower == "status":
        slug = raw.lower().strip()
        label = slug.replace("_", " ").upper()
        return f"<span class='pill pill-{html.escape(slug)}'>{html.escape(label)}</span>"

    if col_lower == "language":
        slug = raw.lower().strip()
        if slug == "ta":
            return "<span class='pill pill-ta'>🇮🇳 தமிழ் (TA)</span>"
        return "<span class='pill pill-en'>🇬🇧 EN</span>"

    if col_lower == "service_type":
        mapping = {
            "document_request": "📄 Document Request",
            "permission_request": "📢 Permission Request",
            "general_enquiry": "ℹ️ General Enquiry",
        }
        return f"<span style='font-weight:600;color:#1e3a8a;'>{html.escape(mapping.get(raw, raw))}</span>"

    if col_lower in ("reference_number", "document_code"):
        return f"<span class='pill-ref'>{html.escape(raw)}</span>"

    if col_lower in ("created_at", "updated_at") and "T" in raw:
        short_ts = raw.split(".")[0].replace("T", " ")
        return f"<span style='color:#475569;font-size:12px;white-space:nowrap;'>{html.escape(short_ts)}</span>"

    if col_lower == "description" and len(raw) > 135:
        escaped_full = html.escape(raw)
        escaped_short = html.escape(raw[:132] + "...")
        return f"<span title='{escaped_full}'>{escaped_short}</span>"

    return html.escape(raw)


def render_table(rows: list[dict]) -> None:
    """
    Pure-Python styled HTML table renderer for Streamlit.
    Renders color-coded status pills, language badges, and clean timestamps without
    requiring pandas/numpy C-extensions.
    """
    if not rows:
        st.info("No records match the current view.")
        return

    headers = list(rows[0].keys())
    th_html = "".join(
        f"<th>{html.escape(str(h).replace('_', ' '))}</th>"
        for h in headers
    )
    body_rows = []
    for r in rows:
        tds = "".join(
            f"<td>{_format_cell_html(str(h), r.get(h))}</td>"
            for h in headers
        )
        body_rows.append(f"<tr>{tds}</tr>")

    table_html = (
        "<div class='tnp-table-wrap'>"
        "<table class='tnp-table'>"
        f"<thead><tr>{th_html}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table></div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)


def render_langgraph_pipeline(state: str, trace: list[dict]) -> None:
    """
    Renders a visual 6-node horizontal LangGraph execution tracker showing
    interruption at the human review checkpoint and resumption to END.
    """
    thread_id = "—"
    for step in trace:
        if step.get("thread_id"):
            thread_id = step["thread_id"]
            break

    is_paused = state == "REVIEW_REQUIRED"
    is_approved = state == "APPROVED"
    is_rejected = state == "REJECTED"

    cp_class = "lg-step-paused" if is_paused else "lg-step-done"
    cp_label = "4. Human Checkpoint<br><small>⏸️ INTERRUPTED</small>" if is_paused else "4. Human Checkpoint<br><small>✅ RESUMED</small>"

    ver_class = "lg-step-pending" if is_paused else "lg-step-done"
    ver_label = "5. Verify Version<br><small>⏳ Waiting</small>" if is_paused else "5. Verify Version<br><small>🔒 Lock Verified</small>"

    if is_paused:
        com_class = "lg-step-pending"
        com_label = "6. Commit + Audit<br><small>⏳ Pending</small>"
    elif is_approved:
        com_class = "lg-step-done"
        com_label = "6. Commit Approved<br><small>✅ Note + Audit</small>"
    elif is_rejected:
        com_class = "lg-step-rejected"
        com_label = "6. Commit Rejected<br><small>↩️ Under Review</small>"
    else:
        com_class = "lg-step-pending"
        com_label = "6. Commit + Audit"

    st.markdown(
        f"""
        <div style="font-size:12px;color:#475569;font-weight:700;margin-top:6px;">
            🔗 LangGraph Persistent Thread ID: <code>{html.escape(thread_id)}</code>
        </div>
        <div class="lg-pipeline">
            <div class="lg-step lg-step-done">1. Validate &amp; Redact<br><small>🔒 PII Masked</small></div>
            <div class="lg-arrow">➔</div>
            <div class="lg-step lg-step-done">2. Retrieve SOPs<br><small>📚 FTS Chunks</small></div>
            <div class="lg-arrow">➔</div>
            <div class="lg-step lg-step-done">3. Grounded Draft<br><small>🤖 Schema Check</small></div>
            <div class="lg-arrow">➔</div>
            <div class="lg-step {cp_class}">{cp_label}</div>
            <div class="lg-arrow">➔</div>
            <div class="lg-step {ver_class}">{ver_label}</div>
            <div class="lg-arrow">➔</div>
            <div class="lg-step {com_class}">{com_label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


inject_custom_css()

if "token" not in st.session_state:
    st.session_state.token = None

if "staff" not in st.session_state:
    st.session_state.staff = None

if "selected_request_id" not in st.session_state:
    st.session_state.selected_request_id = None

STATION_LABELS = {
    1: "CHN01 — Anna Nagar Police Station (Chennai)",
    2: "MDU02 — Tallakulam Police Station (Madurai)",
}

# =====================================================================
# HEADER BANNER
# =====================================================================
if st.session_state.staff:
    staff_info = st.session_state.staff
    st_label = STATION_LABELS.get(staff_info["station_id"], f"Station #{staff_info['station_id']}")
    role_badge = "⚖️ STATION COORDINATOR" if staff_info["role"] == "coordinator" else "👮 STATION STAFF"
    st.markdown(
        f"""
        <div class="tnp-banner">
            <div class="tnp-banner-left">
                <div class="tnp-crest">🛡️</div>
                <div>
                    <div class="tnp-title">TAMIL NADU POLICE DEPARTMENT • தமிழ்நாடு காவல்துறை</div>
                    <div class="tnp-subtitle">Station Service Request &amp; Grounded AI Knowledge Assistant (SQL + LLM + LangGraph)</div>
                </div>
            </div>
            <div class="tnp-badges">
                <span class="tnp-badge-gold">📍 {html.escape(st_label)}</span>
                <span class="tnp-badge-gold">{html.escape(role_badge)}</span>
                <span class="tnp-badge-live">🟢 LIVE SYNC • 3s</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class="tnp-banner">
            <div class="tnp-banner-left">
                <div class="tnp-crest">🛡️</div>
                <div>
                    <div class="tnp-title">TAMIL NADU POLICE DEPARTMENT • தமிழ்நாடு காவல்துறை</div>
                    <div class="tnp-subtitle">Internal Administrative Service Request &amp; Grounded SOP Knowledge Portal</div>
                </div>
            </div>
            <div class="tnp-badges">
                <span class="tnp-badge-gold">🔒 Role-Based Station Isolation</span>
                <span class="tnp-badge-live">⚡ LangGraph Human-in-the-Loop</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =====================================================================
# LOGIN PORTAL
# =====================================================================
if st.session_state.token is None:
    col_login, col_guide = st.columns([1.05, 1.35], gap="large")

    with col_login:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-header">🔐 Officer Authentication Portal</div>
                <p style="font-size:13px;color:#475569;margin-bottom:4px;">
                    Sign in with your station-scoped credentials. Every session is strictly bound to your assigned Police Station ID via JWT.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("login_form"):
            username = st.text_input("Officer Username", placeholder="Enter your assigned Officer ID")
            password = st.text_input("Password", type="password", placeholder="Enter station password")
            submitted = st.form_submit_button("🛡️ Sign In to Station Command Desk", use_container_width=True)

        if submitted:
            if not username or not password:
                st.error("Please enter both your username and password.")
            else:
                try:
                    result = login(username.strip(), password)
                    profile = get_staff_profile(result["access_token"])
                    st.session_state.token = result["access_token"]
                    st.session_state.staff = profile
                    st.rerun()
                except Exception as err:
                    st.error(
                        f"Authentication failed. Verify your credentials and ensure the FastAPI backend is running on port 8000. ({err})"
                    )

    with col_guide:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-header">🏛️ Station Administrative Services &amp; Security Architecture</div>
                <p style="font-size:13px;color:#475569;margin-bottom:10px;">
                    Authorized Tamil Nadu Police station personnel may sign in to process non-emergency citizen administrative requests under strict station-scoped access control.
                </p>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:8px;">
                    <div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #1d4ed8;padding:10px 12px;border-radius:8px;">
                        <div style="font-weight:700;font-size:13px;color:#0f172a;">📄 Document Requests</div>
                        <div style="font-size:12px;color:#475569;margin-top:3px;">Lost certificates, passports, RC/DL acknowledgements, tenant &amp; NOC verification.</div>
                    </div>
                    <div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #d97706;padding:10px 12px;border-radius:8px;">
                        <div style="font-weight:700;font-size:13px;color:#0f172a;">📢 Permission Requests</div>
                        <div style="font-size:12px;color:#475569;margin-top:3px;">Public events, pandals, box loudspeaker permits, processions &amp; film shoots.</div>
                    </div>
                    <div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #7c3aed;padding:10px 12px;border-radius:8px;">
                        <div style="font-weight:700;font-size:13px;color:#0f172a;">ℹ️ General Enquiries</div>
                        <div style="font-size:12px;color:#475569;margin-top:3px;">Helpdesk timings, territorial jurisdiction checks &amp; application status tracking.</div>
                    </div>
                    <div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #059669;padding:10px 12px;border-radius:8px;">
                        <div style="font-weight:700;font-size:13px;color:#0f172a;">⚖️ Coordinator Checkpoint</div>
                        <div style="font-size:12px;color:#475569;margin-top:3px;">Mandatory human-in-the-loop review with optimistic version locking &amp; audit trail.</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            render_kpi_card("PII Redaction Gate", "5 Identifiers", "Phone, Aadhaar, Email, Vehicle Reg & Name masked", "#059669")
        with c2:
            render_kpi_card("Grounded SOP Corpus", "13 SOP Docs", "English & Tamil chunks with fail-closed citations", "#1d4ed8")

# =====================================================================
# AUTHENTICATED COMMAND WORKSPACE
# =====================================================================
else:
    token = st.session_state.token
    staff = st.session_state.staff
    is_coordinator = staff["role"] == "coordinator"
    station_title = STATION_LABELS.get(staff["station_id"], f"Station #{staff['station_id']}")

    with st.sidebar:
        st.markdown(
            f"""
            <div style="background:#0f2547;color:#ffffff;padding:16px;border-radius:10px;border-left:4px solid #d4af37;margin-bottom:16px;">
                <div style="font-size:11px;color:#fef08a;font-weight:700;text-transform:uppercase;letter-spacing:0.6px;">
                    Active Officer Session
                </div>
                <div style="font-size:16px;font-weight:800;margin-top:4px;">{html.escape(staff['full_name'])}</div>
                <div style="font-size:12px;color:#cbd5e1;margin-top:4px;">User: <code>{html.escape(staff['username'])}</code></div>
                <div style="font-size:12px;color:#cbd5e1;">Role: <code>{html.escape(staff['role'].upper())}</code></div>
                <div style="font-size:12px;color:#cbd5e1;">Station ID: <code>#{staff['station_id']}</code></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        pages = ["📊 Live Station Dashboard", "🗂️ Request Queue & AI Assistant", "📚 Approved SOP Knowledge Base"]
        if not is_coordinator:
            pages.insert(1, "➕ New Service Request (Intake)")

        page = st.radio("Command Navigation", pages)

        st.divider()
        st.caption("🛡️ **Security Controls Active:**\n- Station Scope Filter (`station_id`)\n- Optimistic Locking (`version`)\n- PII Redaction Before LLM\n- LangGraph Persistent Checkpoint")

        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.token = None
            st.session_state.staff = None
            st.session_state.selected_request_id = None
            st.rerun()

    # -----------------------------------------------------------------
    # PAGE 1: LIVE STATION DASHBOARD
    # -----------------------------------------------------------------
    if page == "📊 Live Station Dashboard":
        @st.fragment(run_every=3)
        def dashboard_view():
            try:
                data = get_dashboard(token)
                status_map = {item["status"]: item["count"] for item in data["status_counts"]}

                submitted_count = status_map.get("submitted", 0)
                under_review_count = status_map.get("under_review", 0)
                needs_info_count = status_map.get("needs_information", 0)
                approved_count = status_map.get("approved", 0)
                completed_count = status_map.get("completed", 0)

                k1, k2, k3, k4 = st.columns(4)
                with k1:
                    render_kpi_card(
                        "Total Station Requests",
                        data["total_requests"],
                        f"Scoped strictly to {station_title.split('—')[0].strip()}",
                        "#1d4ed8",
                    )
                with k2:
                    render_kpi_card(
                        "Submitted (New Intake)",
                        submitted_count,
                        "Awaiting AI draft & initial review",
                        "#4f46e5",
                    )
                with k3:
                    render_kpi_card(
                        "Active Review & Approved",
                        under_review_count + needs_info_count + approved_count,
                        f"Under Review: {under_review_count} | Needs Info: {needs_info_count} | Approved: {approved_count}",
                        "#d97706",
                    )
                with k4:
                    render_kpi_card(
                        "Completed & Executed",
                        completed_count,
                        "Official ACK reference issued",
                        "#059669",
                    )

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("<div class='section-header'>📈 Breakdown by Workflow Status</div>", unsafe_allow_html=True)
                    render_table(data["status_counts"])

                with col_b:
                    st.markdown("<div class='section-header'>🗂️ Breakdown by Service Category</div>", unsafe_allow_html=True)
                    render_table(data["service_type_counts"])

                st.markdown("<div class='section-header'>🕒 Recent Station Service Requests (Live Feed)</div>", unsafe_allow_html=True)
                if data["recent_requests"]:
                    render_table(data["recent_requests"])
                else:
                    st.info("No service requests found for this station.")

                st.caption("🔄 Live fragment polling active: Dashboard refreshes automatically every 3 seconds without full-page reload.")

            except Exception as error:
                st.error(f"Unable to load dashboard: {error}")

        dashboard_view()

    # -----------------------------------------------------------------
    # PAGE 2: CREATE SERVICE REQUEST (BILINGUAL INTAKE)
    # -----------------------------------------------------------------
    elif page == "➕ New Service Request (Intake)":
        st.markdown(
            """
            <div class="section-card">
                <div class="section-header">➕ Register Citizen Administrative Service Request (English / தமிழ்)</div>
                <p style="font-size:13px;color:#475569;margin:0;">
                    Record non-emergency administrative requests (lost certificates/passports, tenant/employment verification, event/loudspeaker permits, or station enquiries).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("create_request_form"):
            col_left, col_right = st.columns(2)
            with col_left:
                applicant_name = st.text_input("Citizen / Applicant Full Name *", placeholder="e.g., Karthikeyan R")
                applicant_contact = st.text_input("Mobile Contact Number (10 digits)", placeholder="e.g., 9840123456")
            with col_right:
                service_type = st.selectbox(
                    "Administrative Service Category",
                    ["document_request", "permission_request", "general_enquiry"],
                    format_func=lambda v: {
                        "document_request": "📄 Document Request (Lost Document / Tenant / NOC / Copy)",
                        "permission_request": "📢 Permission Request (Event / Loudspeaker / Procession / Shoot)",
                        "general_enquiry": "ℹ️ General Administrative Enquiry (Status / Hours / Jurisdiction)",
                    }[v],
                )
                language = st.selectbox(
                    "Statement Language",
                    ["en", "ta"],
                    format_func=lambda v: "🇬🇧 English (en)" if v == "en" else "🇮🇳 தமிழ் / Tamil (ta)",
                )

            description = st.text_area(
                "Citizen Statement / Request Description (English or தமிழ்) *",
                height=130,
                placeholder="Enter date, locality within station limits, document/event reference details...",
            )

            submitted = st.form_submit_button("📥 Register Request in Station Queue", use_container_width=True)

        if submitted:
            if not applicant_name.strip() or not description.strip():
                st.error("Applicant name and request description are mandatory.")
            else:
                try:
                    result = create_request(
                        token,
                        {
                            "applicant_name": applicant_name.strip(),
                            "applicant_contact": applicant_contact.strip() or None,
                            "description": description.strip(),
                            "language": language,
                            "service_type": service_type,
                        },
                    )
                    st.session_state.selected_request_id = result["id"]
                    st.success(
                        f"✅ Service Request registered! Reference Number: **{result['reference_number']}** (ID #{result['id']})"
                    )
                    st.json(result)
                except Exception as error:
                    st.error(f"Unable to register request: {error}")

    # -----------------------------------------------------------------
    # PAGE 3: REQUEST MANAGEMENT & LANGGRAPH AI ASSISTANT
    # -----------------------------------------------------------------
    elif page == "🗂️ Request Queue & AI Assistant":
        try:
            requests_data = get_requests(token)

            if requests_data:
                st.markdown(
                    f"<div class='section-header'>🗂️ {html.escape(station_title)} — Active Queue ({len(requests_data)} Requests)</div>",
                    unsafe_allow_html=True,
                )

                # Interactive Filter Bar
                f1, f2, f3, f4 = st.columns([1.6, 1, 1, 1])
                with f1:
                    search_filter = st.text_input(
                        "🔍 Filter by Name, Reference, or Keyword",
                        placeholder="Type applicant name, SR number, passport, rally, தமிழ்...",
                    )
                with f2:
                    status_filter = st.selectbox(
                        "Filter Status",
                        ["ALL", "submitted", "under_review", "needs_information", "approved", "completed", "rejected"],
                    )
                with f3:
                    type_filter = st.selectbox(
                        "Filter Category",
                        ["ALL", "document_request", "permission_request", "general_enquiry"],
                    )
                with f4:
                    lang_filter = st.selectbox(
                        "Filter Language",
                        ["ALL", "en", "ta"],
                        format_func=lambda v: "All Languages" if v == "ALL" else ("🇬🇧 English (en)" if v == "en" else "🇮🇳 தமிழ் (ta)"),
                    )

                filtered_requests = requests_data
                if search_filter.strip():
                    q_low = search_filter.strip().lower()
                    filtered_requests = [
                        r for r in filtered_requests
                        if q_low in r["reference_number"].lower()
                        or q_low in r["applicant_name"].lower()
                        or q_low in r["description"].lower()
                        or str(r["id"]) == q_low
                    ]
                if status_filter != "ALL":
                    filtered_requests = [r for r in filtered_requests if r["status"] == status_filter]
                if type_filter != "ALL":
                    filtered_requests = [r for r in filtered_requests if r["service_type"] == type_filter]
                if lang_filter != "ALL":
                    filtered_requests = [r for r in filtered_requests if r.get("language", "en") == lang_filter]

                render_table(filtered_requests)

                active_list = filtered_requests if filtered_requests else requests_data
                request_ids = [item["id"] for item in active_list]

                if st.session_state.selected_request_id not in request_ids:
                    st.session_state.selected_request_id = request_ids[0]

                st.markdown("<div class='section-header'>🔎 Inspect Request &amp; Run Constrained LangGraph Assistant</div>", unsafe_allow_html=True)

                selected_id = st.selectbox(
                    "Select Request Record from Queue",
                    request_ids,
                    format_func=lambda value: next(
                        f"#{item['id']} | {item['reference_number']} | [{item.get('language', 'en').upper()}] "
                        f"{item['service_type']} | {item['applicant_name']} | Status: {item['status'].upper()} (v{item['version']})"
                        for item in active_list
                        if item["id"] == value
                    ),
                    key="selected_request_id",
                )

                if selected_id:
                    request_data = get_request(token, selected_id)

                    m1, m2, m3, m4 = st.columns(4)
                    with m1:
                        render_kpi_card("Reference Number", request_data["reference_number"], f"Applicant: {request_data['applicant_name']}", "#1d4ed8")
                    with m2:
                        render_kpi_card("Workflow Status", request_data["status"].upper(), f"Category: {request_data['service_type']}", "#d97706")
                    with m3:
                        lang_label = "🇮🇳 தமிழ் (TA)" if request_data.get("language") == "ta" else "🇬🇧 English (EN)"
                        render_kpi_card("Intake Language", lang_label, f"Contact: {request_data.get('applicant_contact') or 'Missing (None)'}", "#7c3aed")
                    with m4:
                        render_kpi_card("Optimistic Lock", f"v{request_data['version']}", "Prevents stale concurrent overwrites", "#059669")

                    with st.expander("📄 View Full Request Record JSON", expanded=False):
                        st.json(request_data)

                    # ==========================================================
                    # AI ASSISTANT & LANGGRAPH HUMAN-IN-THE-LOOP CHECKPOINT
                    # ==========================================================
                    st.markdown(
                        "<div class='section-header'>🤖 LangGraph Grounded Assistant &amp; Persistent Human-in-the-Loop Checkpoint</div>",
                        unsafe_allow_html=True,
                    )

                    col_btn, col_info = st.columns([1.15, 1.85])
                    with col_btn:
                        if st.button(
                            "✨ Run LangGraph Assistant (Redact PII ➔ Retrieve SOPs ➔ Draft)",
                            key=f"gen_draft_{selected_id}",
                            use_container_width=True,
                        ):
                            with st.spinner("Executing LangGraph StateGraph (validate -> retrieve -> draft -> interrupt at checkpoint)..."):
                                try:
                                    generate_ai_draft(token, selected_id)
                                    st.success("LangGraph thread paused at REVIEW_REQUIRED checkpoint awaiting Coordinator decision.")
                                    st.rerun()
                                except Exception as error:
                                    st.error(f"AI Assistant error: {error}")
                    with col_info:
                        st.caption(
                            "🔒 **Privacy & Safety Guarantees:** Phone, Aadhaar, Email, Vehicle Reg, and Applicant Name are masked before LLM context. "
                            "LangGraph interrupts execution at `checkpoint` (`interrupt_before=['verify_version']`) and never mutates the database until Coordinator approval."
                        )

                    drafts = get_request_drafts(token, selected_id)
                    if drafts:
                        latest_draft = drafts[0]

                        render_langgraph_pipeline(latest_draft["state"], latest_draft.get("tool_trace", []))

                        st.markdown(
                            f"**Agent Run:** `#{latest_draft['id']}` &nbsp;|&nbsp; "
                            f"**Checkpoint State:** `{latest_draft['state']}` &nbsp;|&nbsp; "
                            f"**Engine:** `{latest_draft['model_used']}` &nbsp;|&nbsp; "
                            f"**Latency:** `{latest_draft['latency_ms']} ms` &nbsp;|&nbsp; "
                            f"**Locked at Request Version:** `v{latest_draft['request_version_at_draft']}`"
                        )

                        if request_data.get("language") == "ta":
                            st.warning(
                                "⚠️ **Tamil Intake (`ta`) — Bilingual Verification Required**: Per station SOP, a fluent Tamil reviewer "
                                "must verify the meaning and accuracy of this draft before committing approval."
                            )

                        side_left, side_right = st.columns(2, gap="medium")
                        with side_left:
                            st.markdown("##### 📝 Original Citizen Statement (Staff View)")
                            st.info(request_data["description"])
                            st.markdown("##### 🔒 PII-Redacted Context Sent to Model")
                            st.code(latest_draft["redacted_input"], language="text")

                        with side_right:
                            st.markdown("##### 🤖 AI Draft Summary")
                            st.success(latest_draft["summary_draft"])
                            st.markdown(
                                f"**Suggested Service Category:** `{latest_draft['suggested_service_type']}` "
                                f"*(Current: `{request_data['service_type']}`)*"
                            )
                            st.markdown("##### ⚠️ Missing Mandatory Intake Fields")
                            if latest_draft["missing_fields"]:
                                for mf in latest_draft["missing_fields"]:
                                    st.markdown(f"- 🔸 **{mf}**")
                            else:
                                st.success("✅ All mandatory intake fields (date, locality, reference/contact) are present.")

                        st.markdown("##### 📚 Grounded Procedural Response Draft (Backed Strictly by Cited SOPs)")
                        st.text_area(
                            "SOP-Grounded Procedural Guidance",
                            value=latest_draft["answer_draft"],
                            height=155,
                            disabled=True,
                            key=f"readonly_ans_{latest_draft['id']}",
                        )

                        st.markdown("##### 🔖 Cited Coordinator-Approved SOP Chunks")
                        if latest_draft.get("citations"):
                            for cit in latest_draft["citations"]:
                                with st.expander(
                                    f"📖 [{cit['document_code']} v{cit['version']}] {cit['document_title']} — {cit['section_ref']} (Chunk #{cit['chunk_id']})",
                                    expanded=True,
                                ):
                                    st.write(cit["content"])
                        else:
                            st.warning("No approved SOP chunks matched; manual officer handling required.")

                        with st.expander("🔍 View Constrained LangGraph Tool Trace & Thread State"):
                            st.json(latest_draft.get("tool_trace", []))

                        # Coordinator Human-in-the-Loop Approval Checkpoint
                        if is_coordinator and latest_draft["state"] == "REVIEW_REQUIRED":
                            st.markdown(
                                "<div class='section-header'>✅ Coordinator Checkpoint Decision (Resume Interrupted LangGraph Thread)</div>",
                                unsafe_allow_html=True,
                            )
                            with st.form(f"agent_checkpoint_form_{latest_draft['id']}"):
                                cp_decision = st.selectbox(
                                    "Checkpoint Action",
                                    ["approve", "edit_and_approve", "reject"],
                                    format_func=lambda v: {
                                        "approve": "✅ Approve AI Draft As-Is & Resume LangGraph to Commit",
                                        "edit_and_approve": "✏️ Edit Draft Summary/Guidance & Approve",
                                        "reject": "❌ Reject AI Draft & Route Request to Manual Review",
                                    }[v],
                                )
                                edited_summary = st.text_input(
                                    "Final Approved Summary (editable)",
                                    value=latest_draft["summary_draft"],
                                )
                                edited_answer = st.text_area(
                                    "Final Approved Procedural Guidance (editable)",
                                    value=latest_draft["answer_draft"],
                                    height=140,
                                )
                                cp_remarks = st.text_input(
                                    "Coordinator Review Remarks *",
                                    value="Verified against station SOP and approved.",
                                )
                                cp_submit = st.form_submit_button(
                                    "⚖️ Resume LangGraph Thread & Commit Checkpoint Decision",
                                    use_container_width=True,
                                )

                            if cp_submit:
                                if len(cp_remarks.strip()) < 3:
                                    st.error("Please provide at least 3 characters of review remarks.")
                                else:
                                    try:
                                        submit_draft_approval(
                                            token=token,
                                            run_id=latest_draft["id"],
                                            expected_version=request_data["version"],
                                            decision=cp_decision,
                                            remarks=cp_remarks,
                                            edited_summary=edited_summary,
                                            edited_answer=edited_answer,
                                        )
                                        st.success("LangGraph thread resumed (`verify_version` -> `commit_decision` -> `END`) and committed with audit log!")
                                        st.rerun()
                                    except Exception as error:
                                        st.error(f"Checkpoint approval failed: {error}")

                        elif latest_draft.get("approval"):
                            appr = latest_draft["approval"]
                            st.info(
                                f"✅ **Checkpoint Resumed & Reviewed by Coordinator #{appr['reviewer_id']}** | "
                                f"Decision: `{appr['decision'].upper()}` | "
                                f"Verified Version: `v{appr['reviewed_version']}` | "
                                f"Remarks: {appr['remarks']}"
                            )

                    # ==========================================================
                    # INTERNAL NOTES & COORDINATOR MANUAL ACTIONS (2-COLUMN)
                    # ==========================================================
                    st.divider()
                    col_notes, col_exec = st.columns(2, gap="large")

                    with col_notes:
                        st.markdown("<div class='section-header'>💬 Station Internal Notes</div>", unsafe_allow_html=True)
                        notes = get_request_notes(token, selected_id)
                        if notes:
                            for note in notes:
                                st.markdown(
                                    f"""
                                    <div style="background:#ffffff;border:1px solid #cbd5e1;border-left:4px solid #1d4ed8;padding:10px 14px;border-radius:8px;margin-bottom:10px;">
                                        <div style="font-size:11px;color:#64748b;font-weight:700;">Officer ID #{note['staff_id']} • {html.escape(str(note['created_at'])[:19].replace('T', ' '))}</div>
                                        <div style="font-size:13px;color:#0f172a;margin-top:4px;white-space:pre-wrap;">{html.escape(note['note'])}</div>
                                    </div>
                                    """,
                                    unsafe_allow_html=True,
                                )
                        else:
                            st.info("No internal notes recorded for this request yet.")

                        with st.form("add_note_form"):
                            note_text = st.text_area("Add Station Note", height=90)
                            note_submitted = st.form_submit_button("💾 Save Internal Note", use_container_width=True)

                        if note_submitted:
                            if not note_text.strip():
                                st.error("Please enter note text.")
                            else:
                                try:
                                    add_request_note(token, selected_id, note_text.strip())
                                    st.success("Internal note saved.")
                                    st.rerun()
                                except Exception as error:
                                    st.error(f"Unable to add note: {error}")

                    with col_exec:
                        st.markdown("<div class='section-header'>⚖️ Coordinator Status Control &amp; Final Execution</div>", unsafe_allow_html=True)
                        if is_coordinator:
                            if request_data["status"] not in ["approved", "completed", "rejected"]:
                                with st.form("coordinator_decision_form"):
                                    decision = st.selectbox(
                                        "Manual Status Transition",
                                        ["start_review", "request_information", "approve", "reject"],
                                        format_func=lambda value: {
                                            "start_review": "🔍 Start Review (UNDER_REVIEW)",
                                            "request_information": "⚠️ Request More Information (NEEDS_INFORMATION)",
                                            "approve": "✅ Approve Request Directly (APPROVED)",
                                            "reject": "❌ Reject Request (REJECTED)",
                                        }[value],
                                    )
                                    remarks = st.text_area("Coordinator Remarks *", height=90)
                                    decision_submitted = st.form_submit_button("Apply Status Transition", use_container_width=True)

                                if decision_submitted:
                                    if len(remarks.strip()) < 3:
                                        st.error("Please enter at least 3 characters of remarks.")
                                    else:
                                        try:
                                            result = submit_decision(
                                                token,
                                                selected_id,
                                                request_data["version"],
                                                decision,
                                                remarks.strip(),
                                            )
                                            st.success(f"Status updated to {result['status'].upper()}.")
                                            st.rerun()
                                        except Exception as error:
                                            st.error(f"Unable to submit decision: {error}")

                            elif request_data["status"] == "approved":
                                st.success("✅ This request is **APPROVED** and ready for final station execution & acknowledgement issuance.")
                                if st.button(
                                    "🚀 Execute Approved Request & Issue Official ACK Reference",
                                    key=f"execute_{selected_id}",
                                    use_container_width=True,
                                ):
                                    try:
                                        result = execute_request(token, selected_id, request_data["version"])
                                        st.success(
                                            f"Executed! Official Reference: **{result['execution_reference']}** | Status: **{result['current_status'].upper()}**"
                                        )
                                        st.rerun()
                                    except Exception as error:
                                        st.error(f"Unable to execute request: {error}")
                            else:
                                st.info(f"🔒 This request is closed in terminal status: **{request_data['status'].upper()}**.")
                        else:
                            st.info(
                                "👮 You are signed in as **Station Staff**. Generating AI drafts and adding notes are enabled. "
                                "Sign in as **Station Coordinator** (`coord_chn1` / `coord_mdu2`) to approve checkpoints or execute requests."
                            )

                    # ==========================================================
                    # AUDIT TRAIL
                    # ==========================================================
                    st.markdown("<div class='section-header'>🛡️ Immutable Station Audit Trail</div>", unsafe_allow_html=True)
                    try:
                        audit_logs = get_request_audit_logs(token, selected_id)
                        if audit_logs:
                            render_table(audit_logs)
                        else:
                            st.info("No audit events recorded for this request.")
                    except Exception as error:
                        st.error(f"Unable to load audit logs: {error}")

            else:
                st.info("No service requests available for this station.")

        except Exception as error:
            st.error(f"Unable to load requests: {error}")

    # -----------------------------------------------------------------
    # PAGE 4: APPROVED SOP KNOWLEDGE BASE
    # -----------------------------------------------------------------
    elif page == "📚 Approved SOP Knowledge Base":
        st.markdown(
            """
            <div class="section-card">
                <div class="section-header">📚 Coordinator-Approved Station SOP Knowledge Base (English &amp; தமிழ்)</div>
                <p style="font-size:13px;color:#475569;margin:0;">
                    Test the hybrid PostgreSQL Full-Text Search (FTS) + Tamil lexical retriever directly. Only active, Coordinator-approved SOP chunks are returned.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("kb_search_form"):
            col_q, col_t = st.columns([3, 1])
            with col_q:
                query = st.text_input(
                    "Search Query (English or தமிழ்)",
                    placeholder="e.g., lost passport PSK verification OR ஒலிபெருக்கி அனுமதி நேரம்",
                )
            with col_t:
                svc_filter = st.selectbox(
                    "Filter by Service Category",
                    ["", "document_request", "permission_request", "general_enquiry"],
                    format_func=lambda v: "All Categories" if v == "" else v,
                )
            search_btn = st.form_submit_button("🔍 Search Approved SOP Chunks", use_container_width=True)

        if search_btn and query.strip():
            try:
                results = search_knowledge(
                    token,
                    query=query.strip(),
                    service_type=svc_filter or None,
                    limit=5,
                )
                if results:
                    st.success(f"Retrieved {len(results)} grounded SOP chunk(s):")
                    for r in results:
                        with st.expander(
                            f"📖 [{r['document_code']} v{r['version']}] {r['document_title']} — {r['section_ref']} (Chunk #{r['chunk_id']})",
                            expanded=True,
                        ):
                            st.write(r["content"])
                            st.caption(f"Service Category: `{r['service_type']}` | Chunk ID: `#{r['chunk_id']}`")
                else:
                    st.warning("No matching approved SOP chunks found.")
            except Exception as error:
                st.error(f"Knowledge search failed: {error}")

        st.markdown("<div class='section-header'>📋 Master Register of Coordinator-Approved SOP Documents (13 SOPs)</div>", unsafe_allow_html=True)
        try:
            docs = get_knowledge_documents(token)
            if docs:
                render_table(docs)
            else:
                st.info("No approved documents loaded yet.")
        except Exception as error:
            st.error(f"Unable to load documents: {error}")

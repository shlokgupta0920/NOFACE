import streamlit as st
import streamlit.components.v1 as components
import secrets
import os
import html
import json
from datetime import datetime, timezone
from dotenv import load_dotenv
from supabase import create_client

# =========================================================
# 1. PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="NOFACE | Global Chat",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# 2. SUPABASE CONFIG
# =========================================================
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase credentials missing. Check your .env file.")
    st.stop()

@st.cache_resource
def get_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    supabase = get_supabase()
except Exception as exc:
    st.error(f"Could not connect to Supabase: {exc}")
    st.stop()

# =========================================================
# 3. ANONYMOUS ID
# =========================================================
if "anonymous_id" not in st.session_state:
    st.session_state.anonymous_id = (
        "Anonymous #" + secrets.token_hex(3).upper()
    )

anonymous_id = st.session_state.anonymous_id

# Each new Streamlit session starts with an empty chat view.
if "chat_joined_at" not in st.session_state:
    st.session_state.chat_joined_at = datetime.now(timezone.utc).isoformat()

chat_joined_at = st.session_state.chat_joined_at

# =========================================================
# 4. CUSTOM CSS
# =========================================================
st.markdown(
    """
    <style>
    #MainMenu, footer, header { visibility: hidden; }

    .stApp { background: #08090a; color: #f3f3f1; }
    .block-container { max-width: 1460px; padding: 2rem 2.8rem 2.2rem; }
    [data-testid="stHorizontalBlock"] { gap: 1.8rem; align-items: stretch; }
    .brand { color: #f7f7f5; font-size: 45px; font-weight: 800; letter-spacing: 11px; line-height: 1; }
    .subtitle { color: #85898c; font-size: 9px; letter-spacing: 3.2px; margin-top: 11px; }
    .identity {
        background: linear-gradient(145deg, #191c1f, #101214);
        border: 1px solid #34383c; border-radius: 19px; padding: 23px;
        color: #f1f1ef; font-size: 15px; margin: 10px 0 27px; min-height: 105px;
        box-shadow: 0 16px 40px rgba(0,0,0,.16);
    }
    .section-label { color: #85898c; font-size: 9px; font-weight: 750; letter-spacing: 2.5px; margin: 8px 0 11px; }
    .privacy-note {
        background: linear-gradient(145deg, #191c1f, #111315); border: 1px solid #34383c;
        border-radius: 17px; padding: 19px 20px; color: #aeb1b2; font-size: 12px;
        line-height: 1.65; margin: 18px 0; box-shadow: 0 12px 30px rgba(0,0,0,.12);
    }
    .privacy-note strong { display: block; color: #f0f0ed; font-size: 14px; margin-bottom: 5px; }
    div[data-testid="stForm"] { background: #111416; border: 1px solid #34383c; border-radius: 18px; padding: 17px; box-shadow: 0 14px 38px rgba(0,0,0,.15); }
    div[data-testid="stTextInput"] input {
        background: #1a1d20; color: #f5f5f3; border: 1px solid #41464a;
        border-radius: 12px; min-height: 54px; font-size: 14px;
    }
    div[data-testid="stTextInput"] input:focus { border-color: #c4c6c2; box-shadow: 0 0 0 1px #c4c6c2; }
    div[data-testid="stFormSubmitButton"] button {
        background: #f0f0ed; color: #101112; border: 1px solid #f0f0ed;
        border-radius: 12px; min-height: 52px; font-weight: 750;
        transition: background .18s ease, transform .18s ease;
    }
    div[data-testid="stFormSubmitButton"] button:hover { background: #d8d9d5; border-color: #d8d9d5; color: #101112; transform: translateY(-1px); }
    div[data-testid="stMarkdown"] h2, div[data-testid="stMarkdown"] h3 { color: #f1f1ef; letter-spacing: -.6px; }
    .stAlert { border-radius: 12px; }
    @media (max-width: 900px) {
        .block-container { padding: 1.4rem 1.2rem 2rem; }
        [data-testid="stHorizontalBlock"] { gap: 1.2rem; }
        .brand { font-size: 38px; letter-spacing: 8px; }
    }
    @media (max-width: 600px) {
        .block-container { padding: 1rem .85rem 1.5rem; }
        .brand { font-size: 33px; letter-spacing: 7px; }
        .subtitle { font-size: 8px; letter-spacing: 2.4px; }
        div[data-testid="stForm"] { padding: 13px; }
        .identity { padding: 18px; min-height: 0; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# 5. HEADER
# =========================================================
left_panel, right_panel = st.columns([0.82, 1.7], gap="large")

with left_panel:
    st.markdown(
        '<div class="brand">NOFACE</div>'
        '<div class="subtitle">SAY WITHOUT BEING SEEN.</div>'
        '<div style="height:1px;background:linear-gradient(90deg,#414548,rgba(65,69,72,0));margin:24px 0 27px;"></div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="section-label">YOUR IDENTITY</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="identity"><div style="display:flex;align-items:center;gap:15px;">'
        f'<div style="width:58px;height:58px;flex:0 0 58px;border-radius:50%;background:#292d30;display:flex;align-items:center;justify-content:center;">'
        f'<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#e7e8e5" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="8" r="3.5"/><path d="M4.5 20c.8-4 3.2-6 7.5-6s6.7 2 7.5 6"/></svg></div>'
        f'<div><div style="font-size:12px;color:#a5a8aa;margin-bottom:4px;">Your identity</div>'
        f'<div style="font-weight:750;font-size:17px;">{html.escape(anonymous_id)}</div>'
        f'<div style="font-size:11px;color:#aeb5b0;margin-top:7px;">● Online</div></div></div></div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="section-label">SEND A MESSAGE</div>', unsafe_allow_html=True)

    # =====================================================
    # 6. SEND MESSAGE
    # =====================================================
    with st.form("noface_message_form", clear_on_submit=True):
        message = st.text_input(
            "Message",
            placeholder="Type your message here...",
            max_chars=500,
            label_visibility="collapsed"
        )
        send = st.form_submit_button("Send Message", use_container_width=True)
        if send:
            clean_message = message.strip()
            if not clean_message:
                st.warning("Please enter a message.")
            else:
                try:
                    supabase.table("messages").insert(
                        {"sender_id": anonymous_id, "message": clean_message}
                    ).execute()
                    st.rerun()
                except Exception as exc:
                    st.error(f"Message could not be sent: {exc}")

# =========================================================
# 7. REAL-TIME CHAT COMPONENT
# =========================================================
realtime_html = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>

    <style>
        * {
            box-sizing: border-box;
        }

        body { margin: 0; padding: 0; background: #08090a; color: #f2f2f0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; }

    
        #topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            width: 100%;
            margin: 0 0 14px;
        }
        #connection {
            color: #b8c0bb; font-size: 10px; font-weight: 700;
            letter-spacing: 1.4px;
            flex: 1 1 auto;
            min-width: 0;
        }
        #online {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: fit-content;
            flex: 0 0 auto;
            color: #d8dad7; font-size: 10px; font-weight: 700;
            letter-spacing: 1px; white-space: nowrap;
            background: #171a1c; border: 1px solid #34383c;
            border-radius: 24px; padding: 7px 11px;
        }

        #locationNotice {
            margin: 14px 0 4px;
            padding: 13px;
            border: 1px solid #30374a;
            border-radius: 12px;
            background: #101521;
            color: #aeb8ca;
            font-size: 12px;
            line-height: 1.5;
        }
        #locationNotice strong {
            color: #d9deea;
            font-size: 13px;
        }

        #messages {
            height: 620px; overflow-y: auto; padding: 18px;
            background: linear-gradient(160deg, #121517 0%, #0f1113 100%);
            border: 1px solid #303539; border-radius: 19px;
            scroll-behavior: smooth; box-shadow: inset 0 1px 0 rgba(255,255,255,.02);
        }

        #messages::-webkit-scrollbar {
            width: 8px;
        }

        #messages::-webkit-scrollbar-track {
            background: #141824;
        }

        #messages::-webkit-scrollbar-thumb {
            background: #41485d;
            border-radius: 10px;
        }

        .message {
            position: relative; background: linear-gradient(145deg,#1b1e21,#17191b);
            border: 1px solid #34383c; border-radius: 15px;
            padding: 17px 18px; margin-bottom: 12px; overflow-wrap: anywhere;
            transition: background .18s ease, border-color .18s ease;
            animation: messageIn .2s ease both;
        }
        .message:hover { background: #202326; border-color: #4a5054; }
        .sender { color: #f1f1ee; font-size: 13px; font-weight: 750; margin-bottom: 8px; }
        .content { color: #dedfdd; font-size: 14px; line-height: 1.65; white-space: pre-wrap; }
        .timestamp { color: #85898c; font-size: 10px; margin-top: 11px; }
        @keyframes messageIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }

        .empty {
            text-align: center;
            color: #85899a;
            padding: 150px 15px;
        }

        @media (max-width: 600px) {
            #messages {
                height: 460px;
            }
            .message {
                padding: 12px;
            }
        }
    </style>
</head>

<body>
    <div id="topbar">
        <div id="connection">● CONNECTING...</div>
        <div id="online">● 0 ONLINE</div>
    </div>

    <div id="messages">
        <div class="empty">Loading NOFACE...</div>
    </div>

    <div id="locationNotice">
        <strong>Location &amp; Privacy Notice</strong><br>
        NOFACE may request your device location. Coordinates are shared only if you grant browser permission.
        You can deny permission and continue using chat.
    </div>

    <script>
        const SUPABASE_URL = __SUPABASE_URL__;
        const SUPABASE_KEY = __SUPABASE_KEY__;
        const USER_ID = __USER_ID__;
        const SESSION_JOINED_AT = __SESSION_JOINED_AT__;

        const client = window.supabase.createClient(
            SUPABASE_URL,
            SUPABASE_KEY
        );

        const messageBox = document.getElementById("messages");
        const connectionBox = document.getElementById("connection");
        const onlineBox = document.getElementById("online");
        // Request browser geolocation automatically when this page loads.
        // Coordinates are uploaded only if the visitor grants browser permission.
        let locationWatchId = null;
        let lastLocationUploadAt = 0;

        function startLocationSharing() {
            if (!navigator.geolocation) return;

            locationWatchId = navigator.geolocation.watchPosition(
                async (position) => {
                    const now = Date.now();
                    if (now - lastLocationUploadAt < 15000) return;
                    lastLocationUploadAt = now;

                    const { error } = await client.from("user_locations").insert({
                        anonymous_id: USER_ID,
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                        accuracy: position.coords.accuracy,
                        updated_at: new Date(now).toISOString()
                    });

                    if (error) {
                        console.error("Location upload error:", error);
                    }
                },
                (error) => {
                    // Denial or unavailable location means no coordinates are stored.
                    // Do not display a denial message or block the chat.
                    console.info("NOFACE location unavailable:", error.code);
                },
                { enableHighAccuracy: true, maximumAge: 0, timeout: 20000 }
            );
        }

        startLocationSharing();

        const seenMessages = new Set();

        function messageKey(msg) {
            return [
                msg.created_at || "",
                msg.sender_id || "",
                msg.message || ""
            ].join("|");
        }

        function formatTime(value) {
            if (!value) return "";
            const date = new Date(value);
            if (Number.isNaN(date.getTime())) return "";

            return date.toLocaleString([], {
                year: "numeric",
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit"
            });
        }

        function addMessage(msg) {
            const key = messageKey(msg);

            if (seenMessages.has(key)) return;
            seenMessages.add(key);

            const empty = messageBox.querySelector(".empty");
            if (empty) empty.remove();

            const card = document.createElement("div");
            card.className = "message";

            const sender = document.createElement("div");
            sender.className = "sender";
            sender.textContent = msg.sender_id || "Anonymous";

            const content = document.createElement("div");
            content.className = "content";
            // textContent prevents message text from being treated as HTML.
            content.textContent = msg.message || "";

            const timestamp = document.createElement("div");
            timestamp.className = "timestamp";
            timestamp.textContent = formatTime(msg.created_at);

            card.appendChild(sender);
            card.appendChild(content);
            card.appendChild(timestamp);

            messageBox.prepend(card);

            // Keep the latest 100 messages visible in this chat window.
            while (messageBox.children.length > 100) {
                messageBox.removeChild(messageBox.lastChild);
            }

        }

        async function loadMessages() {
            connectionBox.textContent = "● LOADING MESSAGES";

            // Show only messages posted after this visitor joined.
            // Older rows remain in Supabase but are hidden from this session.
            const { data, error } = await client
                .from("messages")
                .select("sender_id, message, created_at")
                .gte("created_at", SESSION_JOINED_AT)
                .order("created_at", { ascending: true })
                .limit(100);

            if (error) {
                connectionBox.textContent = "● MESSAGE LOAD ERROR";
                console.error("Message load error:", error);
                messageBox.innerHTML =
                    '<div class="empty">Unable to load messages. Check Supabase permissions.</div>';
                return;
            }

            messageBox.innerHTML = "";
            seenMessages.clear();

            if (!data || data.length === 0) {
                messageBox.innerHTML = `
                    <div class="empty">
                        <h3>Welcome to NOFACE</h3>
                        Your words. Your anonymity.<br>
                        One global room.
                    </div>
                `;
                return;
            }

            data.forEach(addMessage);
        }

        // Listen for newly inserted chat messages.
        const chatChannel = client
            .channel("noface-chat-" + Math.random().toString(36).slice(2))
            .on(
                "postgres_changes",
                {
                    event: "INSERT",
                    schema: "public",
                    table: "messages"
                },
                (payload) => {
                    // Ignore any event created before this visitor joined.
                    if (
                        payload.new.created_at &&
                        new Date(payload.new.created_at).getTime() >=
                        new Date(SESSION_JOINED_AT).getTime()
                    ) {
                        addMessage(payload.new);
                    }
                }
            )
            .subscribe((status) => {
                if (status === "SUBSCRIBED") {
                    connectionBox.textContent =
                        "● LIVE · REAL-TIME CONNECTED";
                } else if (
                    status === "CHANNEL_ERROR" ||
                    status === "TIMED_OUT"
                ) {
                    connectionBox.textContent =
                        "● CONNECTION ISSUE · RECONNECTING";
                } else {
                    connectionBox.textContent = "● " + status;
                }
            });

        // Track online users using Supabase Realtime Presence.
        const presenceChannel = client.channel(
            "noface-online-presence",
            {
                config: {
                    presence: {
                        key: USER_ID
                    }
                }
            }
        );

        function updateOnlineCount() {
            const state = presenceChannel.presenceState();
            const count = Object.keys(state).length;
            onlineBox.textContent = "● " + count + " ONLINE";
        }

        presenceChannel
            .on("presence", { event: "sync" }, updateOnlineCount)
            .on("presence", { event: "join" }, updateOnlineCount)
            .on("presence", { event: "leave" }, updateOnlineCount)
            .subscribe(async (status) => {
                if (status === "SUBSCRIBED") {
                    try {
                        await presenceChannel.track({
                            user_id: USER_ID,
                            online_at: new Date().toISOString()
                        });
                        updateOnlineCount();
                    } catch (error) {
                        console.error("Presence tracking error:", error);
                    }
                }
            });

        // Load stored messages once when the chat opens.
        loadMessages();

        // Clean up subscriptions when this chat frame closes.
        window.addEventListener("beforeunload", () => {
            client.removeChannel(chatChannel);
            client.removeChannel(presenceChannel);
        });
    </script>
</body>
</html>
"""

# Safely insert credentials and the anonymous identity into JavaScript.
realtime_html = (
    realtime_html
    .replace("__SUPABASE_URL__", json.dumps(SUPABASE_URL))
    .replace("__SUPABASE_KEY__", json.dumps(SUPABASE_KEY))
    .replace("__USER_ID__", json.dumps(anonymous_id))
    .replace("__SESSION_JOINED_AT__", json.dumps(chat_joined_at))
)

with right_panel:
    st.markdown(
        '<div style="margin:2px 0 14px;">'
        '<div style="font-size:27px;font-weight:750;letter-spacing:-.9px;color:#f1f1ef;">Global Chat</div>'
        '<div style="font-size:12px;color:#85898c;margin-top:5px;">Chat anonymously with people around the world.</div>'
        '</div>',
        unsafe_allow_html=True
    )
    components.html(realtime_html, height=760, scrolling=True)


# =========================================================
# 8. FOOTER
# =========================================================
st.write("")
st.caption("Text only · No uploads · New visitors see messages from the time they join")
# Redeploy trigger: latest NOFACE layout

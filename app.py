import streamlit as st
import anthropic
from supabase import create_client
from datetime import datetime, timezone

# Page config
st.set_page_config(
    page_title="Haiku Generator",
    page_icon="🎋",
    layout="centered"
)

# Initialize clients
@st.cache_resource
def get_anthropic_client():
    return anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

def generate_haiku(theme: str) -> str:
    """Generate a haiku using Claude API."""
    client = get_anthropic_client()

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=150,
        messages=[
            {
                "role": "user",
                "content": f"""Write a haiku about: {theme}

Rules:
- Follow the traditional 5-7-5 syllable structure exactly
- First line: 5 syllables
- Second line: 7 syllables
- Third line: 5 syllables
- Capture the essence of the theme with vivid imagery
- Return ONLY the three lines of the haiku, nothing else"""
            }
        ]
    )

    return message.content[0].text.strip()

def save_haiku(theme: str, haiku: str):
    """Save haiku to Supabase."""
    supabase = get_supabase_client()
    supabase.table("haikus").insert({
        "theme": theme,
        "haiku": haiku
    }).execute()

def get_past_haikus(limit: int = 20):
    """Retrieve past haikus from Supabase."""
    supabase = get_supabase_client()
    response = supabase.table("haikus").select("*").order(
        "created_at", desc=True
    ).limit(limit).execute()
    return response.data

def format_time_ago(dt_string):
    """Format datetime string as relative time."""
    dt = datetime.fromisoformat(dt_string.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    diff = now - dt

    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds >= 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds >= 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"

# Custom CSS for styling
st.markdown("""
<style>
.haiku-display {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 15px;
    text-align: center;
    margin: 1rem 0;
}
.haiku-text {
    color: white;
    font-size: 1.3rem;
    font-style: italic;
    line-height: 2;
    font-family: 'Georgia', serif;
}
.history-card {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
    border-left: 4px solid #667eea;
}
</style>
""", unsafe_allow_html=True)

# Main app
st.title("🎋 Haiku Generator")
st.markdown("*Transform your ideas into beautiful haikus*")

# Input section
st.markdown("---")
theme = st.text_input(
    "Enter your theme or key elements:",
    placeholder="e.g., cherry blossoms in spring, ocean waves at sunset, morning coffee..."
)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    generate_button = st.button("✨ Generate Haiku", use_container_width=True)

# Generation and display
if generate_button and theme:
    with st.spinner("Crafting your haiku..."):
        try:
            haiku = generate_haiku(theme)
            save_haiku(theme, haiku)

            st.markdown("---")
            st.markdown("### Your Haiku")

            # Display haiku with styling
            haiku_lines = haiku.split('\n')
            haiku_html = '<br>'.join(haiku_lines)
            st.markdown(f"""
            <div class="haiku-display">
                <div class="haiku-text">{haiku_html}</div>
            </div>
            """, unsafe_allow_html=True)

            st.success(f"Haiku saved! Theme: *{theme}*")

        except Exception as e:
            st.error(f"Error generating haiku: {str(e)}")

elif generate_button and not theme:
    st.warning("Please enter a theme or key elements first.")

# History section
st.markdown("---")
with st.expander("📜 Past Haikus", expanded=False):
    try:
        past_haikus = get_past_haikus()

        if past_haikus:
            for h in past_haikus:
                time_ago = format_time_ago(h["created_at"])
                st.markdown(f"""
                <div class="history-card">
                    <strong>Theme:</strong> {h['theme']}<br>
                    <small style="color: #666;">{time_ago}</small>
                    <hr style="margin: 0.5rem 0;">
                    <em>{h['haiku'].replace(chr(10), '<br>')}</em>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No haikus yet. Generate your first one above!")

    except Exception as e:
        st.error(f"Could not load history: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "<center><small>Powered by Claude AI & Supabase</small></center>",
    unsafe_allow_html=True
)

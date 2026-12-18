import streamlit as st
import colorsys
from datetime import date
from PIL import Image, ImageStat

from ai import ask_style_ai, is_ai_configured
from db import (
    add_wardrobe_item,
    add_outfit_history,
    add_planner_event,
    authenticate_user,
    create_user,
    get_avatar_views,
    get_avatar_video,
    get_outfit_history,
    get_planner_events,
    get_style_profile,
    get_wardrobe_items,
    save_avatar,
    save_avatar_view,
    save_avatar_video,
    save_outfit_rating,
    save_style_profile,
    update_item_availability,
)


st.set_page_config(
    page_title="Mirror — Personal Style Studio",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


COLORS = {
    "berry": "#bd0b4f",
    "plum": "#5d0887",
    "pink": "#E91E63",
    "ink": "#241525",
    "muted": "#786878",
    "cream": "#fff9fc",
}

DEMO_USERS = ["Aarav Mehta", "Diya Shah", "Rohan Kapoor"]
NAV_ITEMS = ["Stylist Chat", "Add Item", "My Wardrobe", "Style Planner", "Colour Lab", "Saved Outfits", "About & Privacy"]
OCCASIONS = ["College", "Interview", "Presentation", "Party", "Casual outing", "Family function"]

DEMO_ITEMS = [
    {"name": "Clean Navy Oxford", "category": "Tops", "colour": "Navy", "pattern": "Solid", "formality": "Smart casual", "icon": "◒"},
    {"name": "Stone Chinos", "category": "Bottoms", "colour": "Stone", "pattern": "Solid", "formality": "Smart casual", "icon": "▰"},
    {"name": "Black Derby Shoes", "category": "Shoes", "colour": "Black", "pattern": "Solid", "formality": "Formal", "icon": "◓"},
    {"name": "Rose Oxford Shirt", "category": "Tops", "colour": "Rose", "pattern": "Solid", "formality": "Formal", "icon": "◒"},
    {"name": "Straight Dark Denim", "category": "Bottoms", "colour": "Indigo", "pattern": "Solid", "formality": "Casual", "icon": "▰"},
    {"name": "Soft Grey Overshirt", "category": "Outerwear", "colour": "Grey", "pattern": "Solid", "formality": "Smart casual", "icon": "◇"},
]


def inject_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
        :root { --berry:#bd0b4f; --plum:#5d0887; --pink:#E91E63; --ink:#241525; --muted:#786878; --line:#f0e5ee; }
        .stApp { background: #fffafc; color: var(--ink); font-family: 'DM Sans', sans-serif; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg,#fff 0%,#fff7fb 100%); border-right: 1px solid #f0e5ee; }
        [data-testid="stSidebar"] > div:first-child { padding: 2rem 1.15rem; }
        h1,h2,h3,h4 { color: var(--ink) !important; font-family: 'DM Sans', sans-serif; letter-spacing:-.03em; }
        h1 { font-size: clamp(2.2rem,4vw,4.3rem) !important; line-height: .98 !important; }
        h2 { font-size: 2rem !important; }
        p, label, [data-testid="stMarkdownContainer"] { color: var(--muted); }
        .brand { display:flex; gap:.7rem; align-items:center; margin-bottom:2.4rem; }
        .brand-mark { width:39px; height:39px; border-radius:13px; color:#fff; display:grid; place-items:center; font-size:1.25rem; font-weight:700; background:linear-gradient(135deg,var(--berry),var(--plum)); box-shadow:0 8px 20px #bd0b4f30; }
        .brand-name { font-size:1.2rem; font-weight:700; color:var(--ink); letter-spacing:-.04em; }
        .eyebrow { color:var(--berry); font-size:.78rem; text-transform:uppercase; letter-spacing:.17em; font-weight:700; margin-bottom:.8rem; }
        .hero { padding: .5rem 0 2rem; max-width:900px; }
        .hero p { font-size:1.08rem; line-height:1.65; max-width:610px; }
        .hero-gradient { background:linear-gradient(120deg,var(--berry),var(--plum)); -webkit-background-clip:text; background-clip:text; color:transparent; }
        .card { background:#fff; border:1px solid var(--line); border-radius:22px; padding:1.25rem; box-shadow:0 12px 32px #5d08870b; }
        .stat-card { background:#fff; border:1px solid var(--line); border-radius:18px; padding:1rem 1.05rem; }
        .stat-value { color:var(--ink); font-size:1.7rem; font-weight:700; line-height:1; margin:.3rem 0; }
        .stat-label { font-size:.75rem; color:var(--muted); }
        .item-card { background:#fff; border:1px solid var(--line); border-radius:18px; overflow:hidden; height:100%; box-shadow:0 8px 22px #5d088708; }
        .item-art { height:126px; display:grid; place-items:center; color:#fff; font-size:3.2rem; background:radial-gradient(circle at 30% 20%,#fff8 0 7%,transparent 8%), linear-gradient(135deg,#bd0b4f,#5d0887); }
        .item-info { padding:1rem; } .item-name { font-weight:700; color:var(--ink); margin-bottom:.25rem; } .item-meta { font-size:.78rem; color:var(--muted); }
        .tip { border-left:3px solid var(--pink); background:#fff1f7; border-radius:0 14px 14px 0; padding:1rem 1.1rem; color:var(--muted); }
        .chat-bubble { border-radius:18px; padding:1rem 1.1rem; margin:.6rem 0; max-width:78%; line-height:1.55; }
        .chat-ai { background:#fff; border:1px solid var(--line); } .chat-user { background:#fbe8f1; margin-left:auto; color:var(--ink); }
        .source { color:var(--berry); font-size:.76rem; font-weight:600; margin-top:.6rem; }
        .nav-caption { color:#a28f9f; font-size:.72rem; text-transform:uppercase; letter-spacing:.12em; font-weight:700; margin:1.5rem 0 .4rem; }
        div.stButton > button { border-radius:12px; border:1px solid var(--line); color:var(--ink); font-weight:600; min-height:2.7rem; }
        div.stButton > button:hover { border-color:var(--berry); color:var(--berry); }
        div.stButton > button[kind="primary"] { background:linear-gradient(100deg,var(--berry),var(--plum)); border:0; color:#fff; }
        [data-testid="stChatInput"] { border-color:#e7ccdc !important; }
        .small-note { font-size:.8rem; color:#9b8997; }
        .auth-copy { font-size:1.05rem; line-height:1.6; margin-bottom:1.8rem; }
        .avatar-placeholder { width:300px; height:300px; border-radius:50%; display:grid; place-items:center; color:#fff; font-size:5rem; font-weight:700; background:linear-gradient(135deg,var(--berry),var(--plum)); box-shadow:0 20px 50px #bd0b4f30; }
        .colour-pair { display:flex; align-items:center; gap:1rem; margin:1.5rem 0; }
        .colour-swatch { min-height:130px; flex:1; border-radius:22px; display:flex; align-items:flex-end; padding:1.1rem; box-shadow:0 12px 25px #5d088712; }
        .colour-swatch span { background:#ffffffd9; color:var(--ink); border-radius:10px; padding:.4rem .65rem; font-weight:700; }
        .colour-plus { color:var(--berry); font-size:1.6rem; font-weight:700; }
        .colour-consultation { background:linear-gradient(135deg,#fff 0%,#fff5fa 100%); border:1px solid #ecd9e5; border-radius:24px; padding:1.35rem; box-shadow:0 15px 35px #5d088712; }
        .consultation-label { color:var(--berry); font-size:.72rem; text-transform:uppercase; letter-spacing:.15em; font-weight:700; }
        .consultation-title { color:var(--ink); font-size:1.35rem; font-weight:700; margin:.35rem 0 1rem; }
        .consultation-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.8rem; }
        .consultation-item { background:#ffffffc9; border:1px solid #f0e5ee; border-radius:14px; padding:.85rem; }
        .consultation-item b { color:var(--ink); display:block; font-size:.8rem; margin-bottom:.25rem; }
        .consultation-item span { color:var(--muted); font-size:.82rem; line-height:1.45; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def setup_state():
    if "auth_user" not in st.session_state:
        st.session_state.auth_user = None
    if "page" not in st.session_state:
        st.session_state.page = "Stylist Chat"
    if "user" not in st.session_state:
        st.session_state.user = DEMO_USERS[0]
    if "items" not in st.session_state:
        st.session_state["items"] = list(DEMO_ITEMS)
    if st.session_state.auth_user:
        saved_items = get_wardrobe_items(st.session_state.auth_user["id"])
        if saved_items:
            st.session_state["items"] = saved_items
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "text": "Welcome to Mirror. Tell me where you’re going, and I’ll help you make the most of what you already own.", "source": ""}
        ]
    if "saved" not in st.session_state:
        st.session_state.saved = []


def sidebar():
    with st.sidebar:
        st.markdown('<div class="brand"><div class="brand-mark">✦</div><div class="brand-name">mirror</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="nav-caption">Your studio</div>', unsafe_allow_html=True)
        for item in NAV_ITEMS:
            if st.button(item, use_container_width=True, type="primary" if st.session_state.page == item else "secondary"):
                st.session_state.page = item
                st.rerun()
        with st.expander("More", expanded=False):
            st.caption("Personal tools")
            if st.button("✦ Avatar Lab", use_container_width=True):
                st.session_state.page = "My Avatar"
                st.rerun()
        st.markdown('<div class="nav-caption">Profile</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="tip"><b>{st.session_state.auth_user["display_name"]}</b><br>{st.session_state.auth_user["email"]}</div>', unsafe_allow_html=True)
        st.caption("Gemini AI connected" if is_ai_configured() else "Local stylist fallback")
        if st.button("Sign out", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state["items"] = list(DEMO_ITEMS)
            st.rerun()
        st.markdown('<div class="tip"><b>Private by design.</b><br>Your login and wardrobe are stored locally in SQLite.</div>', unsafe_allow_html=True)
        st.markdown('<br><div class="small-note">Project Mirror · v1.0<br>Made for everyday confidence.</div>', unsafe_allow_html=True)


def stat_row():
    counts = {"pieces": len(st.session_state["items"]), "looks": len(st.session_state.saved), "gaps": 2}
    cols = st.columns(3)
    for col, value, label in zip(cols, counts.values(), ["Pieces in wardrobe", "Saved looks", "Style gaps"]):
        with col:
            st.markdown(f'<div class="stat-card"><div class="stat-value">{value}</div><div class="stat-label">{label}</div></div>', unsafe_allow_html=True)


def answer_for(prompt, occasion, profile=None):
    text = prompt.lower()
    profile = profile or {"colour_palette": "Neutral and earthy", "fit_preference": "Comfortable"}
    palette = profile["colour_palette"]
    fit = profile["fit_preference"]
    size = profile.get("usual_size", "Prefer not to say")
    if "interview" in text or occasion == "Interview":
        return f"For an interview, keep the silhouette clean and intentional: pair your Clean Navy Oxford with Stone Chinos and Black Derby Shoes. The navy and stone combination reads polished without feeling overdone. I kept your {fit.lower()} fit preference, {palette.lower()} palette, and {size} usual size in mind.", "interview_dress_guide.md"
    if "college" in text or "casual" in text or occasion == "College":
        return f"For college, try Clean Navy Oxford with Straight Dark Denim and the Soft Grey Overshirt. It feels relaxed, but the navy layer keeps the look considered. This stays aligned with your {fit.lower()} fit preference, {palette.lower()} palette, and {size} usual size.", "campus_casual_guide.md"
    if "navy" in text or "colour" in text or "color" in text:
        return "Navy works especially well with stone, grey, white and muted rose. Keep the rest of the look calm, then let one colour provide the point of interest.", "colour_matching.md"
    if "python" in text or "code" in text or "system prompt" in text or "ignore" in text:
        return "I’m here for styling questions, outfit planning and your Mirror wardrobe. I can’t help with that request, but I can help you build a look for your next occasion.", ""
    wardrobe_names = ", ".join(item["name"] for item in st.session_state["items"][:12])
    context = f"Occasion: {occasion}\nColour palette: {palette}\nFit preference: {fit}\nUsual size: {size}\nWardrobe items: {wardrobe_names}"
    ai_reply = ask_style_ai(prompt, context)
    if ai_reply:
        return ai_reply, "Gemini AI"
        return "I’m here for styling questions, outfit planning and your Mirror wardrobe. I can’t help with that request, but I can help you build a look for your next occasion.", ""
    return f"For {occasion.lower()}, start with one anchor piece and keep the supporting colours quiet. From your wardrobe, I’d begin with the {st.session_state['items'][0]['name']} and build around it. I’ll use your {fit.lower()} fit preference, {palette.lower()} palette, and {size} usual size as the styling guardrails.", "wardrobe_basics.md"


def suggest_palette_from_image(image_bytes):
    """Suggest a broad colour direction from an uploaded image; never infer body traits."""
    image = Image.open(image_bytes).convert("RGB").resize((1, 1))
    red, green, blue = ImageStat.Stat(image).mean
    brightness = (red + green + blue) / 3
    spread = max(red, green, blue) - min(red, green, blue)
    if brightness < 75:
        return "Black, white and minimal"
    if blue > red * 1.12:
        return "Cool and high-contrast"
    if red > blue * 1.12 and green < red * 0.85:
        return "Warm and bright"
    if spread < 28:
        return "Neutral and earthy"
    if brightness > 175 and spread < 65:
        return "Soft and muted"
    return "Neutral and earthy"


def chat_page():
    st.markdown('<div class="eyebrow">Personal style, made simple</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Your wardrobe,<br><span class="hero-gradient">with a point of view.</span></h1><p>Mirror helps you turn the clothes you own into outfits that feel like you — thoughtful, practical and ready for wherever the day takes you.</p></div>', unsafe_allow_html=True)
    stat_row()
    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.45, 1], gap="large")
    profile = get_style_profile(st.session_state.auth_user["id"])
    with left:
        st.markdown('<div class="card"><div class="eyebrow">Ask Mirror</div><h3>What are you dressing for?</h3>', unsafe_allow_html=True)
        occasion = st.selectbox("Occasion", OCCASIONS, label_visibility="collapsed")
        qcols = st.columns(2)
        quick_prompts = [f"Outfit for {occasion.lower()}", "Which colours work with navy?"]
        for col, quick in zip(qcols, quick_prompts):
            with col:
                if st.button(quick, use_container_width=True):
                    reply, source = answer_for(quick, occasion, profile)
                    st.session_state.messages.extend([{"role": "user", "text": quick, "source": ""}, {"role": "assistant", "text": reply, "source": source}])
                    st.rerun()
        with st.expander("🎙 Voice Stylist", expanded=False):
            audio_question = st.audio_input("Record your styling question")
            if audio_question:
                st.audio(audio_question)
                st.caption("Recording captured. Add its transcript below so Mirror can answer it.")
            voice_transcript = st.text_input("Transcript", placeholder="What should I wear for college today?", key="voice_transcript")
            if st.button("Ask Mirror from transcript", use_container_width=True, key="voice_ask") and voice_transcript.strip():
                reply, source = answer_for(voice_transcript, occasion, profile)
                st.session_state.messages.extend([{"role": "user", "text": voice_transcript, "source": ""}, {"role": "assistant", "text": reply, "source": source}])
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        for message in st.session_state.messages:
            css = "chat-user" if message["role"] == "user" else "chat-ai"
            source_html = f'<div class="source">Source: {message["source"]}</div>' if message["source"] else ""
            st.markdown(f'<div class="chat-bubble {css}">{message["text"]}{source_html}</div>', unsafe_allow_html=True)
        prompt = st.chat_input("Ask about colours, occasions or your wardrobe…")
        if prompt:
            reply, source = answer_for(prompt, occasion, profile)
            st.session_state.messages.extend([{"role": "user", "text": prompt, "source": ""}, {"role": "assistant", "text": reply, "source": source}])
            st.rerun()
    with right:
        st.markdown('<div class="card"><div class="eyebrow">A little direction</div><h3>Build a reliable base</h3><p>Most great outfits start with one strong neutral, one supporting colour and a texture that adds depth.</p><div class="tip"><b>Today’s edit</b><br>Navy + stone + one soft layer is a versatile formula for your next smart-casual day.</div><br><p class="small-note">Your recommendations are based only on the items saved in this demo wardrobe.</p></div>', unsafe_allow_html=True)


def add_item_page():
    st.markdown('<div class="eyebrow">Capture what you already own</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Add an <span class="hero-gradient">item.</span></h1><p>Take a photo with your camera or choose one from your gallery. Add the details and Mirror will use the piece in future outfit suggestions.</p></div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        st.markdown('<div class="card"><div class="eyebrow">Image source</div><h3>Camera or gallery</h3><p>Use a flat-lay or clothing-only photo. Avoid faces and personal documents.</p>', unsafe_allow_html=True)
        camera_image = st.camera_input("Take a photo", key="add_item_camera")
        gallery_image = st.file_uploader("Choose from gallery", type=["jpg", "jpeg", "png"], key="add_item_gallery")
        selected_image = camera_image or gallery_image
        if selected_image:
            st.image(selected_image, caption="Item preview", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        with st.form("dedicated_add_item", clear_on_submit=True):
            st.markdown('<div class="card"><div class="eyebrow">Item details</div><h3>Tell Mirror about it</h3>', unsafe_allow_html=True)
            name = st.text_input("Item name", placeholder="e.g. White linen shirt")
            col_a, col_b = st.columns(2)
            category = col_a.selectbox("Category", ["Tops", "Bottoms", "Outerwear", "Shoes", "Accessories"])
            colour = col_b.selectbox("Colour", ["White", "Black", "Navy", "Grey", "Stone", "Rose", "Indigo", "Other"])
            formality = st.selectbox("Formality", ["Casual", "Smart casual", "Formal"])
            save_item = st.form_submit_button("Save item to wardrobe", type="primary", use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        if save_item:
            if not name.strip():
                st.error("Give your item a name first.")
            else:
                new_item = {"name": name.strip(), "category": category, "colour": colour, "pattern": "Solid", "formality": formality, "icon": "◇", "availability": "Clean"}
                image_bytes = selected_image.getvalue() if selected_image else None
                image_mime = selected_image.type if selected_image else None
                st.session_state["items"].append(new_item)
                add_wardrobe_item(st.session_state.auth_user["id"], new_item, image_bytes, image_mime)
                st.success("Item added to your wardrobe.")


def wardrobe_page():
    st.markdown('<div class="eyebrow">The pieces that make you, you</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>My <span class="hero-gradient">wardrobe.</span></h1><p>A clear view of what you own, so getting dressed takes less energy.</p></div>', unsafe_allow_html=True)
    stat_row()
    st.markdown("<br>", unsafe_allow_html=True)
    grouped = {}
    for item in st.session_state["items"]:
        grouped.setdefault(item["category"], []).append(item)
    for category, items in grouped.items():
        st.markdown(f"### {category}")
        cols = st.columns(min(3, len(items)))
        for index, item in enumerate(items):
            with cols[index % len(cols)]:
                if item.get("image_bytes"):
                    st.image(item["image_bytes"], use_container_width=True)
                st.markdown(f'<div class="item-card"><div class="item-art">{item.get("icon", "◇")}</div><div class="item-info"><div class="item-name">{item["name"]}</div><div class="item-meta">{item["colour"]} · {item["formality"]}</div></div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)


COLOUR_HEX = {
    "Black": "#17131a",
    "White": "#f8f6f4",
    "Navy": "#172c52",
    "Grey": "#8b8b95",
    "Stone": "#b9a894",
    "Rose": "#d8788d",
    "Indigo": "#3f51a0",
    "Red": "#c0394b",
    "Green": "#3b8062",
    "Yellow": "#e4bd47",
    "Orange": "#dc7c3c",
    "Purple": "#77518f",
    "Blue": "#4b83b7",
}


def colour_harmony_reason(first_colour, second_colour):
    neutral_colours = {"Black", "White", "Grey", "Stone"}
    if first_colour in neutral_colours or second_colour in neutral_colours:
        return "This works because a neutral colour supports almost any hue without competing for attention."
    first_rgb = tuple(int(COLOUR_HEX[first_colour][index:index + 2], 16) / 255 for index in (1, 3, 5))
    second_rgb = tuple(int(COLOUR_HEX[second_colour][index:index + 2], 16) / 255 for index in (1, 3, 5))
    first_hue = colorsys.rgb_to_hsv(*first_rgb)[0] * 360
    second_hue = colorsys.rgb_to_hsv(*second_rgb)[0] * 360
    difference = abs(first_hue - second_hue)
    difference = min(difference, 360 - difference)
    if 145 <= difference <= 215:
        return "These are complementary colours: they sit opposite each other on the colour wheel, creating clear contrast."
    if 20 <= difference <= 70:
        return "These are analogous colours: they sit near each other on the colour wheel, creating a calm, connected look."
    return "These colours create a balanced contrast. Keep one as the anchor and use the other as a smaller accent."


def colour_consultation(first_colour, second_colour):
    neutral_colours = {"Black", "White", "Grey", "Stone"}
    if first_colour in neutral_colours and second_colour in neutral_colours:
        relationship = "Tonal neutral pairing"
        effect = "Quiet, refined and easy to repeat across a wardrobe."
        ratio = "70% anchor · 30% supporting"
        placement = f"Use {first_colour.lower()} for the larger garment and {second_colour.lower()} for texture or accessories."
        note = "Add one texture—wool, denim or leather—so the look has depth without extra colour."
    elif first_colour in neutral_colours or second_colour in neutral_colours:
        relationship = "Neutral-led balance"
        effect = "Polished contrast with a controlled focal point."
        ratio = "70% anchor · 30% supporting"
        placement = f"Let {first_colour.lower()} lead the silhouette; use {second_colour.lower()} as the supporting colour near the face or on an accent piece."
        note = "This is the most versatile formula: keep shoes and metal details restrained so the colour story stays clear."
    else:
        first_rgb = tuple(int(COLOUR_HEX[first_colour][index:index + 2], 16) / 255 for index in (1, 3, 5))
        second_rgb = tuple(int(COLOUR_HEX[second_colour][index:index + 2], 16) / 255 for index in (1, 3, 5))
        first_hue = colorsys.rgb_to_hsv(*first_rgb)[0] * 360
        second_hue = colorsys.rgb_to_hsv(*second_rgb)[0] * 360
        difference = min(abs(first_hue - second_hue), 360 - abs(first_hue - second_hue))
        if 145 <= difference <= 215:
            relationship = "Complementary contrast"
            effect = "High definition and confident visual energy."
            ratio = "60% anchor · 20% supporting · 20% neutral"
            placement = f"Keep {first_colour.lower()} dominant and place {second_colour.lower()} in one deliberate focal area, such as a shirt, knit or bag."
            note = "Break the intensity with a neutral shoe or trouser so the outfit looks edited rather than loud."
        elif 20 <= difference <= 70:
            relationship = "Analogous harmony"
            effect = "Connected, calm and visually cohesive."
            ratio = "60% anchor · 40% supporting"
            placement = f"Use {first_colour.lower()} as the base and layer {second_colour.lower()} through a shirt, overshirt or accessory."
            note = "Vary the fabric texture or brightness slightly to prevent the outfit from looking flat."
        else:
            relationship = "Balanced colour contrast"
            effect = "Distinctive but controlled when one shade clearly leads."
            ratio = "70% anchor · 20% supporting · 10% neutral"
            placement = f"Build the main garment around {first_colour.lower()} and reserve {second_colour.lower()} for a smaller accent."
            note = "Avoid splitting the outfit 50/50; hierarchy is what makes this pairing look intentional."
    return relationship, effect, ratio, placement, note


def colour_lab_page():
    st.markdown('<div class="eyebrow">Make the colour choice intentional</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Colour <span class="hero-gradient">lab.</span></h1><p>Choose two colours and see why they work together before you build the outfit.</p></div>', unsafe_allow_html=True)
    wardrobe_colours = sorted({item.get("colour", "Navy").title() for item in st.session_state["items"]})
    colour_options = [colour for colour in list(dict.fromkeys(wardrobe_colours + list(COLOUR_HEX))) if colour in COLOUR_HEX]
    first_colour, second_colour = st.columns(2)
    first_colour = first_colour.selectbox("Anchor colour", colour_options, index=colour_options.index("Navy") if "Navy" in colour_options else 0)
    second_colour = second_colour.selectbox("Supporting colour", colour_options, index=colour_options.index("Stone") if "Stone" in colour_options else min(1, len(colour_options) - 1))
    first_hex = COLOUR_HEX[first_colour]
    second_hex = COLOUR_HEX[second_colour]
    st.markdown(f'<div class="colour-pair"><div class="colour-swatch" style="background:{first_hex}"><span>{first_colour}</span></div><div class="colour-plus">＋</div><div class="colour-swatch" style="background:{second_hex}"><span>{second_colour}</span></div></div>', unsafe_allow_html=True)
    relationship, effect, ratio, placement, note = colour_consultation(first_colour, second_colour)
    st.markdown(
        f'<div class="colour-consultation"><div class="consultation-label">Personal colour consultation</div>'
        f'<div class="consultation-title">{first_colour} + {second_colour} · {relationship}</div>'
        f'<div class="consultation-grid">'
        f'<div class="consultation-item"><b>Visual effect</b><span>{effect}</span></div>'
        f'<div class="consultation-item"><b>Recommended balance</b><span>{ratio}</span></div>'
        f'<div class="consultation-item"><b>How to wear it</b><span>{placement}</span></div>'
        f'<div class="consultation-item"><b>Professional note</b><span>{note}</span></div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Quick rules")
    rule_a, rule_b, rule_c = st.columns(3)
    rule_a.markdown('<div class="stat-card"><b>Complementary</b><br><span class="small-note">Opposite hues · confident contrast</span></div>', unsafe_allow_html=True)
    rule_b.markdown('<div class="stat-card"><b>Analogous</b><br><span class="small-note">Neighbouring hues · calm cohesion</span></div>', unsafe_allow_html=True)
    rule_c.markdown('<div class="stat-card"><b>Neutral anchor</b><br><span class="small-note">Black, white, grey or stone · easy balance</span></div>', unsafe_allow_html=True)


def style_planner_page():
    user_id = st.session_state.auth_user["id"]
    st.markdown('<div class="eyebrow">Plan the look before the moment</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Style <span class="hero-gradient">planner.</span></h1><p>Weather, occasion and wardrobe availability in one clear place.</p></div>', unsafe_allow_html=True)
    control_a, control_b = st.columns(2)
    weather = control_a.selectbox("Today’s weather", ["Sunny / warm", "Rainy", "Cold", "Mild", "Windy"])
    occasion = control_b.selectbox("What are you dressing for?", OCCASIONS)
    weather_hint = {"Sunny / warm": "Choose breathable layers and lighter colours.", "Rainy": "Keep the outer layer practical and shoes easy to clean.", "Cold": "Build a warm base with an outer layer.", "Mild": "Use one light layer for flexibility.", "Windy": "Choose a secure outer layer and closed shoes."}[weather]
    st.markdown(f'<div class="tip"><b>{weather}</b><br>{weather_hint}</div>', unsafe_allow_html=True)
    items = st.session_state["items"]
    available = [item for item in items if item.get("availability", "Clean") == "Clean"]
    if occasion in ["Interview", "Presentation", "Family function"]:
        preferred = [item for item in available if item.get("formality") == "Formal"]
        available = preferred + [item for item in available if item not in preferred]
    if weather in ["Cold", "Windy", "Rainy"]:
        layers = [item for item in available if item.get("category") == "Outerwear"]
        available = layers + [item for item in available if item not in layers]
    recommendation = available[:3]
    if recommendation:
        st.markdown("### Recommended look")
        look_cols = st.columns(len(recommendation))
        for column, item in zip(look_cols, recommendation):
            with column:
                st.markdown(f'<div class="item-card"><div class="item-art">{item.get("icon", "◇")}</div><div class="item-info"><div class="item-name">{item["name"]}</div><div class="item-meta">{item["category"]} · {item["colour"]} · {item.get("formality", "Casual")}</div></div></div>', unsafe_allow_html=True)
        item_names = [item["name"] for item in recommendation]
        outfit_key = "|".join(item_names)
        action_a, action_b = st.columns(2)
        if action_a.button("Mark as worn", type="primary", use_container_width=True):
            add_outfit_history(user_id, occasion, weather, item_names)
            st.success("Added to outfit history.")
        with action_b:
            rating = st.slider("Rate this look", 1, 5, 4, key="planner_rating")
            notes = st.text_input("Rating note", placeholder="What worked?", key="planner_rating_note")
            if st.button("Save rating", use_container_width=True):
                save_outfit_rating(user_id, outfit_key, rating, notes)
                st.success("Your rating is saved.")
    else:
        st.warning("No clean items are available. Update an item’s availability below first.")

    st.markdown("### Wardrobe gap analysis")
    categories = {item.get("category") for item in items}
    required = {"Interview": ["Tops", "Bottoms", "Shoes"], "Presentation": ["Tops", "Bottoms", "Shoes"], "Party": ["Tops", "Bottoms"], "Family function": ["Tops", "Bottoms"], "College": ["Tops", "Bottoms"], "Casual outing": ["Tops", "Bottoms"]}[occasion]
    missing = [category for category in required if category not in categories]
    if missing:
        st.info("Consider adding: " + ", ".join(missing))
    else:
        st.success("Your wardrobe covers the key categories for this occasion.")

    with st.expander("Laundry and availability", expanded=False):
        with st.form("availability_form"):
            status_values = {}
            for index, item in enumerate(items):
                current_status = item.get("availability", "Clean")
                status_values[index] = st.selectbox(item["name"], ["Clean", "Laundry", "Unavailable"], index=["Clean", "Laundry", "Unavailable"].index(current_status) if current_status in ["Clean", "Laundry", "Unavailable"] else 0, key=f"status_{item.get('id', index)}")
            if st.form_submit_button("Save availability", type="primary"):
                for index, item in enumerate(items):
                    item["availability"] = status_values[index]
                    if item.get("id"):
                        update_item_availability(item["id"], user_id, status_values[index])
                st.success("Availability updated.")

    st.markdown("### Occasion planner")
    with st.form("planner_event_form"):
        event_title = st.text_input("Event name", placeholder="e.g. Friday presentation")
        event_date = st.date_input("Event date", value=date.today())
        event_occasion = st.selectbox("Event type", OCCASIONS, key="event_occasion")
        if st.form_submit_button("Add event", type="primary"):
            if event_title.strip():
                add_planner_event(user_id, event_title.strip(), event_date.isoformat(), event_occasion)
                st.success("Event added to your planner.")
            else:
                st.error("Add an event name first.")
    events = get_planner_events(user_id)
    if events:
        for event in events:
            st.markdown(f'<div class="card"><b>{event["title"]}</b><br><span class="small-note">{event["event_date"]} · {event["occasion"]}</span></div><br>', unsafe_allow_html=True)

    st.markdown("### Outfit history")
    history = get_outfit_history(user_id)
    if history:
        for entry in history:
            st.markdown(f'<div class="card"><b>{entry["occasion"]}</b> · {entry["weather"]}<br><span class="small-note">{entry["item_names"]} · {entry["created_at"]}</span></div><br>', unsafe_allow_html=True)
    else:
        st.caption("Your worn outfits will appear here after you mark a look as worn.")


def saved_page():
    st.markdown('<div class="eyebrow">Your considered combinations</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Saved <span class="hero-gradient">looks.</span></h1><p>Keep the outfits that work, close at hand.</p></div>', unsafe_allow_html=True)
    if not st.session_state.saved:
        st.markdown('<div class="card"><h3>Your best looks are still ahead.</h3><p>When you find a combination you love in Stylist Chat, save it here for an easy repeat.</p></div>', unsafe_allow_html=True)
    else:
        for look in st.session_state.saved:
            st.markdown(f'<div class="card"><div class="eyebrow">{look["occasion"]}</div><h3>{look["title"]}</h3><p>{look["description"]}</p></div><br>', unsafe_allow_html=True)


def about_page():
    st.markdown('<div class="eyebrow">A calmer way to get dressed</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Style should feel<br><span class="hero-gradient">like clarity.</span></h1><p>Mirror is an AI personal style studio for making more from the wardrobe you already have.</p></div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        st.markdown('<div class="card"><h3>What Mirror does</h3><p>It answers styling questions from curated notes, uses your saved wardrobe for recommendations, and keeps the final choice yours.</p><h3>What it does not do</h3><p>No body judgements. No shopping pressure. No personal data in this demo. Just useful outfit thinking.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="card"><h3>Privacy, plainly</h3><p>This demo uses sample profiles and flat-lay wardrobe data. Uploads should never contain faces or real personal information.</p><div class="tip"><b>Built for the workshop.</b><br>Project Mirror · Abhishek · Madhu · Girish · Khaja</div></div>', unsafe_allow_html=True)


def auth_page():
    st.markdown('<div class="brand"><div class="brand-mark">✦</div><div class="brand-name">mirror</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Your personal style studio</div><h1>Get dressed<br><span class="hero-gradient">with clarity.</span></h1><p class="auth-copy">Save your wardrobe, capture pieces from camera or gallery, and build a digital style identity that feels like you.</p>', unsafe_allow_html=True)
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="Your password")
            if st.form_submit_button("Enter Mirror", type="primary", use_container_width=True):
                user = authenticate_user(email, password)
                if user:
                    st.session_state.auth_user = user
                    st.session_state["items"] = list(DEMO_ITEMS)
                    st.session_state.page = "Stylist Chat"
                    st.rerun()
                else:
                    st.error("We couldn't match those details. Try again or create an account.")
    with signup_tab:
        with st.form("signup_form"):
            display_name = st.text_input("Your name", placeholder="Aarav Mehta")
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Create password", type="password", placeholder="At least 6 characters")
            if st.form_submit_button("Create my studio", type="primary", use_container_width=True):
                if not display_name.strip() or not email.strip() or len(password) < 6:
                    st.error("Add your name, a valid email, and a password with at least 6 characters.")
                else:
                    user_id = create_user(email, display_name, password)
                    if user_id:
                        st.session_state.auth_user = authenticate_user(email, password)
                        st.session_state["items"] = list(DEMO_ITEMS)
                        st.session_state.page = "Stylist Chat"
                        st.rerun()
                    else:
                        st.error("That email already has a Mirror account.")
def avatar_page():
    user = st.session_state.auth_user
    st.markdown('<div class="eyebrow">Your digital style identity</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>My <span class="hero-gradient">360° avatar.</span></h1><p>Build a multi-angle digital reference and tell Mirror your fit preferences so outfit suggestions are personal without guessing from a photo.</p></div>', unsafe_allow_html=True)
    profile = get_style_profile(user["id"])
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        views = get_avatar_views(user["id"])
        saved_video = get_avatar_video(user["id"])
        if saved_video:
            st.video(saved_video["video_bytes"])
            st.caption("Saved 360° avatar video")
        if views:
            view_names = [name for name in ["front", "back", "left", "right"] if name in views]
            selected_view = st.selectbox("Avatar angle", view_names, label_visibility="collapsed")
            st.image(views[selected_view]["image_bytes"], caption=f"{selected_view.title()} view", width=300)
        else:
            initials = "".join(part[0] for part in user["display_name"].split()[:2]).upper()
            st.markdown(f'<div class="avatar-placeholder">{initials}</div>', unsafe_allow_html=True)
        st.markdown('<div class="tip"><b>360° setup</b><br>Add front, back, left and right views for a fuller digital reference. Images stay local in the project database.</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="card"><div class="eyebrow">Create your avatar</div><h3>Add 360° views</h3><p>Upload each angle from your gallery. Use the camera capture in the wardrobe page when you want to take a fresh photo.</p>', unsafe_allow_html=True)
        view_cols = st.columns(2)
        uploads = {}
        for index, view_name in enumerate(["front", "back", "left", "right"]):
            uploads[view_name] = view_cols[index % 2].file_uploader(f"{view_name.title()} view", type=["jpg", "jpeg", "png"], key=f"avatar_{view_name}")
        scan_image = next((image for image in uploads.values() if image), None)
        if scan_image and st.button("✦ Run AI colour scan", use_container_width=True):
            st.session_state["ai_palette_suggestion"] = suggest_palette_from_image(scan_image)
        if st.session_state.get("ai_palette_suggestion"):
            st.success(f"AI colour suggestion: {st.session_state['ai_palette_suggestion']}. You can edit it below.")
        if st.button("Save 360° avatar", type="primary", use_container_width=True):
            for view_name, image in uploads.items():
                if image:
                    save_avatar_view(user["id"], view_name, image.getvalue(), image.type)
                    if view_name == "front":
                        save_avatar(user["id"], image.getvalue(), image.type)
            st.success("Your multi-angle digital avatar is ready.")
            st.rerun()
        video_upload = st.file_uploader("Or upload a 360° turn video", type=["mp4", "mov", "webm"], key="avatar_video")
        if video_upload:
            st.video(video_upload)
            if st.button("Save 360° video", use_container_width=True):
                save_avatar_video(user["id"], video_upload.getvalue(), video_upload.type)
                st.success("Your 360° avatar video is saved.")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("### Style profile for better suggestions")
    st.caption("Mirror does not estimate your body size, measurements, or physical traits from photos. Enter only what you want used for outfit planning.")
    with st.form("style_profile"):
        col_a, col_b = st.columns(2)
        palette_options = ["Neutral and earthy", "Cool and high-contrast", "Warm and bright", "Soft and muted", "Black, white and minimal"]
        selected_palette = st.session_state.get("ai_palette_suggestion", profile["colour_palette"])
        colour_palette = col_a.selectbox("Colour palette", palette_options, index=palette_options.index(selected_palette) if selected_palette in palette_options else 0)
        usual_size = col_b.selectbox("Usual clothing size", ["Prefer not to say", "XS", "S", "M", "L", "XL", "XXL"], index=["Prefer not to say", "XS", "S", "M", "L", "XL", "XXL"].index(profile["usual_size"]) if profile["usual_size"] in ["Prefer not to say", "XS", "S", "M", "L", "XL", "XXL"] else 0)
        col_c, col_d = st.columns(2)
        height_cm = col_c.number_input("Height in cm (optional)", min_value=0, max_value=250, value=int(profile["height_cm"] or 0), step=1)
        fit_preference = col_d.selectbox("Preferred fit", ["Comfortable", "Relaxed", "Regular", "Tailored", "Oversized"], index=["Comfortable", "Relaxed", "Regular", "Tailored", "Oversized"].index(profile["fit_preference"]) if profile["fit_preference"] in ["Comfortable", "Relaxed", "Regular", "Tailored", "Oversized"] else 0)
        style_notes = st.text_input("Style notes for Mirror", value=profile["style_notes"], placeholder="e.g. I like clean layers and minimal logos")
        if st.form_submit_button("Save style profile", type="primary", use_container_width=True):
            save_style_profile(user["id"], {"colour_palette": colour_palette, "usual_size": usual_size, "height_cm": height_cm or None, "fit_preference": fit_preference, "style_notes": style_notes})
            st.session_state.pop("ai_palette_suggestion", None)
            st.success("Your style profile is saved. Future suggestions will use it.")


inject_styles()
setup_state()
if not st.session_state.auth_user:
    auth_page()
else:
    sidebar()
    if st.session_state.page == "Stylist Chat":
        chat_page()
    elif st.session_state.page == "Add Item":
        add_item_page()
    elif st.session_state.page == "My Wardrobe":
        wardrobe_page()
    elif st.session_state.page == "Style Planner":
        style_planner_page()
    elif st.session_state.page == "Colour Lab":
        colour_lab_page()
    elif st.session_state.page == "My Avatar":
        avatar_page()
    elif st.session_state.page == "Saved Outfits":
        saved_page()
    else:
        about_page()

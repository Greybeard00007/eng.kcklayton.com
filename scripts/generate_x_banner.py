#!/usr/bin/env python3
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_banner():
    width = 1500
    height = 500
    
    # 1. Base dark image
    img = Image.new("RGBA", (width, height), (7, 9, 14, 255))
    draw = ImageDraw.Draw(img)

    # 2. Draw subtle tech grid on the right & top
    grid_color = (18, 30, 49, 120)
    step = 40
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=grid_color, width=1)

    # 3. Ambient glow on top-right (cyan/blue) and center-left
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse([850, -100, 1550, 450], fill=(6, 182, 212, 35))
    glow_draw.ellipse([1100, 100, 1600, 600], fill=(59, 130, 246, 25))
    glow_draw.ellipse([50, -100, 550, 300], fill=(14, 165, 233, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    # Load system fonts
    font_bold = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    font_regular = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
    font_mono = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"

    f_title = ImageFont.truetype(font_bold, 56)
    f_subtitle = ImageFont.truetype(font_bold, 22)
    f_pill = ImageFont.truetype(font_mono, 13)
    f_body = ImageFont.truetype(font_regular, 18)
    f_body_bold = ImageFont.truetype(font_bold, 18)
    f_card_title = ImageFont.truetype(font_mono, 14)
    f_card_sub = ImageFont.truetype(font_regular, 14)
    f_url = ImageFont.truetype(font_mono, 16)

    # LEFT SECTION
    # Tag Pill
    pill_text = "DETERMINISTIC ENERGY AI · RIG-EDGE ARCHITECTURE"
    pill_bbox = draw.textbbox((80, 55), pill_text, font=f_pill)
    draw.rounded_rectangle([pill_bbox[0]-12, pill_bbox[1]-6, pill_bbox[2]+12, pill_bbox[3]+6], radius=8, fill=(8, 47, 73, 220), outline=(6, 182, 212, 200), width=1)
    draw.text((80, 55), pill_text, fill=(56, 189, 248), font=f_pill)

    # Name Title
    draw.text((80, 95), "KIRK KEEL", fill=(255, 255, 255), font=f_title)

    # Subtitle
    draw.text((80, 170), "Energy AI Architect  |  Principal Well Operations Engineer", fill=(148, 163, 184), font=f_subtitle)

    # Bullet Points (shifted down slightly to stay above avatar overlap)
    bullets = [
        ("• 25+ Years in Drilling, Completions & Well Control (CWI)", (203, 213, 225)),
        ("• Real-Time WITSML Rig Telemetry & Air-Gapped Local SLMs", (56, 189, 248)),
        ("• Certified Model Context Protocol (MCP) Deterministic Physics", (52, 211, 153)),
        ("• IADC WellSharp · API RP 53 · 2,731+ Automated Tests", (192, 132, 252))
    ]

    y_pos = 225
    for b_text, color in bullets:
        draw.text((80, y_pos), b_text, fill=color, font=f_body_bold)
        y_pos += 34

    # RIGHT SECTION - 4 Dataflow Pipeline Cards
    pipeline_cards = [
        ("01. INGESTION", "WITSML 1-Sec Telemetry", "High-frequency MWD/PWD sensors", (6, 182, 212)),
        ("02. RIG-EDGE TRIAGE", "Local Ollama SLM Sidecar", "Sub-second kick & anomaly detection", (16, 185, 129)),
        ("03. MCP PHYSICS", "Certified Math Engines", "Deterministic IADC WellSharp rules", (168, 85, 247)),
        ("04. RIG HMI", "Cyberbase Choke Console", "Live driller guidance & RTOC sync", (245, 158, 11))
    ]

    card_x = 800
    card_w = 640
    card_h = 70
    start_y = 55
    spacing = 80

    for i, (tag, title, desc, accent) in enumerate(pipeline_cards):
        cy = start_y + (i * spacing)
        # Background card
        draw.rounded_rectangle([card_x, cy, card_x + card_w, cy + card_h], radius=12, fill=(13, 20, 33, 230), outline=(30, 41, 59, 255), width=1)
        # Left accent stripe
        draw.rounded_rectangle([card_x, cy, card_x + 6, cy + card_h], radius=3, fill=accent)
        # Card tag
        draw.text((card_x + 20, cy + 12), tag, fill=accent, font=f_card_title)
        # Card title
        draw.text((card_x + 190, cy + 12), title, fill=(248, 250, 252), font=f_body_bold)
        # Card desc
        draw.text((card_x + 20, cy + 38), desc, fill=(148, 163, 184), font=f_card_sub)

        # Connector arrow to next card
        if i < 3:
            arrow_x = card_x + card_w - 40
            draw.text((arrow_x, cy + 42), "↓", fill=(100, 116, 139), font=f_body_bold)

    # Bottom Branding Bar (Center-Right)
    brand_box = [800, 395, 1440, 455]
    draw.rounded_rectangle(brand_box, radius=12, fill=(15, 23, 42, 240), outline=(6, 182, 212, 160), width=1)
    
    brand_text_1 = "🌐 eng.kcklayton.com"
    brand_text_2 = "🛠️ github.com/Greybeard00007"
    brand_text_3 = "🧪 3 Live Simulators"
    
    draw.text((825, 413), brand_text_1, fill=(56, 189, 248), font=f_url)
    draw.text((1065, 413), brand_text_2, fill=(241, 245, 249), font=f_url)
    draw.text((1355, 413), brand_text_3, fill=(52, 211, 153), font=f_url)

    # Convert to RGB and save
    final_img = img.convert("RGB")
    output_path = "/home/kirk/x_header_banner_1500x500.png"
    final_img.save(output_path, "PNG", quality=95)
    print(f"✓ Banner generated successfully: {output_path} ({width}x{height})")

if __name__ == "__main__":
    create_banner()

# Mozno Wealth — Post-Production Video Editing Blueprint
**Topic:** Budget 2026 STT Hike & F&O Impact (Short-Form Vertical)
**Target Canvas:** 1080x1920 (9:16 Vertical, 30 fps)

---

## 1. Global Visual Canvas & Safe Zones (Failsafe Layout)

To prevent platform UI elements (TikTok, Instagram Reels, YouTube Shorts) from clipping the speaker or visual assets, all raw 16:9 horizontal footage must be rendered using the following dual-layer canvas stack:

```
+-------------------------------------------------------+  0px
| [TOP SAFE ZONE - 250px]                               |
| (No vital text or UI elements)                         |
+-------------------------------------------------------+  250px
|                                                       |
|                                                       |
|   1. BACKGROUND LAYER (1080x1920 Canvas)              |
|      - Raw 16:9 footage stretched & center-cropped    |
|      - FFmpeg filter: boxblur=20:20                    |
|      - Dark Tint Overlay: #0D0D0D at 65% opacity      |
|                                                       |
|   2. FOREGROUND LAYER (1080x608 Window)               |
|      - Centered vertically at y=656                   |
|      - Uncropped raw 16:9 footage scaled down         |
|      - Stroke: 2px solid #161616                      |
|                                                       |
|                                                       |
+-------------------------------------------------------+  1264px
|                                                       |
| [BOTTOM SAFE ZONE - 350px]                            |
| (No vital text, reserved for Subtitles & Disclaimers) |
+-------------------------------------------------------+  1570px
| [PERMANENT COMPLIANCE FOOTER - 100px]                 |
+-------------------------------------------------------+  1920px
```

### Color Palette (60-30-10 Rule)
*   **Dominant Base (60%):** Deep Charcoal (`#0D0D0D`) dark-tinted canvas background.
*   **Structural Surface (30%):** Sleek Dark Gradients (`#161616` to `#0B2428` 90% opacity) for UI cards and table overlays.
*   **Accent Brand Identity (10%):** Champagne Gold (`#C5A059`) for key metrics, borders, and subtitle highlights. Secondary Accents: Jade Green (`#009677`) for growth numbers.

---

## 2. Static & Dynamic Brand Overlays

| Asset | Placement Coordinates | Style Specifications | Timeline Behavior |
| :--- | :--- | :--- | :--- |
| **Mozno Shield Watermark** | Top-Right: `x=940, y=100` | Hexagonal logo vector, width: `80px`, Height: `92px`, **exactly 8% opacity** | Permanent (0:00 - 0:58) |
| **Social Handle Overlay** | Bottom-Left: `x=60, y=1810` | Text: `@financewithmozno`, **60% opacity**, Off-White (`#F5F0E8`), Font: `Poppins SemiBold`, `24px` | Permanent (0:00 - 0:58) |
| **SEBI Registered Badge** | Bottom-Center: `x=340, y=1680` | Gradient Card (`#0B2428` with `#C5A059` border), Text: "SEBI Registered Investment Advisor", `22px` | Fade-in: Frame 90 (0:03). Fade-out: Frame 240 (0:08) |
| **SEBI Legal Disclaimer** | Absolute Bottom: `x=0, y=1870` | Text: *"Investment in securities market are subject to market risks. Read all scheme related documents carefully before investing."* Font: `Poppins Regular`, `24px`, Color: `#CCCCCC`, Width: `1080px`, Center-aligned, 2-line wrap. | Permanent (0:00 - 0:58), Burnt-in |

---

## 3. Subtitle Rendering & Styling Engine (ASS Format)

Subtitles must be rendered inside the vertical canvas area directly below the foreground video window to maximize readability and retain viewer focus.

```ini
[Script Info]
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, Strikeout, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Poppins,46,&H00F5F0E8,&H00C5A059,&H00000000,&H900D0D0D,-1,0,0,0,100,100,0,0,1,3,0,2,80,80,480,1
```

### Formatting Implementation Rules:
*   **Max Words Per Frame:** 3 to 5 words.
*   **Base Text Color:** Off-White (`#F5F0E8` / `&H00F5F0E8`).
*   **Keyword Highlight Color:** Champagne Gold (`#C5A059` / `&H00C5A059`) dynamically applied to active numbers, verbs, or high-impact words.
*   **Behind-Text Capsule:** ASS Style `BorderStyle=1` with background translucency (`&H900D0D0D`) creating a sleek, rounded translucent black pill capsule around active text frames. No hard rectangular solid boxes.

---

## 4. Frame-Accurate Post-Production Timeline (30 fps)

| Frame Range | Timecode | Spoken Dialog | Screen Layout & GFX | Camera Scale Action | Audio & SFX Cues |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **F 0 - 90** | 0:00 - 0:03 | "Trading se paisa banana ab bhool jao!" | **Overlay:** Red warning border stroke (6px, `#E63946`) flashes on the edges of the active 16:9 frame. Subtitles centered at `y=1400`. | **0:00:** 1.0x (Normal Centered Frame)<br>**0:01.5:** Dynamic push-zoom to **1.15x** crop of foreground speaker. | **0:00:** Cinematic **WHOOSH** transition.<br>**0:01.5:** Sharp vinyl scratch sound effect. |
| **F 90 - 240** | 0:03 - 0:08 | "Welcome to Finance with Mozno, mein hoon Harshal Jain, aapka personal CFO." | **Overlay:** SEBI Registered badge slides up from the bottom edge to `y=1680`. Subtitles transition below the badge. | **0:03:** Instant jump-cut back to **1.0x** (Centered Frame). | **0:03:** Clean mechanical **camera shutter** sound. Background lofi hip-hop beat enters at `-18dB`. |
| **F 240 - 360** | 0:08 - 0:12 | "Budget 2026 mein STT yaani Securities Transaction Tax ko phir se badha diya hai." | **Overlay:** Subtle glowing red up-arrow graphic fades in behind the speaker's shoulder, pointing upwards. | **0:08:** Jump-cut to **1.15x** camera scale. | **0:08:** Soft digital typing texture background SFX starts. |
| **F 360 - 510** | 0:12 - 0:17 | "Futures par tax seedha 150% badh gaya hai, aur options par 50%!" | **GFX Overlay:** High-contrast Dark Card (`#161616`, opacity 90%, `#C5A059` border) slides in from the right covering the right 40% of the horizontal window. Displays: **FUTURES STT: +150%** in Gold. | **0:12:** Jump-cut to **1.0x** camera scale (shifted slightly to the left `x=-120` to make room for card). | **0:12:** Heavy mechanical slide/whoosh. |
| **F 510 - 630** | 0:17 - 0:21 | "Lekin actual trick yahan hai—" | **GFX Overlay:** Card updates with entry 2: **OPTIONS STT: +50%**. Left-side red highlight ring pulses on Harshal's face. | **0:17:** Smooth scale transition to **1.10x** focusing on Harshal's expression. | **0:17:** Single high-pitched digital chime. |
| **F 630 - 780** | 0:21 - 0:26 | "humein bola gaya ki yeh retail option trading ko rokne ke liye hai." | **GFX Overlay:** Slide-out right side card. Text: "Retail Cooldown?" in white Poppins medium floats next to speaker with a yellow warning icon. | **0:21:** Jump-cut to **1.0x** centered frame. | **0:21:** Slide out swoosh. |
| **F 780 - 1050**| 0:26 - 0:35 | "Par options se zyada tax futures par kyun lagaya? Futures toh log hedging ke liye use karte hain!" | **Overlay:** "HEDGING vs SPECULATION" split-screen graphic overlays on the blurred background space (top and bottom thirds of vertical canvas). | **0:26:** Jump-cut to **1.20x** dramatic zoom-in. | **0:26:** Deep synthetic sub-bass pulse. |
| **F 1050-1230**| 0:35 - 0:41 | "Iska matlab, jo safe Arbitrage Mutual Funds ya Balanced Advantage Funds aapne liye hain," | **GFX Table Overlay:** Full clinical data grid (from Section 5) slides up from the bottom-third area over the blurred background, partially overlapping the lower edge of the active video window. | **0:35:** Jump-cut to **1.0x** centered frame to maintain baseline alignment for table reading. | **0:35:** Multi-layered slide-in SFX. |
| **F 1230-1305**| 0:41 - 0:43.5| "unka returns 20 se 45 basis points tak gir jayega!" | **GFX Overlay:** Table highlights the row **"Arbitrage Mutual Funds: 25 - 45 bps drag"** with a glowing gold bounding box (`#C5A059`). | **0:41:** Camera scale punch-in to **1.15x**. | **0:41:** Warning buzzer sound effect. |
| **F 1305-1350**| 0:43.5-0:45 | *[MUSIC DROP] [DRAMATIC PAUSE] (Silence)* | **GFX Overlay:** All visual elements, tables, cards, and subtitles vanish. Only Harshal on screen, motionless, staring directly into the lens with a serious, deadpan expression. | **0:43.5:** Sudden jump-cut to **1.30x** extreme close-up of Harshal. | **0:43.5:** Background music completely stops instantly. Absolute silence. |
| **F 1350-1500**| 0:45 - 0:50 | "Yeh transaction tax chupke se aapke returns ko compound hone se rok raha hai." | **Overlay:** Lofi-style compounding graph overlay with a red downward-curving arrow sliding down across the vertical canvas space. | **0:45:** Jump-cut back to **1.0x** scale. | **0:45:** Soft background music resumes at lower volume. Low-frequency metal coin drop sound effect. |
| **F 1500-1620**| 0:50 - 0:54 | "Kya aapko lagta hai tax badhana sahi tarika hai? Comments mein batao!" | **GFX Overlay:** Large simulated Instagram/YouTube comment bubble pops up next to Harshal's hand. Text inside: "Is STT Hike Justified? Yes / No". | **0:50:** Jump-cut to **1.15x** scale. | **0:50:** Organic bubble pop sound effect. |
| **F 1620-1740**| 0:54 - 0:58 | "See you in the next one! Tada!" | **GFX Overlay:** Elegant, high-end outro card scales up. Center features: Mozno Wealth Shield (Full Color), "Your Personal CFO" tagline in Playfair Display. Harshal performs hand wave gesture pointing downwards. | **0:54:** Camera zooms out to **0.9x** within the frame as the background outro elements scale to dominance. | **0:57:** High-velocity swoosh transition to prepare for the seamless video loop back to frame 0. |

---

## 5. Advanced Motion Graphics Specifications

The vector table must be rendered using institutional-grade clinical styling. Avoid cartoonish colors or low-contrast templates.

### Category Drag & Sensitivity Table Asset (F 1050 - F 1230)

```
+------------------------------------------------------------------------+
|   STT IMPACT ANALYSIS (BASIS POINTS DRAG)                              |  <- Header: Playfair Display Bold (#C5A059)
+-------------------------------------------------------+----------------+
|  CATEGORY                                             |  IMPACT RANGE  |  <- Subheads: Poppins Medium (#F5F0E8)
+-------------------------------------------------------+----------------+
|  Arbitrage Mutual Funds                               |  25 - 45 bps   |  <- Row 1: Highlit with Gold Border
|  Long-Short AIFs (Cat III)                            |  30 - 60 bps   |
|  Balanced Advantage (BAF)                             |  10 - 20 bps   |  <- Row 3: Highlighted with Gold Border
|  Equity Savings Funds                                 |  8 - 15 bps    |
+-------------------------------------------------------+----------------+
```

*   **Table Base Card:** Solid Hex `#161616` with `85%` opacity. Border: `2px` solid `#0B2428`.
*   **Grid Divider Lines:** Fine lines (`1px`), color Hex `#333333`.
*   **Highlighted Rows (Arbitrage & BAF):** A glowing rectangular frame of Hex `#C5A059` must overlay these lines sequentially as the audio dictates the names.
*   **Table Fonts:** Header text in `Playfair Display`, metric values and category names in `Poppins SemiBold`. Ensure all text contrasts strictly against `#161616`.
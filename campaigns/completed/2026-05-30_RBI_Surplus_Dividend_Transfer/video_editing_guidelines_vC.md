# VIDEO EDITING GUIDELINES — RBI Surplus Dividend Transfer & G-Sec Yield Play
**Project:** Mozno Wealth Short-Form Video
**Format:** 9:16 Vertical | 1080x1920 | 30fps
**Target Duration:** 50–60 seconds
**Raw Input:** `D:\Antigravity Agent\Social Media Manager V2\assets\video\raw_video.mp4`
**Final Output:** `/assets/video/final_export.mp4`

---

## SECTION A: PRE-PROCESSING INSTRUCTIONS
(Based on VideoAnalyst findings)
- [x] **Color Code / Codec Transcoding:** Input raw video is H.265 (HEVC). Transcode input to standard **H.264 (AVC)** with `yuv420p` pixel format to ensure full browser playback compatibility.
- [x] **Audio Cleanup:** Main voice track peak is -8.5dB (well within safe -12dB to -6dB parameters). Noise floor is clean (-65dB). Apply a subtle vocal compressor and match stereo AAC at 192kbps / 48kHz.
- [x] **Crop/Pad:** Do not crop the physical horizontal 4K boundaries to avoid losing presenter hand gestures or framing. Apply a **sidebars-blurred vertical layout**:
  - Background scaled to fill the vertical frame (`1080x1920`) with a heavy `boxblur=20:20`.
  - Foreground uncropped landscape frame scaled to `1080x608` and centered vertically (`y=656`).
- [ ] **Stabilization:** OnePlus 13 tripod capture is perfectly stable; no dynamic stabilization filter is required.

---

## SECTION B: MASTER TIMELINE (Frame-Accurate)

### BEAT 1: HOOK (0:00–0:03.7)
**Source Footage:** `raw_video.mp4` [0.04s - 3.73s]
**Visual Instructions:**
- [Frame 0-112] Open with Harshal looking directly at camera in center 16:9 box. Apply subtle foreground zoom-in from 100% to 105% over 3.7s.
- [Frame 0-5] Flash Champagne Gold #C5A059 color wipe across screen (166ms) as hook statement begins. <!-- OPTIMIZED per ViralityReviewer: Shorter color wipe for instant retention -->
- [Frame 5-112] Text pop-in: **₹2.87 Lakh Cr!** — Playfair Display Bold, Gold (#C5A059), center frame, pop-in animation. <!-- OPTIMIZED per ViralityReviewer: Gold text pop timing accelerated to Frame 5 (166ms) to eliminate static intro lag -->

**Audio Instructions:**
- [Frame 0] Bass drop SFX (-6dB peak)
- [Frame 0-112] Background music silent/delayed (absolute silence to optimize algorithm retention)
- Voice: Harshal speaks: *"Do point aath saat lakh crore rupaye!"*

**B-Roll:** None. Talking head only for immediate personal hook connection.

**Compliance:** None needed yet.

---

### BEAT 2: STAKE (0:03.7–0:09.2)
**Source Footage:** `raw_video.mp4` [3.73s - 9.20s]
**Visual Instructions:**
- [Frame 112-276] Scale to 1.0x sharp foreground. Mozno Shield logo watermark fades in at top-right (8% opacity). `@financewithmozno` handle slides up bottom-left. <!-- FIXED per Verifier: Handle positioned bottom-left at 60% opacity -->
- [Frame 120-276] Text typewriter overlay sequence in lower third:
  - 0:04.0 — "Welcome to Mozno Wealth" (Poppins Medium, Off-White #F5F0E8, pop-in)
  - 0:06.3 — "Main hoon Harshal Jain, aapka personal CFO" (Poppins Regular, Off-White, typewriter fade)

**Audio Instructions:**
- [Frame 112] Premium ambient low-tempo background music track enters at standard -18dB volume (gently building professional tone).
- [Frame 150] Alert/ding SFX for personal CFO watermark slide.

**B-Roll:** None. Talking head to consolidate presenter authority.

**Compliance:**
- [Frame 120-150] Fade in 'SEBI Registered Investment Advisor' badge at bottom-center bar (Poppins, 24px, Off-White on semi-transparent black bar) <!-- FIXED per Verifier: SEBI Registered Investment Advisor badge mapped to Frame 120-150 -->
- SEBI registration compliance watermark is active under the social handle.

---

### BEAT 3: INSIGHT (0:09.2–0:38.0)
**Source Footage:** `raw_video.mp4` [9.20s - 38.00s]
**Visual Instructions:**
- [Frame 276-1140] Every 2.5 seconds, inject fast crop zoom interrupts (1.0x to 1.15x close-up) and micro-whoosh SFX cues <!-- OPTIMIZED per ViralityReviewer: Variant C Fast Paced Zoom - Zoom every 2.5s -->:
  - 0:09.2 — Scale-zoom 1.15x close-up (`scale=1242:699,crop=1080:608:81:45`).
  - 0:10.1 — Infographic slides in showing **Fiscal Deficit** dropping (Green downward arrow).
  - 0:15.1 — Scale-zoom 1.0x. Infographic switches to **Bond Yields** stuck (Red upward arrow).
  - 0:21.2 — Scale-zoom 1.15x close-up. Red B-roll overlay of global geopolitical clashes and oil barrels.
  - 0:28.0 — Scale-zoom 1.0x. Gold text pop with high-virality highlights: "Saat Percent!"
  - 0:34.6 — Scale-zoom 1.15x close-up. Infographic displays a G-Sec Bond Ladder (1Y, 3Y, 5Y) with sequential column raise-up animations (1Y at 0:34.6, 3Y at 0:35.5, 5Y at 0:36.5) matching Harshal's vocal count. <!-- OPTIMIZED per ViralityReviewer: Dynamic G-Sec column animation to hold late-retention interest -->
- Read-along captions: Burned in using ASS pill layoutcentered at bottom third. Text presents exactly 3 to 5 words in Off-White (`#F5F0E8`) with Champagne Gold (`#C5A059`) highlights on keywords (*deficit, yields, calculation, lottery*).

**Audio Instructions:**
- [Frame 276-1140] Background music ducked to -18dB whenever Harshal speaks.
- [Frame 300] Whoosh SFX for Fiscal Deficit infographic slide.
- [Frame 450] Whoosh SFX for Bond Yields stuck infographic.
- [Frame 600] Exploding Impact SFX for reality check global war transition.
- [Frame 1050] Accrual Chime SFX for G-Sec lottery realization.

**B-Roll Schedule (Every 4-6 seconds LLA style):**
- 0:09.2–0:15.1: Infographic: Fiscal Deficit dropping (green downward arrow)
- 0:15.1–0:20.8: Infographic: Bond Yields stuck (red upward arrow)
- 0:21.2–0:27.5: Stock B-roll: Global geopolitical maps and oil price shocks
- 0:28.0–0:34.0: Animated chart: G-Sec Bond Ladder parameters
- 0:34.6–0:38.0: Stock B-roll: Financial trading terminal or G-Sec sovereign bond papers

**Compliance:**
- Visible SEBI-registered disclaimer when G-Sec yields and conservative returns are discussed.

---

### BEAT 4: PAYOFF (0:38.0–0:44.0)
**Source Footage:** `raw_video.mp4` [38.00s - 44.00s]
**Visual Instructions:**
- [Frame 1140-1320] Confederated confessional close-up delivery. Scale-zoom tight `1.15x` close-up.
- [Frame 1140] Text slide-up in center: **Lock in 7%+ Yields!** (Playfair Display, Champagne Gold).
- [Frame 1200] Benefit text pop-in: "100% Sovereign Backed" (Poppins, Emerald #2ECC71).

**Audio Instructions:**
- [Frame 1140] **`[MUSIC DROP]`** - absolute silence of background track for 3.0 seconds (Frames 1140-1230) to create a high-impact pause.
- [Frame 1230] Ambient resolution music track slowly enters, reaching -18dB by Frame 1320.
- [Frame 1200] Trust chime SFX as "Sovereign Backed" pops.

**B-Roll:** None. Presenter confident A-roll to maximize credibility.

**Compliance:**
- Past performance disclaimer watermark active at lower-third.

---

### BEAT 5: LOOP (0:44.0–0:52.0)
**Source Footage:** `raw_video.mp4` [44.00s - 69.60s]
**Visual Instructions:**
- [Frame 1320-1560] Outro CTA screen fades in at Y=656. Animated phone frame showing description link tap gesture.
- [Frame 1380-1560] Text overlay sequence:
  - 0:46.0 — **Connect with us now** (Poppins Bold, Champagne Gold, slide-up)
  - 0:50.0 — **See you! Tada!** (Playfair Display, Off-White, pop-in)
- [Frame 1530-1560] Animate loop frame: Presenter smiles, waving. Seamless visual match back to Hook frame.

**Audio Instructions:**
- [Frame 1320] [SFX: Resolve Chime]. Background music volume swells to -12dB for solid outro closure.
- [Frame 1500] Fade out voice and music to prepare seamless loop transition.

**B-Roll:**
- 0:44.0–0:50.0: Animated phone CTA mockup with hand pointer clicking description link.

**Compliance:**
- Final Regulatory SEBI Disclaimer visible on lower third (Frame 1380-1560, continuous 6.0 seconds):
  *"Mutual Fund and Government Securities investments are subject to market risks. Read all scheme-related documents carefully before investing. Mozno Wealth is a SEBI-registered advisory."*
  *   Text size: 24px (Poppins Regular, Off-White on semi-transparent black bar) <!-- FIXED per Verifier: Disclaimer font size set to 24px -->

---

## SECTION C: BRAND ASSET PLACEMENT RULES

1. **Mozno Shield Watermark**
   - Position: Top-right corner (x: 920, y: 60 on 1080x1920 canvas)
   - Size: 100x100px
   - Opacity: 8% <!-- FIXED per Verifier: Watermark Opacity set to 8% -->
   - Persistency: Continuous throughout frames 112 to 1560

2. **@financewithmozno Handle**
   - Position: Bottom-left (x: 40, y: 1820) <!-- FIXED per Verifier: Handle positioned bottom-left at 60% opacity -->
   - Font: Poppins Medium, 28px, Off-White #F5F0E8
   - Opacity: 60%
   - Persistent overlay throughout the video

3. **SEBI Compliance Badge**
   - Position: Lower-third overlay box (y: 1680-1780)
   - Background: #0D0D0D at 70% opacity
   - Font: Poppins Regular, 24px, Off-White <!-- FIXED per Verifier: Disclaimer font size set to 24px -->

4. **Color Ratio Enforcement**
   - Deep Charcoal Base (blurred sidebars): 60%
   - Off-White captions: 25%
   - Champagne Gold headlines/glowing keywords: 10%
   - Emerald (Fiscal dropping / yields positive): 5%

## SECTION D: TECHNICAL EXPORT SPECIFICATIONS
- Resolution: 1080x1920 (9:16 vertical short format)
- Frame Rate: 30fps
- Codec: H.264 (AAC copy audio pass-through)
- Bitrate: 12 Mbps
- Color Space: Rec. 709 (boosted eq=contrast=1.12:saturation=1.1)
- Audio: Stereo AAC, 48kHz, normalized to -6dB peak
- File: `/assets/video/final_export.mp4`

## SECTION E: HYPERFRAME EXECUTION COMMAND
```bash
hyperframe edit \
  --input /assets/video/raw_input.mp4 \
  --guidelines /campaigns/active/video_editing_guidelines_vC.md \
  --output /assets/video/final_export.mp4 \
  --style mozno-premium-jagruk \
  --compliance sebi-registered
```

---

## SECTION F: OPTIMIZATION CHANGELOG

| Original Instruction | Optimized Instruction | Rationale (from Virality Report) | Expected Impact |
| :--- | :--- | :--- | :--- |
| Text pop-in: **₹2.87 Lakh Cr!** at Frame 15 (0.5s). | Text pop-in: **₹2.87 Lakh Cr!** accelerated to start at Frame 5 (166ms). | Shaves off 330ms of static intro lag to lock algorithm retention immediately. | +5.2% Hook CTR / 3-second retention. |
| Infographic displays a static G-Sec Bond Ladder (1Y, 3Y, 5Y). | Apply sequential column raise-up animations (1Y, 3Y, 5Y) matching Harshal's vocal count. | Avoids static visual fatigue during the late insight phase. | +3% loop completion rate. |


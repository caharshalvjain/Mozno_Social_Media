# Official UI Motion Graphics Vocabulary

All short-form video layouts, animations, transitions, and overlays designed for Mozno Wealth must strictly utilize the terminology and physics rules defined in this Motion Vocabulary.

---

## 1. Enter/Exit Animations
*   **Fade**: An element appears or disappears by changing opacity smoothly from `0` to `1` (or vice-versa).
*   **Slide in**: An element enters by sliding in from off-screen (e.g., slide from bottom, slide from left).
*   **Scale in**: An element grows from smaller to full size, often paired with a fade transition.
*   **Pop in (Overshoot / Bounce)**: An element appears with a slight scale overshoot, looking like it bounces elasticly into place.
*   **Reveal**: Content is uncovered gradually, typically by animating a `clip-path` mask or geometric container bounds.
*   **Enter / Exit**: The complete transitional sequence an element plays when added to or removed from the viewport.

---

## 2. Timing & Synchronization
*   **Stagger**: Animating multiple list elements or sequential assets one after another with a small cumulative delay (e.g., `0.05s` delay step) between each.
*   **Orchestration**: Deliberately timing and coordination of multiple separate animations so they feel like one single, unified, cohesive sequence.
*   **Duration**: The total timeframe (in seconds or milliseconds) an individual animation transition takes.
*   **Delay**: The pre-defined wait time before an animation begins its motion.
*   **Keyframes**: Specifying discrete anchor points (e.g., 0%, 50%, 100%) that define intermediate styles/values, allowing the system to interpolate frames in-between.
*   **Interpolation / Tween**: Automatically generating the mathematical values between start and end states to ensure continuous, fluid motion.
*   **Fill Mode**: Controlling whether an element retains its initial styles before animating, or its final styles after completion.
*   **Stepped Animation**: Dividing an animation into discrete, abrupt jumps rather than a continuous curve (like a second hand on a clock).

---

## 3. Easing Curves
*   **Ease-out**: Starts fast, ends slow. This is the default choice for most UI and elements reacting to direct user inputs.
*   **Ease-in**: Starts slow, ends fast. Usually avoided for intro UI as it feels sluggish at startup; best reserved for exits.
*   **Ease-in-out**: Starts slow, speeds up in the middle, and slows down at the end. Best for elements moving between active screen regions.
*   **Linear**: Constant, unyielding speed. Avoid for UI transitions; use only for continuous loops (e.g. rotating loaders or marquee tickers).
*   **Cubic-bezier**: A custom mathematical curve defining precise acceleration rates (e.g., `cubic-bezier(0.34, 1.56, 0.64, 1)` for an overshoot bounce).
*   **Asymmetric Easing**: A curve that accelerates and decelerates at significantly different rates to convey style and weight.

---

## 4. Spring Physics (Physics-Driven Motion)
*   **Spring**: Motion driven by real-world physical forces (stiffness, damping, mass) instead of hardcoded duration times.
*   **Stiffness**: The spring constant. Higher stiffness results in faster, snappier movement.
*   **Damping**: Resistance to the spring's force. Lower damping causes more bounce; higher damping dampens oscillation.
*   **Mass**: The weight/inertia of the element. Heavier mass starts moving slower and takes longer to decelerate.
*   **Underdamped**: A spring configuration where the element oscillates/bounces back and forth around the target value before settling.
*   **Overdamped**: A spring configuration where the element smoothly decelerates and settles without any bounce.
*   **Critically Damped**: The optimal physics setting where the element settles into place as fast as possible without any bounce.

---

## 5. Transforms & Depth
*   **Translate**: Positional displacement along the X, Y, or Z coordinate axes.
*   **Scale**: Resizing elements larger or smaller.
*   **Rotate**: Turning elements in 2D space or 3D planes.
*   **Skew**: Tilting or shearing elements along coordinates.
*   **Transform Origin**: Specifying the anchor point around which rotations and scale operations occur.
*   **3D Transforms**: Manipulating depth and perspective to place assets in a 3D environment.

---

## 6. Transitions & Flow
*   **Layout Transition**: Automatically animating the position and scale changes of layout blocks (e.g., using FLIP technique).
*   **Shared Layout Transition**: Morphing an element as it moves between distinct screens or layouts (like transforming a card into a full page).

---

## 7. Interactive & Scroll
*   **Scroll-driven Animation**: Tying the progress of an animation timeline directly to the scrollbar position.
*   **Scroll-triggered / Scroll-reveal**: Triggering an animation to play once the element crosses into the visible viewport.
*   **Parallax**: Layering elements so foreground content moves at a different speed than background graphics, creating a sense of depth.

---

## 8. Gestures
*   **Drag**: Allowing the user to press and move elements across the canvas.
*   **Hover**: Visual shifts triggered when the user rolls the cursor over an asset.
*   **Press / Active**: Feedback scale-down or highlight triggered while the user clicks/presses.
*   **Swipe / Flick**: Quick gesture motions that trigger exit transitions or page flips.

---

## 9. Ambient Loop States
*   **Loop / Infinite**: A continuous repeating loop cycle.
*   **Pulse**: Gently scaling an asset up and down repeatedly to capture focus.
*   **Shimmer**: A subtle light reflection passing across a card or button to imply a premium, active state.

---

## 10. Animation Polish & Principles
*   **Motion Blur**: Adding speed-based blurring to fast-moving objects to mimic camera shutter realism.
*   **Squash and Stretch**: Deforming an object's geometry to reflect its velocity and mass (squashing on impact, stretching during speed).
*   **Anticipation**: A small reverse preparation movement before the main action occurs (e.g. dipping down slightly before leaping up).
*   **Follow-through**: The continuation of secondary elements (e.g., text subheadings) moving after the main element has stopped.

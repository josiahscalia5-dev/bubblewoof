# Implement the Bubble Wash Kingdom start screen

Open the accompanying `moonlit-menu.png` and inspect it before making changes. Implement the entire interactive portrait start menu shown in that image. Match the artwork, proportions, spacing, type, and exact wording. Preserve the original pink character. The PNG is the visual reference and can be used directly as a local game asset.

## Work in the existing game

Find the current start screen, asset pipeline, navigation, Quick play behavior, audio settings, and project instructions. Use the existing engine, components, and conventions. Keep the scope to this screen and its connections to the game. Leave gameplay, saved progress, and unrelated screens intact. This screen waits for the player to choose an action after launch. Keep any timed operating-system launch image separate.

## Match the full composition

- Fill the portrait view with a deep indigo sky fading through lavender into a peach-pink horizon and a calm blue lagoon. Preserve the small castle in the clouds on the left, warm moon on the right, sparse gold stars, drifting soap bubbles, and reflected ripples.
- Keep the centered crowned wordmark in the upper third. “Bubble” is plush cream, “Wash” is bright aqua, and “KINGDOM” is sewn in ivory capitals on a raspberry ribbon. Retain the dark plum backing, golden fabric crown, and stitched edges. Place the small round purple sound control in the upper right.
- The hero is the exact fluffy pink mascot with warm brown eyes, a joyful smile, rosy cheeks, pale foot pads, and a purple ribbed pom-pom hat with a yellow four-hole button. Preserve its face, proportions, pose, and materials. It sits snugly in pearly foam inside one large iridescent bubble resting on the water. One paw touches the bright glint on the right. Keep the contact ripple below the bubble.
- At the bottom, keep a wide honey-gold fabric pill with an ivory stitched edge and bold plum “Play”. Center the smaller warm-white “Quick play” beneath it. Keep the capitalization. Leave the screen free of additional captions, panels, loading indicators, and navigation bars.

## Preserve the art and make the controls real

The supplied 887 × 1774 PNG is a single flattened image. If matching separated assets already exist, use them to assemble the same screen with independent controls. Otherwise, render the supplied PNG once, unchanged, and place real, accessible, visually transparent buttons over the three painted controls. Keep the visible art and the input regions in the same coordinate system. Never add another visible label, speaker, or button on top of the existing one. Do not substitute generic icons, fonts, CSS drawings, or a newly generated mascot for the original artwork.

Use the following approximate bounds on a 640 × 1280 design canvas. Coordinates start at the upper left. They describe the visible artwork, so expand touch targets as necessary.

| Element | Left | Top | Width | Height |
| --- | ---: | ---: | ---: | ---: |
| Sound | 542 | 18 | 83 | 82 |
| Crown and wordmark | 114 | 28 | 431 | 343 |
| Main bubble and character | 20 | 402 | 580 | 558 |
| Play | 128 | 1036 | 384 | 125 |
| Quick play text | 226 | 1180 | 190 | 39 |

Scale the 1:2 image uniformly. Compute the displayed artwork rectangle after safe-area insets and alignment. Map each button from the design canvas into that actual rectangle, including its horizontal and vertical offsets. For example, the Play center is approximately 50% across and 85.8% down the artwork. Avoid positioning the controls against the entire device when the artwork is inset.

Keep the crown, sound control, bubble, and both actions fully visible across devices. Use matching sky and water colors or seamless scenery extensions to fill any spare space edge to edge. Avoid stretching, black bars, repeated UI, scrolling, and cropping. Keep each target at least 44 pt on iOS or 48 dp on Android, or the platform equivalent. Expand Quick play sideways and downward as needed so it stays clear of Play and the gesture area.

## Implement the interactions

- **Play** opens the existing normal start or continue flow. Guard against double taps during navigation.
- **Quick play** calls the game's existing shortcut. If the project has no such flow, expose a separate callback and flag the missing destination in your report. Preserve the distinction between the two actions.
- **Sound** reads and toggles the real audio state, applies it immediately, and remembers the choice using the game's settings system. For the flattened PNG, draw a clear diagonal mute slash over the speaker only when muted. Remove it on unmute. Announce the current state to assistive technology.
- Give all three controls accessible names, appropriate roles, visible keyboard focus where available, and immediate pressed feedback. On the flattened image use a subtle local highlight or shade confined to the pressed control. Keep the artwork stationary. Hide decorative art from screen readers and provide the game title once as the screen name.
- Keep the first frame faithful to the reference. If motion fits the game, limit it to a soft glint at the paw or a faint water shimmer. Respect reduced motion. Avoid moving the entire image, persistent pulsing, or anything crossing the face or text.

## Verify before finishing

Run the relevant build and tests. Inspect the rendered screen at 360 × 720, 390 × 844, and 430 × 932 logical pixels, including a device with safe-area insets where possible. Compare the result against the PNG. Check the edges of the hit areas as well as their centers, both navigation paths, the sound indicator after relaunch, and rapid taps. Fix any duplicate labels, clipping, dead areas, or misalignment. Provide a screenshot if available and briefly report the changed files, checks performed, and any missing integration or unverified behavior.

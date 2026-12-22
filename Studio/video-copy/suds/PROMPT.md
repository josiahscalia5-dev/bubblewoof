# Add Suds to Bubble Wash Kingdom

Implement a recurring, dodgeable foam enemy called **Suds** in the existing water-tunnel gameplay. Open the accompanying `suds.png` first. If I supplied a two-panel reference, the upper image shows normal play and the lower image shows the same run a moment later. Keep one continuous playable camera view.

Inspect the project first. Find the active gameplay scene, player movement, track generation, pickups, obstacle collisions, audio, and restart logic. Integrate Suds using the game's existing engine and patterns. Preserve the pink mascot, purple pom-pom hat, camera, controls, menus, HUD, saves, and scoring. Keep this change confined to gameplay. Do not create a separate game or use the screenshot as a background.

## Make the first encounter feel like this

The pink character is skimming along the turquoise water toward the golden arches. A few bubbles rise from the foam on the **right**. A pair of mischievous eyes and a tiny smirk peek out. The foam surges toward the middle of the channel, with the face leading and the tail still attached to the bank. A short curve of collectible golden sewing buttons leads through the open water on the **left**. The player steers left using the usual controls, brushes past the grinning foam, and carries on through the tunnel. The wave pops into bubbles behind them. The player stays in control throughout.

## Use the supplied art

- Import `suds.png` as a local transparent asset. It is a 2172 × 724 image with a 3:1 aspect ratio. Its face is already on the left, ready for an attack **from the right**. Mirror it horizontally for an attack from the left.
- The face center is roughly 14% across and 67% down from the top left. The foam meets the water at about 89% of the image height. Align that line to the water surface and tuck the tail behind the bank. Preserve the face proportions and transparency.
- Place the enemy at a real position along the course so the player approaches it naturally. In a 3D game, use the existing obstacle renderer or an upright camera-facing sprite anchored to the water. For a 2D game, follow the same depth and scale rules as nearby pickups and obstacles.
- Reveal Suds from behind the bank, face first. Move the leading edge outward while the bank hides the excess tail. Add a small contact ripple, a few loose bubbles, and a soft bubbling cue that respects the sound setting. Keep the warning clear when muted. A small visible bulge and the emerging eyes are enough. Avoid warning text and camera cuts.

## Make the dodge fair

Use these as adjustable starting values and tune them to the actual movement speed.

1. **Warn.** Allow a few seconds of clear water after the run begins. Start the first visible warning at least 2.2 seconds before the player can reach the attack. Give more time if reaching the gap requires it. Choose the side and final reach before the warning. Never change them to chase the player.
2. **Surge.** After about 0.55 seconds of bubbling, spend about 0.5 seconds sliding out. Leave the warning harmless. Start with roughly the right half of the water covered, less if needed for a comfortable dodge. Let the tip settle before the player arrives.
3. **Hold.** Keep the gap fixed while the player passes. For lane controls, reserve at least one reachable lane. For free steering, leave room for the whole player collider plus steering margin. Check adjacent hazards, the player's current position, movement limits, and predicted approach speed. If a fair path cannot be guaranteed, shorten the wave, move it farther ahead, or skip the encounter. Never trap the player between two waves.
4. **Guide.** Route a few existing gold button pickups toward and through the safe opening. Keep their normal value. Keep the trail clear of the wave and other hazards. Avoid overlapping or duplicating pickups.
5. **Resolve.** Register a hit only when the player overlaps the solid foam at the same depth along the course. Use a slightly inset collision shape that follows the visible foam. Empty pixels, loose bubbles, reflections, and background suds are harmless. Apply the existing obstacle response once per encounter, respecting shields and invulnerability. If the game has no hit response, use a brief slowdown and resume normal speed. A clean dodge costs nothing.
6. **Recover.** Once the player has cleared the wave, disable its collision, let it dissolve into small bubbles, and recycle it. Allow recovery space before the next hazard. Later encounters may come from either side. Increase variety gradually while preserving reaction time and a reachable route.

Use the game's simulation clock and actual closing speed. Pause, retry, scene exit, and pooled reuse must clear or restore the right state, including effects, delays, colliders, and the one-hit guard. Reuse existing asset and particle systems where available.

## Verify in the running game

Use existing test or debug tools to force a right-side and a left-side encounter. Check a clean dodge, direct contact, grazing a decorative bubble, pickup collection, a shielded hit if supported, high speed, muted audio, pause during the warning, and restart during the surge. Confirm the hit can only fire once, the path stays reachable, and the next run starts cleanly. Run the project's build and relevant tests. Report what changed, where to tune the timing and reach, and what you could verify. Include a gameplay screenshot or short capture if available.

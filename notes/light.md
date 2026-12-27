# The light (2026-12-26)

- `realm/light.blood`: `HOURS`, the light at 13 moments of the day: sun or moon (colour, height), sky, haze, shafts. To
  change how an hour looks, change it there. Snow line and snow cover by the time of the year are there too.
- `scene/sky.blood` carries it to every shader. `sky.part.wgsl.txt` is the part all shaders share (way of the sun,
  shadow of a ridge, tone map); after changing it run `node scene/sky.mjs`, then make the shaders again.
- Amounts are of light, not of colour on a screen: textures are decoded, lit, and brought to the screen by `as_seen`
  (a filmic curve; in the dark hue is lost toward blue, as the eye does).
- Ground: sun by slope, sky by how open a place is, light thrown back, shadows of mountains from a horizon number per
  point. Water: bed seen through by depth, sky on the waves, sparkle where they lean to the light, foam at the shore.
- Sprites are painted lit from the left; the shader splits that into sun and sky, darkens the foot of trees, gives an
  edge of light, and draws shadows longer as the sun sinks.
- `scene/clouds.wgsl`: clouds, mist in low ground, shafts of light.
- Lamps: 40 at most, warm, on ground and on what stands.
- Look at every change at noon, dusk, night and dawn, in summer, autumn and winter: `?do=hour:dusk`, `year:winter`.
- The camera's own colours are untouched; people drawn as models get `Sky.shine`.

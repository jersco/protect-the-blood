"""The ways up on a wall, as shapes: a flight of worn stone or of planks that lies along the inside of a wall, and the
stone wall with its inner parapet open where a flight arrives. Made for a wall along x whose inside is +z: the top of a
flight is at x=0 and it goes down toward +x, or toward -x. The game turns them for the other sides. Where one walks on
them stands in `show/war/climb.blood` too."""
from mesh import Model, rng, v
import walls

# How the pieces are numbered, as the game chooses them.
KINDS = ['stone_right', 'stone_left', 'wood_right', 'wood_left', 'open_wall']

# From the end of the landing to the foot, the middle of the steps from the middle of the wall, half the landing, and how
# many steps: of stone, and of wood.
STONE_RUN, STONE_AT, STONE_STEPS = 1.20, 0.60, 13
WOOD_RUN, WOOD_AT, WOOD_STEPS = 0.62, 0.52, 6
LANDING = 0.17


def _stone(s):
    """Steps on a solid flank of rough stone, a low kerb along the open side."""
    m = Model()
    g = rng(41 + s)
    top = walls.STONE_WALK
    near, far = 0.385, 0.775
    inner, kerb = 0.44, 0.735
    rise, tread = top / STONE_STEPS, STONE_RUN / STONE_STEPS
    # The landing, level with the walk, that reaches in over the parapet's foot.
    m.box('fieldstone', v(0, (top - 0.05) / 2, (near + far) / 2), (LANDING * 2, top - 0.05, far - near), skip=('-y', '-z'), offset=(0.3, 0))
    m.box('rock_pale', v(0, top - 0.02, (0.30 + far + 0.02) / 2), (LANDING * 2 + 0.03, 0.05, far + 0.02 - 0.30), jitter=0.004, seed=5, skip=('-y',))
    # The flank under the steps, in four blocks that get lower: rough stone below, dressed at the end.
    parts = 4
    for k in range(parts):
        a = LANDING + STONE_RUN * k / parts
        b = LANDING + STONE_RUN * (k + 1) / parts
        ha, hb = top * (1 - k / parts), top * (1 - (k + 1) / parts)
        pts = [(s * a, 0, far), (s * b, 0, far), (s * b, max(hb, 0.02), far), (s * a, ha, far)]
        m.poly('fieldstone_dark' if k == parts - 1 else 'fieldstone', pts, out=(0, 0, 1), offset=(0.3 * k, 0))
    # A blind arch in it, black inside, under the landing.
    m.box('void', v(s * 0.10, 0.27, far + 0.003), (0.20, 0.54, 0.008), skip=('-y', '-z'))
    m.poly('void', [(s * 0.0, 0.54, far + 0.007), (s * 0.20, 0.54, far + 0.007), (s * 0.10, 0.70, far + 0.007)], out=(0, 0, 1))
    for x in (-0.025, 0.225):
        m.box('ashlar', v(s * x, 0.27, far + 0.012), (0.05, 0.54, 0.035), skip=('-y', '-z'))
    m.beam('ashlar', v(s * -0.03, 0.54, far + 0.012), v(s * 0.10, 0.735, far + 0.012), 0.05, 0.035)
    m.beam('ashlar', v(s * 0.23, 0.54, far + 0.012), v(s * 0.10, 0.735, far + 0.012), 0.05, 0.035)
    # The steps, each a slab that sticks out a little over the one below, none quite like the next.
    for i in range(STONE_STEPS - 1):
        high = top - rise * (i + 1)
        x = LANDING + tread * (i + 0.5)
        m.box('rock_pale' if g.random() < 0.6 else 'rock', v(s * x, high - rise / 2 + g.uniform(-0.004, 0.003), (inner + kerb) / 2 - 0.02),
              (tread + 0.022, rise, kerb - inner + 0.06), jitter=0.005, seed=70 + i, skip=('-y', '-z'), offset=(g.random(), g.random()))
    # The kerb goes down with them, in worn stones.
    stones = 6
    for i in range(stones):
        a = LANDING + STONE_RUN * i / stones
        b = LANDING + STONE_RUN * (i + 1) / stones
        ya, yb = top * (1 - i / stones) + 0.075, top * (1 - (i + 1) / stones) + 0.075
        m.beam('ashlar' if i % 2 else 'rock_pale', v(s * (a + 0.004), ya - 0.05, kerb + 0.03), v(s * (b - 0.004), yb - 0.05, kerb + 0.03), 0.075, 0.13)
    m.box('ashlar', v(0, top + 0.05, kerb + 0.03), (LANDING * 2 + 0.02, 0.11, 0.075), jitter=0.004, seed=9)
    # Its closed end, and a stone post at the foot.
    m.box('ashlar', v(-s * (LANDING - 0.03), top + 0.05, 0.60), (0.07, 0.11, 0.27), jitter=0.004, seed=11)
    m.box('ashlar', v(s * (LANDING + STONE_RUN + 0.02), 0.11, kerb + 0.03), (0.11, 0.24, 0.11), jitter=0.006, seed=13, skip=('-y',))
    m.box('rock_pale', v(s * (LANDING + STONE_RUN + 0.02), 0.245, kerb + 0.03), (0.13, 0.035, 0.13), jitter=0.005, seed=14)
    return m


def _wood(s):
    """Heavy treads between two beams, on posts, with a rail along the open side."""
    m = Model()
    g = rng(61 + s)
    top = walls.WOOD_WALK
    near, far = 0.375, 0.665
    rise, tread = top / WOOD_STEPS, WOOD_RUN / WOOD_STEPS
    end = LANDING + WOOD_RUN
    for k in range(3):
        m.box('planks', v(-LANDING + 0.057 + k * 0.113, top - 0.018, (near + far) / 2), (0.106, 0.036, far - near + 0.02), jitter=0.004, seed=20 + k, offset=(g.random(), 0))
    for x in (-LANDING + 0.03, LANDING - 0.03):
        m.beam('logs', v(s * x, -0.02, far - 0.03), v(s * x, top - 0.035, far - 0.03), 0.06)
    for z in (near + 0.02, far - 0.02):
        m.beam('timber_dark', v(s * (LANDING - 0.03), top - 0.065, z), v(s * (end + 0.02), -0.03, z), 0.05, 0.075)
    for i in range(WOOD_STEPS - 1):
        high = top - rise * (i + 1)
        x = LANDING + tread * (i + 0.5)
        m.box('planks' if g.random() < 0.6 else 'planks_pale', v(s * x, high - 0.018, (near + far) / 2), (tread + 0.018, 0.036, far - near - 0.01),
              jitter=0.005, seed=30 + i, offset=(g.random(), g.random()))
    for x, y in ((-LANDING + 0.02, top), (LANDING, top), (end - 0.03, 0.03)):
        m.beam('timber', v(s * x, y - 0.03, far), v(s * x, y + 0.235, far), 0.042)
    m.beam('timber', v(s * (-LANDING - 0.01), top + 0.215, far), v(s * LANDING, top + 0.215, far), 0.034)
    m.beam('timber', v(s * LANDING, top + 0.215, far), v(s * (end - 0.02), 0.245, far), 0.034)
    return m


def piece(n):
    """Piece `n` of `KINDS`."""
    if n < 2:
        return _stone(1 if n == 0 else -1)
    if n < 4:
        return _wood(1 if n == 2 else -1)
    return walls.opened()

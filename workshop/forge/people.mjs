// Outfits: what somebody has on, out of the chests of art/folk.py, heavies.py and mages.py. An outfit is
//   { role: 'knight', wears: ['PLATE', 'GREAT'], main: 0, other: 3, broad: 60, often: 25 }
// with the pieces by their names, the two dyes (0 is their town's), how broad they are and how many in a hundred have it.

const row = (words) => words.split(' ')
/** The pieces of each chest, in the order of their bits. */
export const PIECES = {
    worker: row('TUNIC GOWN APRON JERKIN HOOD STRAW_HAT COIF FELT_HAT SHORN LONG SCARF BEARD SHAWL SLEEVES ROLLED SATCHEL AXE HOE HAMMER PICK LOG SACK BASKET BUN FULL_BEARD SASH MUG LADLE BROOM TRAY WOMAN'),
    fighter: row('GAMBESON HAUBERK TABARD PLATE PAULDRONS BRACERS GREAVES AVENTAIL NASAL KETTLE BASCINET GREAT_HELM HOODED PLUME CLOAK ROUND HEATER KITE SPEAR HALBERD SWORD BOW QUIVER GORGET MAIL_SLEEVES STUBBLE HAIR LANCE FURS'),
    heavy: row('QUILTED MAILED SURCOAT CUIRASS SHOULDERS ARMS LEGS HOUNDSKULL SALLET GREAT POT CAMAIL CREST WINGS MANTLE SWORD GREATSWORD MACE HEATER PIKE CROSSBOW BOLTS PAVISE SCABBARD BEVOR CHIN TASSETS SASH'),
    mage: row('ROBE SLEEVES COWL DARK TATTERS STAFF BOWL LANTERN RING SKULL STOLE HORNS PLATES ANTLERS SUN POWER BOOK BONES BURNT MANTLE'),
    horse: row('CAPARISON SADDLE BARDING BLANKET'),
}
export const DYES = row('Town Wool Flax Walnut Moss Ochre Madder Woad Black').concat(['Bone', 'Pale flax', 'Dried blood', 'Soot', 'Night', 'Slate', 'Mould', 'Pitch'])
export const DYE_COLOURS = ['', '#c1b7a0', '#8c6e52', '#a19a8c', '#737c57', '#b8925a', '#955242', '#697681', '#575251', '#f0e4c8', '#c4ac84', '#702622', '#3a2c2c', '#444c66', '#2f3548', '#363c32', '#22261f']

/** Who there is: the chest, what they do while they stand and while they go, what they always have, and the rows of which
 *  they have one each: with the chance, in a hundred, that they have any of it. */
export const ROLES = {
    man: { name: 'Villager, man', of: 'worker', kinds: [0, 0], always: ['TUNIC'], rows: [
        [80, 'Head', [['STRAW_HAT', 'SHORN'], ['HOOD'], ['COIF'], ['FELT_HAT', 'SHORN'], ['LONG'], ['SHORN'], ['SCARF']]], [60, 'Beard', [['BEARD'], ['FULL_BEARD']]], [100, 'Arms', [['SLEEVES'], ['ROLLED']]],
        [60, 'Over it', [['JERKIN'], ['APRON'], ['SHAWL'], ['JERKIN', 'SHAWL']]], [50, 'Belt', [['SASH'], ['SATCHEL'], ['SASH', 'SATCHEL']]]] },
    woman: { name: 'Villager, woman', of: 'worker', kinds: [0, 0], always: ['GOWN', 'WOMAN'], rows: [
        [100, 'Head', [['SCARF'], ['BUN'], ['LONG'], ['LONG', 'STRAW_HAT'], ['HOOD'], ['COIF']]], [100, 'Arms', [['SLEEVES'], ['ROLLED']]], [60, 'Over it', [['APRON'], ['SHAWL'], ['JERKIN'], ['APRON', 'SHAWL']]], [50, 'Belt', [['SASH'], ['SATCHEL']]]] },
    spearman: { name: 'Spearman', of: 'fighter', kinds: [15, 5, 6], always: ['GAMBESON'], rows: [
        [70, 'Body', [['HAUBERK'], ['HAUBERK', 'MAIL_SLEEVES'], ['PLATE'], ['HAUBERK', 'MAIL_SLEEVES', 'PLATE'], ['FURS']]], [55, 'Coat', [['TABARD']]], [95, 'Head', [['KETTLE'], ['NASAL'], ['NASAL', 'AVENTAIL'], ['KETTLE', 'AVENTAIL'], ['BASCINET', 'AVENTAIL'], ['GREAT_HELM', 'GORGET'], ['HOODED'], ['HAIR']]],
        [40, 'Shoulders', [['PAULDRONS'], ['PAULDRONS', 'GORGET'], ['CLOAK'], ['PAULDRONS', 'CLOAK']]], [55, 'Limbs', [['BRACERS'], ['GREAVES'], ['BRACERS', 'GREAVES']]], [15, 'Crest', [['PLUME']]], [50, 'Face', [['STUBBLE']]],
        [100, 'Arms', [['SPEAR', 'ROUND'], ['SPEAR', 'KITE'], ['SPEAR', 'HEATER'], ['HALBERD'], ['SPEAR', 'ROUND', 'SWORD'], ['HALBERD', 'SWORD'], ['SPEAR', 'KITE', 'SWORD']]]] },
    archer: { name: 'Archer', of: 'fighter', kinds: [16, 7, 8], always: ['GAMBESON', 'BOW', 'QUIVER'], rows: [
        [95, 'Head', [['HOODED'], ['KETTLE'], ['HAIR'], ['NASAL'], ['NASAL', 'AVENTAIL']]], [50, 'Coat', [['TABARD'], ['FURS'], ['HAUBERK'], ['TABARD', 'HAUBERK']]], [80, 'Limbs', [['BRACERS'], ['BRACERS', 'GREAVES']]], [25, 'Shoulders', [['CLOAK'], ['GORGET']]], [50, 'Face', [['STUBBLE']]], [25, 'Side', [['SWORD']]]] },
    rider: { name: 'Rider', of: 'fighter', kinds: [19, 9, 10], horse: true, always: ['GAMBESON', 'LANCE'], rows: [
        [90, 'Body', [['HAUBERK', 'MAIL_SLEEVES'], ['PLATE'], ['HAUBERK', 'MAIL_SLEEVES', 'PLATE'], ['FURS']]], [80, 'Coat', [['TABARD']]], [100, 'Head', [['GREAT_HELM'], ['BASCINET', 'AVENTAIL'], ['NASAL', 'AVENTAIL'], ['KETTLE'], ['HOODED']]], [60, 'Shoulders', [['PAULDRONS'], ['CLOAK'], ['PAULDRONS', 'CLOAK'], ['PAULDRONS', 'GORGET']]],
        [90, 'Limbs', [['BRACERS', 'GREAVES'], ['BRACERS']]], [40, 'Crest', [['PLUME']]], [65, 'Shield', [['HEATER'], ['ROUND'], ['KITE']]], [90, 'Side', [['SWORD']]]] },
    pikeman: { name: 'Pikeman', of: 'heavy', kinds: [45, 44], always: ['QUILTED', 'CUIRASS', 'PIKE'], rows: [
        [100, 'Head', [['POT', 'CAMAIL'], ['SALLET', 'CAMAIL'], ['SALLET', 'BEVOR'], ['HOUNDSKULL', 'CAMAIL']]], [80, 'Under it', [['SASH'], ['MAILED'], ['MAILED', 'SASH']]], [60, 'Limbs', [['LEGS'], ['ARMS'], ['ARMS', 'LEGS']]], [30, 'Shoulders', [['SHOULDERS'], ['MANTLE']]], [30, 'Coat', [['SURCOAT'], ['TASSETS']]], [40, 'Face', [['CHIN']]], [25, 'Side', [['SCABBARD']]]] },
    crossbowman: { name: 'Crossbowman', of: 'heavy', kinds: [49, 48], always: ['QUILTED', 'CROSSBOW', 'BOLTS'], rows: [
        [100, 'Head', [['POT', 'CAMAIL'], ['SALLET', 'CAMAIL'], ['POT'], ['SALLET']]], [90, 'Body', [['MAILED'], ['SASH'], ['CUIRASS'], ['MAILED', 'SASH'], ['MAILED', 'SURCOAT']]], [85, 'Back', [['PAVISE']]], [30, 'Limbs', [['ARMS'], ['LEGS']]], [50, 'Face', [['CHIN']]], [25, 'Side', [['SCABBARD']]]] },
    swordsman: { name: 'Swordsman', of: 'heavy', kinds: [53, 52], always: ['QUILTED', 'MAILED', 'CUIRASS'], rows: [
        [100, 'Head', [['HOUNDSKULL', 'CAMAIL'], ['SALLET', 'BEVOR'], ['GREAT', 'CAMAIL'], ['POT', 'CAMAIL'], ['SALLET', 'CAMAIL']]], [90, 'Coat', [['SURCOAT'], ['SASH', 'TASSETS'], ['TASSETS'], ['SURCOAT', 'TASSETS']]], [100, 'Arms', [['SWORD', 'HEATER', 'SCABBARD'], ['GREATSWORD'], ['MACE', 'HEATER']]], [100, 'Limbs', [['SHOULDERS', 'ARMS', 'LEGS'], ['ARMS', 'LEGS'], ['SHOULDERS', 'ARMS']]], [25, 'Shoulders', [['MANTLE']]], [15, 'Crest', [['CREST'], ['WINGS']]]] },
    knight: { name: 'Knight', of: 'heavy', kinds: [57, 56], horse: true, always: ['QUILTED', 'MAILED', 'CUIRASS', 'SHOULDERS', 'ARMS', 'LEGS'], rows: [
        [100, 'Head', [['GREAT', 'CAMAIL'], ['SALLET', 'BEVOR'], ['HOUNDSKULL', 'CAMAIL']]], [70, 'Crest', [['CREST'], ['WINGS']]], [75, 'Coat', [['SURCOAT'], ['TASSETS'], ['SURCOAT', 'TASSETS']]], [100, 'Arms', [['SWORD', 'HEATER', 'SCABBARD'], ['MACE', 'HEATER', 'SCABBARD']]], [70, 'Shoulders', [['MANTLE']]]] },
    mender: { name: 'Mender', of: 'mage', kinds: [25, 26], craft: 0, always: ['ROBE', 'SLEEVES', 'STAFF', 'POWER'], rows: robes(['LANTERN', 'SUN', 'BOOK']) },
    pyromancer: { name: 'Pyromancer', of: 'mage', kinds: [28, 29], craft: 1, always: ['ROBE', 'SLEEVES', 'STAFF', 'POWER'], rows: robes(['BOWL', 'HORNS', 'BURNT']) },
    warder: { name: 'Warder', of: 'mage', kinds: [31, 32], craft: 2, always: ['ROBE', 'SLEEVES', 'STAFF', 'POWER'], rows: robes(['RING', 'PLATES']) },
    gravecaller: { name: 'Gravecaller', of: 'mage', kinds: [34, 35], craft: 3, always: ['ROBE', 'SLEEVES', 'STAFF', 'POWER'], rows: robes(['SKULL', 'ANTLERS', 'BONES', 'MANTLE']) },
}
/** A sorcerer's rows: `signs` tell the craft, the first of them at the head of the staff. */
function robes([staff, ...signs]) {
    return [[100, 'Staff', [[staff]]], [100, 'Hood', [['COWL', 'DARK'], ['COWL']]], [90, 'Hem', [['TATTERS'], ['BURNT']]], [100, 'Sign', [signs, ...signs.map((s) => [s])]], [70, 'Over it', [['STOLE'], ['PLATES'], ['MANTLE'], ['STOLE', 'BOOK'], ['STOLE', 'BONES']]]]
}

const unique = (list) => [...new Set(list)]
/** The pieces somebody of a role may have at all, row by row. */
export const chest = (role) => ROLES[role].rows.map(([, name, sets]) => [name, unique(sets.flat())])

/** Everybody an outfit is for has these too: a dye or two that go with their town's. */
function dyes(d, role) {
    const { of, craft } = ROLES[role]
    if (of === 'mage') return { main: d.one([9 + 2 * craft, 9 + 2 * craft, 9 + d.whole(8), 0]), other: d.one([10 + 2 * craft, 10 + 2 * craft, 9 + d.whole(8)]) }
    return of === 'worker' ? { main: d.chance(0.35) ? 0 : 1 + d.whole(8), other: 1 + d.whole(8) } : { main: d.chance(0.8) ? 0 : 1 + d.whole(8), other: 1 + d.whole(8) }
}
const breadth = (d, role) => Math.round({ worker: d.from(0, 99), fighter: d.from(25, 99), heavy: d.from(40, 99), mage: d.from(10, 70) }[ROLES[role].of])

/** An outfit thrown with `d`, the dice of adapt.mjs. */
export function dress(d, role) {
    d.whole ??= (n) => Math.floor(d.next() * n)
    const { always, rows, of } = ROLES[role], on = [...always]
    for (const [chance, , sets] of rows) if (d.chance(chance / 100)) on.push(...d.one(sets))
    const two = dyes(d, role)
    // Whose they are is seen somewhere.
    if (of === 'worker' && two.main !== 0) on.push('SASH')
    return tidy({ role, wears: on, ...two, broad: breadth(d, role), often: 25 })
}
/** One like `outfit`: one or two of its rows thrown again, or a dye. */
export function dressLike(d, outfit) {
    d.whole ??= (n) => Math.floor(d.next() * n)
    const { rows, of } = ROLES[outfit.role], out = structuredClone(outfit), again = 1 + d.whole(2)
    for (let i = 0; i < again; i++) {
        const [chance, , sets] = d.one(rows)
        out.wears = out.wears.filter((p) => !sets.flat().includes(p))
        if (d.chance(Math.max(chance / 100, 0.6))) out.wears.push(...d.one(sets))
    }
    if (d.chance(0.5)) { const two = dyes(d, outfit.role); if (d.chance(0.5) && of !== 'fighter' && of !== 'heavy') out.main = two.main; else out.other = two.other }
    out.broad = Math.min(Math.max(Math.round(out.broad + d.from(-18, 18)), 0), 99)
    return tidy(out)
}
/** Puts `piece` on or takes it off. What cannot be worn with it goes: another hat, another weapon. */
export function toggle(outfit, piece) {
    const out = structuredClone(outfit)
    if (out.wears.includes(piece)) { out.wears = out.wears.filter((p) => p !== piece); return tidy(out) }
    for (const [, , sets] of ROLES[out.role].rows) {
        if (!sets.flat().includes(piece)) continue
        const together = new Set(sets.filter((s) => s.includes(piece)).flat())
        out.wears = out.wears.filter((p) => !sets.flat().includes(p) || together.has(p))
    }
    out.wears.push(piece)
    return tidy(out)
}
/** In the order of the chest, each once, with what everybody of the role has. */
function tidy(outfit) {
    const { always, of } = ROLES[outfit.role], on = new Set([...always, ...outfit.wears])
    // A plume is stuck on a helmet.
    if (of === 'fighter' && !['NASAL', 'KETTLE', 'BASCINET', 'GREAT_HELM'].some((h) => on.has(h))) on.delete('PLUME')
    return { ...outfit, wears: PIECES[of].filter((p) => on.has(p)) }
}
export const bitsOf = (chest, wears) => wears.reduce((bits, p) => { const i = PIECES[chest].indexOf(p); if (i < 0) throw new Error(`No piece ${p} in ${chest}`); return bits + 2 ** i }, 0)
export const said = (piece) => { const s = piece.replace(/_/g, ' ').toLowerCase(); return s[0].toUpperCase() + s.slice(1) }

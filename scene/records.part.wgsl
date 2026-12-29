// Made from records.blood, where it is said what each is: change it there.
struct Person {
    @location(0) place: vec4<f32>, // where they stand on the ground, how far that is lifted, and how many points one height is
    @location(1) how: vec4<f32>, // unorm16: the way they face from the right toward whoever looks, how far they are in what they do, which of many they are, what they do
    @location(2) wears: u32, // a bit for each piece (folk.py); 30: a woman
    @location(3) tint: vec4<f32>, // unorm8: their town's colour, and how much of them there is
    @location(4) own: vec4<f32>, // unorm8: how high the sun must stand to be seen from there; the dyes of what they wear, twice, 0 for the town's; how broad they are
    @location(5) was: vec4<f32>, // unorm8: what is gone from them, or from 128 on what alone is left (limp.blood); how much blood is on them; spare; how dark it is about them
    @location(6) p0: vec4<u32>, // how they hold themselves, two numbers in each word (`pose_in`)
    @location(7) p1: vec4<u32>,
    @location(8) p2: vec4<u32>,
    @location(9) p3: vec4<u32>,
    @location(15) flows: u32, // how far the hem of a cloak is from where it would hang: ahead, and to the right
};
struct Cell {
    @location(0) x: u32, // u8: the cell's place across the fit
    @location(1) y: u32, // u8: down the fit
    @location(2) known: u32, // u8: how known the cell is, 0 not at all to 255 wholly
    @location(3) watched: u32, // u8: how watched it is now, 0 to 255
    @location(4) colour: vec4<f32>, // unorm8: the colour of the land
};

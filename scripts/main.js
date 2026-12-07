const MODULE_ID = "gmj-psychedelic-dice";
const SYSTEM = { id: MODULE_ID, name: "GM Jeremy's Psychedelic Dice" };
const FACES = `modules/${MODULE_ID}/faces`;

/*
 * 60s psychedelic flower-power dice. Each face is its own image
 * (tools/build_faces.py): wavy rainbow bands outlined in black, painted in 3D
 * on the Dice So Nice! meshes so they flow across edges; cream bezels; art
 * (daisies, smiling sun, peace sign, third eye, mushrooms, heart sunglasses)
 * behind a centred cream number with a heavy black outline. Plain finish.
 * The d4 uses cream text numbers over a matching rainbow-and-daisy texture.
 */
const DICE = {
  d6:   ["1", "2", "3", "4", "5", "6"],
  d8:   ["1", "2", "3", "4", "5", "6", "7", "8"],
  d10:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
  d12:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
  d20:  Array.from({ length: 20 }, (_, i) => String(i + 1)),
  d100: ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"]
};

Hooks.once("diceSoNiceReady", async (dice3d) => {
  dice3d.addSystem(SYSTEM, "default");

  const base = {
    category: "GM Jeremy's Psychedelic Dice",
    edge: "#f2e4c8",
    material: "plastic",
    visibility: "hidden"
  };
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-faces`, description: "Psychedelic Faces",
    background: "#d6288c", foreground: "#f8ecd2", outline: "#140c14", texture: "none" }, "default");

  await dice3d.addTexture(`${MODULE_ID}-d4`, {
    name: "Psychedelic d4 Pattern",
    composite: "source-over",
    source: `modules/${MODULE_ID}/textures/d4-pattern.png`,
    bump: "",
    material: "plastic"
  });
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-d4`, description: "Psychedelic d4",
    background: "#d6288c", foreground: "#f8ecd2", outline: "#140c14", texture: `${MODULE_ID}-d4` }, "default");

  await dice3d.addDicePreset({ type: "d4", labels: ["1", "2", "3", "4"], system: SYSTEM.id, colorset: `${MODULE_ID}-d4` });
  for (const [type, labels] of Object.entries(DICE)) {
    await dice3d.addDicePreset({
      type,
      labels: labels.map(l => `${FACES}/${type}/${l}.png`),
      system: SYSTEM.id,
      colorset: `${MODULE_ID}-faces`
    });
  }
});

// The games this page knows. The first letter of a link says which one it is
// from, and only then is that game's folder loaded. To add a game: a folder
// with a game.js in it, and a line here. games/README.md says what game.js holds.
export default {
  A: { id: "lot-and-block", name: "Lot & Block", site: "https://lot-and-block.retroverse.studio/", colour: "#c8452f", load: () => import("./games/lot-and-block/game.js") },
};

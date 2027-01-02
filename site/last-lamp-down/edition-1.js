// The numbers of Last Lamp Down that a report needs, as they are in the first cartridge. An edition never changes:
// a new cartridge with other numbers gets a new file, and old links keep theirs.
export default {
  strata: [
    { name: "The Coal Cellars", fire: 30, hue: "#d99a2b" },
    { name: "The Root Galleries", fire: 40, hue: "#5fae57" },
    { name: "The Drip Halls", fire: 50, hue: "#3aa9b3" },
    { name: "The Bellows", fire: 60, hue: "#9d6bd6" },
    { name: "The Cold Hearth", fire: 70, hue: "#6d93bd" },
  ],
  tools: [
    { name: "pick", now: ["as she found it", "harder", "harder still", "the best there is"] },
    { name: "coat", now: ["three hearts", "four hearts", "five hearts", "six hearts"] },
    { name: "lamp", now: ["a cinder in five seconds", "a cinder in six seconds", "a cinder in eight seconds", "a cinder in ten seconds"] },
  ],
  price: [30, 60, 110],
  lasts: [5, 6, 8, 10],                    // seconds to a cinder, for each lamp
  flares: ["Dart", "Updraft", "Ward", "Bloom"],
  flare: 5, heal: 10, carry: 99,
  caches: 10,                              // two in each part, in its second and third caverns. The link has a bit for all fifteen
  // what each part of the link is, and how many bytes: tools/report.py in the lamp-down repo writes them in this order
  parts: [["tools", 3], ["lit", 1], ["bank", 2], ["caches", 2], ["verses", 1], ["gentle", 1], ["resumed", 1], ["time", 10], ["deaths", 5], ["kills", 5], ["gain", 10],
    ["burn", 10], ["hurt", 5], ["trips", 5], ["swings", 2], ["hits", 2], ["flares", 4], ["lost", 2], ["found", 2], ["heals", 1], ["fires", 10], ["ups", 9], ["upt", 18]],
};

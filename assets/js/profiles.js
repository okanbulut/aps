// The four APS profiles. Order and colours are fixed across the site.
export const PROFILES = [
  { id: "P1", short: "Broadly low", name: "Broadly low APS", colour: "#b5482a" },
  { id: "P2", short: "Near average", name: "Near-average APS with a social-related weakness", colour: "#c08a1c" },
  { id: "P3", short: "Broadly high", name: "Broadly high APS with metacognitive and searching strengths", colour: "#3b7dbb" },
  { id: "P4", short: "Very high", name: "Very high APS with searching, digital, personal, and metacognitive application strengths", colour: "#1c3354" },
];
export const COLOURS = PROFILES.map((p) => p.colour);
export const SHORT = Object.fromEntries(PROFILES.map((p) => [p.id, p.short]));

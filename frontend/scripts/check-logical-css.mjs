import { readdir, readFile } from "node:fs/promises";
import path from "node:path";

const roots = ["app", "components"];
const files = [];

async function collect(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const fullPath = path.join(directory, entry.name);
    if (entry.isDirectory()) {
      await collect(fullPath);
    } else if (/\.(tsx?|css)$/.test(entry.name)) {
      files.push(fullPath);
    }
  }
}

for (const root of roots) await collect(root);

const forbidden = [
  // Classe Tailwind physique, y compris en tête d'attribut (`"ml-4`), après une
  // variante (`md:ml-4`), négative (`-ml-4`) ou dans un appel (`cn("mr-2")`).
  /(?:^|[\s"'`{(:])-?(?:ml|mr|pl|pr|left|right)-[^\s"'`]*/i,
  /\b(?:margin|padding)-(?:left|right)\s*:/i,
  /\b(?:left|right)\s*:/i,
];
const violations = [];

for (const file of files) {
  const source = await readFile(file, "utf8");
  for (const [index, line] of source.split(/\r?\n/).entries()) {
    if (forbidden.some((pattern) => pattern.test(line))) {
      violations.push(`${file}:${index + 1}: ${line.trim()}`);
    }
  }
}

if (violations.length) {
  console.error(`Propriétés directionnelles physiques interdites :\n${violations.join("\n")}`);
  process.exitCode = 1;
} else {
  console.log("Contrôle des propriétés logiques réussi.");
}

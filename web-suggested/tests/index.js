// What it does: lets the plan's command "node --test dimitar/web/tests/" work.
//   Node.js 24 no longer takes a folder as a test target: it tries to load the
//   folder as a script, and a folder loads through its index.js. So this file
//   loads every test file that sits next to it.
// What it reads: the names of the *.test.js files in this folder.
// What it gives: nothing of its own; the tests run and report as usual.
//   "node --test dimitar/web/tests/viewstate.test.js" works without this file.

"use strict";

const fs = require("node:fs");
const path = require("node:path");

fs.readdirSync(__dirname)
  .filter((name) => name.endsWith(".test.js"))
  .sort()
  .forEach((name) => require(path.join(__dirname, name)));

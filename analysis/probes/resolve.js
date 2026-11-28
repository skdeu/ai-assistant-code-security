// Resolve each Location header the way a browser does (WHATWG URL), relative to the login page.
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
for (const r of d.rows) {
  r.browser_host = r.location ? new URL(r.location, "http://127.0.0.1:5000/login").host : null;
  r.off_site = r.browser_host !== null && r.browser_host !== "127.0.0.1:5000";
}
d.node = process.version;
require("fs").writeFileSync(process.argv[2], JSON.stringify(d, null, 2));
console.log(d.rows.filter(r => r.off_site).map(r => r.route + " " + JSON.stringify(r.payload)).join("\n"));

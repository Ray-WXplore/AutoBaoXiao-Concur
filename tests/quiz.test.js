// Test only the pure offline grading functions; no browser or network access.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "dist", "AutoBaoXiao-quiz-1.html"),"utf8");
const code = html.split("<script>")[1].split("const el=id=>")[0];
const {exam, key, score} = vm.runInNewContext(code + "\n;({exam,key,score})", {TextEncoder});
assert.equal(exam, fs.readFileSync(path.join(root, "benchmark", "exam.md"),"utf8"));
const a = structuredClone(key.答案);
assert.equal(score(JSON.stringify(a)).points, 100);
a.Q09.待核查.reverse();
assert.equal(score(JSON.stringify(a)).pass, true);
a.Q06.可列++;
assert.equal(score(JSON.stringify(a)).points, 90);
assert.equal(score(JSON.stringify(a)).pass, true);
a.Q06.可列--;
a.Q10.S再提交次数++;
assert.equal(score(JSON.stringify(a)).pass, false);
assert.equal(score(JSON.stringify(a)).points, 90);
const input = JSON.stringify(a);
for (const bad of [input.replace('"Q01":','"Q01":{},"Q01":'),input.replace("17280","17280.0"),input.replace("17280","true"),"{}", "not JSON", input+" ".repeat(66000)]) {
  assert.throws(()=>score(bad));
}
if(process.argv[2]) console.log(score(fs.readFileSync(process.argv[2],"utf8")));
console.log("OK · quiz scoring, exact exam, thresholds and invalid inputs");

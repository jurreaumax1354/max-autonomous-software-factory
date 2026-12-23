// Test-only loader for the reviewed local Portal Git objects. No checkout or network.
import { execFileSync } from "node:child_process";
import { registerHooks, stripTypeScriptTypes } from "node:module";

const repo = process.argv[2];
const rev = "fbfe459d5741ca6438daa72f6dbee79652bea38f";
registerHooks({
  resolve(name, context, next) {
    if (name.startsWith("mii:") || (context.parentURL?.startsWith("mii:") && name.startsWith("."))) {
      return { shortCircuit: true, url: new URL(name.replace(/\.js$/, ".ts"), context.parentURL).href };
    }
    return next(name, context);
  },
  load(url, context, next) {
    if (!url.startsWith("mii:")) return next(url, context);
    const path = new URL(url).pathname.slice(1).replace(/(\/[^/.]+)$/, "$1.ts");
    let source = execFileSync("git", ["-C", repo, "show", rev + ":" + path], { encoding: "utf8" });
    // Import only the real hash function; staff JWT dependencies are outside this local test.
    if (path === "apps/worker/src/access.ts") {
      source = source.match(/export async function sha256\b[^]*?\n}/)[0];
    }
    return { shortCircuit: true, format: "module", source: path.endsWith(".json")
      ? "export default " + JSON.stringify(JSON.parse(source))
      : stripTypeScriptTypes(source, { mode: "transform" }) };
  },
});

export const { MiiLifecycle } = await import("mii:/apps/worker/src/mii-lifecycle.ts");
export const { executeMiiGraph } = await import("mii:/icvs/mii-execution.ts");

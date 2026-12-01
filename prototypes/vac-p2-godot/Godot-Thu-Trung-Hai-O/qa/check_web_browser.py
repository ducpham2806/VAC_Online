"""Smoke-test a local Godot Web export in sandboxed Chromium. Exit 0/1/2: pass/fail/not assessed."""

import argparse
import hashlib
import json
import shutil
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

# Record the game's own WebGL2 context and first nonempty draw on its canvas.
# A capability probe on a separate canvas is used only to diagnose missing WebGL2.
OBSERVE = """
(() => {
  const contexts = new WeakSet();
  const seen = { context: false, draw: false };
  window.__vacWebQA = seen;
  const getContext = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, ...options) {
    const result = getContext.call(this, type, ...options);
    if (this.id === 'canvas' && type === 'webgl2' && result) {
      contexts.add(result);
      seen.context = true;
    }
    return result;
  };
  if (!window.WebGL2RenderingContext) return;
  const proto = WebGL2RenderingContext.prototype;
  for (const [name, count] of [['drawArrays', 2], ['drawElements', 1],
      ['drawArraysInstanced', 2], ['drawElementsInstanced', 1], ['drawRangeElements', 3]]) {
    const draw = proto[name];
    proto[name] = function(...args) {
      const result = draw.apply(this, args);
      if (!seen.draw && contexts.has(this) && args[count] > 0 &&
          (!name.endsWith('Instanced') || args.at(-1) > 0)) seen.draw = true;
      return result;
    };
  }
})();
"""

READY = """() => {
  const c = document.querySelector('canvas#canvas');
  return c && c.width > 0 && c.height > 0 && !document.querySelector('#status') &&
    window.__vacWebQA.context && window.__vacWebQA.draw;
}"""


MISSING_WEBGL2 = (
    "Error\nThe following features required to run Godot projects on the Web are missing:\n"
    "WebGL2 - Check web browser configuration and hardware support"
)


class LocalExport(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def list_directory(self, path):
        self.send_error(404)
        return None


def run_view(browser, origin, width, height, args):
    result = dict(width=width, height=height, touch_emulated=width == 844,
                  status="FAIL", console_errors=[], page_errors=[], network_errors=[])
    context = browser.new_context(viewport={"width": width, "height": height},
                                  has_touch=result["touch_emulated"], service_workers="block")
    try:
        def restrict(route):
            url = urlsplit(route.request.url)
            if (url.scheme, url.netloc) == ("http", urlsplit(origin).netloc):
                route.continue_()
            else:
                result["network_errors"].append("Blocked external request")
                route.abort()

        context.route("**/*", restrict)
        context.add_init_script(script=OBSERVE)
        page = context.new_page()
        page.set_default_timeout(args.timeout_ms)
        page.on("console", lambda msg: result["console_errors"].append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda error: result["page_errors"].append(str(error)))
        page.on("requestfailed", lambda req: result["network_errors"].append(f"{req.url}: {req.failure}"))
        page.on("response", lambda res: result["network_errors"].append(f"{res.url}: {res.status}") if res.status >= 400 else None)
        page.goto(origin + "/index.html", wait_until="domcontentloaded")
        booted = False
        missing_webgl2 = False
        try:
            page.wait_for_function(READY, timeout=args.timeout_ms)
            booted = True
        except Exception as error:
            result["reason"] = str(error)
            missing_webgl2 = not page.evaluate("() => !!document.createElement('canvas').getContext('webgl2')")
        result["bootstrap"] = page.evaluate("""() => ({
          ...window.__vacWebQA, status_removed: !document.querySelector('#status'),
          viewport_size: [innerWidth, innerHeight],
          notice: document.querySelector('#status-notice')?.textContent || '',
          canvas_size: [document.querySelector('#canvas')?.width, document.querySelector('#canvas')?.height]
        })""")
        name = f"{width}x{height}.png"
        page.screenshot(path=str(args.evidence / name), timeout=args.timeout_ms)
        result["screenshot"] = name
        if result["bootstrap"]["viewport_size"] != [width, height]:
            result.update(status="FAIL", reason="Chromium viewport differs from the requested size")
        elif (result["page_errors"] or result["network_errors"]
              or any(not missing_webgl2 or msg.strip() != MISSING_WEBGL2 for msg in result["console_errors"])):
            result.update(status="FAIL", reason="Browser errors during bootstrap or capture")
        elif missing_webgl2:
            result.update(status="NOT_ASSESSED", reason="WebGL2 unavailable in this Chromium context")
        elif booted:
            result["status"] = "PASS"
    except Exception as error:
        result.update(status="FAIL", reason=str(error))
    finally:
        context.close()
    return result


def run(args, report):
    for filename in ("index.html", "index.js", "index.wasm", "index.pck", "p2-engine.js"):
        path = args.export / filename
        if path.stat().st_size == 0:
            raise ValueError(f"Empty export file: {filename}")
        with path.open("rb") as stream:
            report["sha256"][filename] = hashlib.file_digest(stream, "sha256").hexdigest()
    if args.chromium and not Path(args.chromium).is_file():
        report.update(status="NOT_ASSESSED", reason="Specified Chromium executable is missing")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        report.update(status="NOT_ASSESSED", reason=str(error))
        return 2
    with sync_playwright() as playwright:
        executable = args.chromium
        if not executable and not Path(playwright.chromium.executable_path).is_file():
            executable = shutil.which("chromium")
        if not executable and Path(playwright.chromium.executable_path).is_file():
            executable = playwright.chromium.executable_path
        try:
            browser = playwright.chromium.launch(executable_path=executable, chromium_sandbox=True,
                                                  headless=True, timeout=args.timeout_ms)
        except Exception as error:
            report.update(status="NOT_ASSESSED", reason=f"Sandboxed Chromium launch unavailable: {error}")
            return 2
        try:
            report["browser_version"] = browser.version
            handler = partial(LocalExport, directory=args.export)
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                origin = f"http://127.0.0.1:{server.server_port}"
                threading.Thread(target=server.serve_forever, daemon=True).start()
                try:
                    for width, height in [(1280, 720), (844, 390)]:
                        report["viewports"].append(run_view(browser, origin, width, height, args))
                finally:
                    server.shutdown()
        finally:
            browser.close()
    states = [item["status"] for item in report["viewports"]]
    report["status"] = "FAIL" if "FAIL" in states else "NOT_ASSESSED" if "NOT_ASSESSED" in states else "PASS"
    return {"PASS": 0, "FAIL": 1, "NOT_ASSESSED": 2}[report["status"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--source-ref", required=True, help="Caller-supplied source revision of this export")
    parser.add_argument("--chromium", help="Chromium executable (default: Playwright or system Chromium)")
    parser.add_argument("--timeout-ms", type=int, default=30000)
    args = parser.parse_args()
    if args.timeout_ms <= 0:
        parser.error("--timeout-ms must be positive")
    args.evidence.mkdir(parents=True, exist_ok=True)
    if any(args.evidence.iterdir()):
        parser.error("evidence directory must be empty")
    report = dict(status="FAIL", source_ref_supplied=args.source_ref, sha256={}, viewports=[],
                  scope="Local boot and game-canvas WebGL2 draw. Kitchen/inventory clicks, visual acceptance and devices outside this check.")
    try:
        code = run(args, report)
    except Exception as error:
        report.update(status="FAIL", reason=str(error))
        code = 1
    path = args.evidence / "browser.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status']}: {path}")
    return code


if __name__ == "__main__":
    sys.exit(main())

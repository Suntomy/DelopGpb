import io, re, sys

p = "global-pilgrim/index.html"
src = io.open(p, encoding="utf-8").read()
orig = src

# ---------------------------------------------------------------- 1. CSS
CSS = r"""
/* ---------------------------- ConsoleNinja ---------------------------- */
.ninja-hero{display:grid;grid-template-columns:auto 1fr auto;gap:16px;align-items:center;
  background:linear-gradient(135deg,#eef4ff,#f8fbff 55%,#eefbf6);border:1px solid #dbe6fb;
  border-radius:18px;padding:18px 20px;margin-bottom:14px}
@media(max-width:820px){.ninja-hero{grid-template-columns:auto 1fr;gap:12px}.ninja-hero .row{grid-column:1/-1}}
.robot{width:54px;height:54px;border-radius:16px;background:#fff;border:1px solid #dbe6fb;
  display:grid;place-items:center;font-size:26px;box-shadow:0 10px 24px -18px #2f6bff}
.robot.scan{animation:pulseBot 1.1s ease-in-out infinite}
@keyframes pulseBot{0%,100%{box-shadow:0 0 0 0 rgba(47,107,255,.34)}50%{box-shadow:0 0 0 12px rgba(47,107,255,0)}}
.ninja-hero h2{margin:0;font-size:17px;display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.ninja-hero p{margin:4px 0 0;font-size:12.5px;color:var(--muted);max-width:70ch}
.bot-pill{display:inline-flex;align-items:center;gap:6px;font-size:10.5px;font-weight:800;
  letter-spacing:.05em;text-transform:uppercase;padding:4px 9px;border-radius:999px;
  background:#eaf1ff;color:#2456e0;border:1px solid #d3e0ff}
.bot-pill i{width:6px;height:6px;border-radius:50%;background:#0a9b6c;display:block}
.bot-pill.busy{background:#fff5e6;color:#a06a00;border-color:#ffe2b3}
.bot-pill.busy i{background:#e0a300;animation:blink .8s infinite}
@keyframes blink{50%{opacity:.25}}
.ninja-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:14px}
@media(max-width:1000px){.ninja-grid{grid-template-columns:1fr}}
.find{display:grid;grid-template-columns:auto 1fr auto;gap:10px;align-items:start;
  padding:11px 12px;border:1px solid var(--line);border-radius:11px;background:#fff;margin-bottom:8px}
.find b{font-size:12.8px;display:block;line-height:1.35}
.find span.d{font-size:11.8px;color:var(--muted);display:block;margin-top:2px}
.find .fix{font-size:10.5px;color:#0a7a55;font-weight:800;text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.find .fix.manual{color:#8b98ad}
.sev{font-size:9.5px;font-weight:800;letter-spacing:.07em;padding:3px 7px;border-radius:6px;text-transform:uppercase;margin-top:1px}
.sev.high{background:#ffecec;color:#c62828}
.sev.med{background:#fff6e5;color:#a06a00}
.sev.low{background:#eef4ff;color:#2456e0}
.ninja-log{background:#0b1220;border-radius:12px;padding:12px 14px;height:286px;overflow:auto;
  font:11.5px/1.75 ui-monospace,SFMono-Regular,Menlo,monospace;color:#c9d6ea}
.ninja-log .n{display:block;white-space:pre-wrap;word-break:break-word}
.ninja-log .t{color:#66799a;margin-right:8px}
.ninja-log .ok{color:#5be3a8}.ninja-log .warn{color:#ffcf6b}
.ninja-log .err{color:#ff9494}.ninja-log .act{color:#8fb4ff}
.intg-row{display:flex;justify-content:space-between;gap:12px;padding:9px 0;
  border-bottom:1px dashed #e8eef8;font-size:12.3px;color:var(--muted)}
.intg-row:last-of-type{border:0}
.intg-row b{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;color:#0b1220;text-align:right}
.lock-chip{display:inline-flex;align-items:center;gap:5px;font-size:10px;font-weight:800;
  padding:3px 8px;border-radius:999px;background:#e7f8f1;color:#0a7a55;border:1px solid #c9efdf;letter-spacing:.03em}
.lock-chip.off{background:#ffecec;color:#c62828;border-color:#ffd3d3}
"""
assert src.count("\n</style>") == 1
src = src.replace("\n</style>", CSS + "\n</style>", 1)

# ---------------------------------------------------------------- 2. nav item
nav_old = '      <button class="nav-item" data-view="networks"><span class="ni">\u2601</span> Networks</button>\n'
assert nav_old in src, "nav anchor missing"
nav_new = nav_old + '      <button class="nav-item" data-view="ninja"><span class="ni">\u2699</span> ConsoleNinja <span class="pill" id="ninjaPillNav">BOT</span></button>\n'
src = src.replace(nav_old, nav_new, 1)

# ---------------------------------------------------------------- 3. view section
VIEW = r"""      <!-- CONSOLENINJA -->
      <section class="view" data-view="ninja">
        <div class="ninja-hero">
          <div class="robot" id="ninjaRobot">&#129302;</div>
          <div>
            <h2>ConsoleNinja <span class="bot-pill" id="ninjaPill"><i></i> standby</span></h2>
            <p id="ninjaScope">Autonomous repair robot. Scope: <b>this platform and the projects deployed inside it</b> &mdash; external sites are never touched. It scans, corrects and redeploys, and keeps the platform source read-only.</p>
          </div>
          <div class="row">
            <button class="btn sm" id="ninjaScan">Run check</button>
            <button class="btn sm primary" id="ninjaFix">Auto-correct &amp; redeploy</button>
          </div>
        </div>

        <div class="grid g4" style="margin-bottom:14px">
          <div class="kpi">
            <div class="k-top"><span class="k-ico">&#9678;</span> Checks run</div>
            <div class="k-val" id="nkChecks">0</div>
            <div class="k-foot">continuous watchdog</div>
          </div>
          <div class="kpi">
            <div class="k-top"><span class="k-ico">!</span> Open issues</div>
            <div class="k-val" id="nkOpen">0</div>
            <div class="k-foot" id="nkOpenFoot">all clear</div>
          </div>
          <div class="kpi">
            <div class="k-top"><span class="k-ico">&#10003;</span> Auto-fixed</div>
            <div class="k-val" id="nkFixed">0</div>
            <div class="k-foot">patches applied</div>
          </div>
          <div class="kpi">
            <div class="k-top"><span class="k-ico">&#128274;</span> Integrity</div>
            <div class="k-val" id="nkIntg" style="font-size:19px">valid</div>
            <div class="k-foot" id="nkTamper">0 tamper attempts</div>
          </div>
        </div>

        <div class="ninja-grid">
          <div class="card">
            <div class="between" style="margin-bottom:10px">
              <b style="font-size:13px">Diagnostics</b>
              <span class="small muted" id="nkLast">never run</span>
            </div>
            <div id="ninjaFindings"><div class="empty">Run a check to scan the platform and its deployments.</div></div>
          </div>
          <div>
            <div class="card" style="margin-bottom:14px">
              <div class="between" style="margin-bottom:8px">
                <b style="font-size:13px">Robot console</b>
                <span class="small muted">gp-ninja</span>
              </div>
              <div class="ninja-log" id="ninjaLog"></div>
            </div>
            <div class="card">
              <div class="between" style="margin-bottom:6px">
                <b style="font-size:13px">Source protection</b>
                <span class="lock-chip" id="nkLockChip">&#128274; locked</span>
              </div>
              <div class="intg-row"><span>Build signature</span><b id="nkSig">&mdash;</b></div>
              <div class="intg-row"><span>Protected assets</span><b>index.html &middot; core runtime &middot; design system</b></div>
              <div class="intg-row"><span>Tamper attempts blocked</span><b id="nkTamper2">0</b></div>
              <div class="intg-row"><span>Editor write access</span><b id="nkWrite">project files only</b></div>
              <div class="row" style="margin-top:10px">
                <button class="btn sm" id="ninjaVerify">Verify integrity</button>
                <button class="btn sm" id="ninjaLock">Re-lock source</button>
              </div>
            </div>
          </div>
        </div>
      </section>

"""
anchor = '      <section class="view" data-view="wallet">'
assert anchor in src, "wallet anchor missing"
src = src.replace(anchor, VIEW + anchor, 1)

# ---------------------------------------------------------------- 4. editor lock chip
pane_old = '              <span class="small muted" id="cursorInfo">Ln 1, Col 1</span>\n'
assert pane_old in src
pane_new = pane_old + '              <span class="lock-chip" id="srcLock" title="Platform source is read-only">&#128274; protected</span>\n'
src = src.replace(pane_old, pane_new, 1)

# ---------------------------------------------------------------- 5. JS module
JS = r"""
  /* ============================ ConsoleNinja ============================ */
  const NINJA_CORE_PATHS = ["core/", "platform/", "_platform/"];
  const Ninja = (function () {
    const SCOPE_LABEL = "this platform + deployments hosted here";
    const MAX_DEPLOY_GB = 25;
    let live = [];
    let touched = {};
    let busy = false;

    function st() {
      if (!S.ninja || typeof S.ninja !== "object") S.ninja = {};
      const n = S.ninja;
      if (typeof n.checks !== "number") n.checks = 0;
      if (typeof n.fixed !== "number") n.fixed = 0;
      if (typeof n.tampers !== "number") n.tampers = 0;
      if (typeof n.lastScan !== "number") n.lastScan = 0;
      if (typeof n.sig !== "string") n.sig = "";
      if (typeof n.locked !== "boolean") n.locked = true;
      if (!Array.isArray(n.log)) n.log = [];
      if (!Array.isArray(n.findings)) n.findings = [];
      return n;
    }
    function hash(str) {
      let h = 0x811c9dc5;
      for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
      return ("00000000" + h.toString(16)).slice(-8);
    }
    function nlog(kind, msg) {
      const n = st();
      n.log.push({ t: now(), kind: kind, msg: msg });
      if (n.log.length > 140) n.log = n.log.slice(-140);
      save(); renderLog();
    }
    function coreHash() {
      const s = document.getElementById("gpStyle"), c = document.getElementById("gpCore");
      if (!s || !c) return "";
      return hash(s.textContent + "|" + c.textContent);
    }
    function verify() {
      const n = st(), h = coreHash();
      if (!h) return { ok: false, sig: "\u2014", reason: "core assets missing" };
      if (!n.sig) { n.sig = h; save(); return { ok: true, sig: h }; }
      return h === n.sig ? { ok: true, sig: h } : { ok: false, sig: h, reason: "signature mismatch" };
    }
    function isLocked(path) {
      const p = String(path || "").toLowerCase();
      return NINJA_CORE_PATHS.some(function (x) { return p.indexOf(x) === 0; });
    }
    function syntaxOk(code) {
      if (/^\s*(import|export)\s/m.test(code)) return true;
      try { new Function(code); return true; } catch (e1) {
        try { new Function("return (async()=>{" + code + "\n})"); return true; } catch (e2) { return false; }
      }
    }
    function braceDelta(css) {
      const s = String(css)
        .replace(/\/\*[\s\S]*?\*\//g, "")
        .replace(/"(?:\\.|[^"\\])*"/g, '""')
        .replace(/'(?:\\.|[^'\\])*'/g, "''");
      let d = 0;
      for (let i = 0; i < s.length; i++) { if (s[i] === "{") d++; else if (s[i] === "}") d--; }
      return d;
    }

    /* ------------------------------ scan ------------------------------ */
    function scan() {
      const out = [];
      function add(sev, area, title, detail, fix) {
        out.push({ sev: sev, area: area, title: title, detail: detail, fix: fix || null });
      }

      /* platform shell — the web itself */
      ["#cover", "#app", "#sbNav", ".views"].forEach(function (sel) {
        if (!document.querySelector(sel)) add("high", "platform", "Missing core node " + sel, "The workspace shell is incomplete and cannot render.", function () { location.reload(); });
      });
      ["overview", "projects", "editor", "deployments", "terminal", "networks", "ninja", "wallet", "customers"].forEach(function (v) {
        if (!document.querySelector('[data-view="' + v + '"]')) add("high", "platform", "View '" + v + "' missing", "A navigation target does not exist in the DOM.", function () { location.reload(); });
      });
      const cs = getComputedStyle(document.documentElement);
      if (!cs.getPropertyValue("--brand").trim()) add("med", "design", "Design token --brand missing", "Brand colour fell back to the browser default.", function () { document.documentElement.style.setProperty("--brand", "#2f6bff"); });
      if (window.GP && !Object.isFrozen(window.GP)) add("high", "security", "Public API is writable", "Third-party code could override the deploy or withdraw hooks.", function () { Object.freeze(window.GP); });
      if (!S.admin || typeof S.admin.balance !== "number" || isNaN(S.admin.balance)) add("high", "state", "Administrator state corrupt", "The balance record is not a finite number.", function () { S.admin = S.admin || {}; S.admin.balance = Number(S.admin.balance) || 0; S.admin.rate = Number(S.admin.rate) || RATE_PER_SECOND; save(); paintLive(); });
      const seen = {}, dups = [];
      $$("[id]").forEach(function (el) { if (seen[el.id]) dups.push(el.id); seen[el.id] = 1; });
      if (dups.length) add("low", "platform", "Duplicate element ids", dups.slice(0, 5).join(", "), null);
      const sig = verify();
      if (!sig.ok) add("high", "security", "Build signature mismatch", "Loaded source does not match the signed build (" + sig.sig + ").", function () { location.reload(); });

      /* projects hosted here — only what this session may see */
      myProjects().forEach(function (p) {
        const f = p.files || {};
        const idxKey = f["index.html"] != null ? "index.html" : (f["Index.html"] != null ? "Index.html" : null);
        if (!idxKey) {
          add("high", "project:" + p.name, "No entry point", "Project has no index.html, so it cannot be served.", function () {
            p.files["index.html"] = TPL_BLANK["index.html"]; p.updated = now(); touched[p.id] = 1; save();
          });
        } else {
          const html = String(f[idxKey]);
          if (!/<title[^>]*>/i.test(html)) add("med", "project:" + p.name, "Missing <title>", "Tabs and search results show an empty title.", function () {
            p.files[idxKey] = html.replace(/<head([^>]*)>/i, "<head$1>\n  <title>" + esc(p.name) + "</title>"); p.updated = now(); touched[p.id] = 1; save();
          });
          if (!/<\/body>/i.test(html)) add("med", "project:" + p.name, "Unclosed <body>", "Markup is truncated before the body closes.", function () {
            p.files[idxKey] = html + "\n</body>\n</html>"; p.updated = now(); touched[p.id] = 1; save();
          });
          else if (!/<\/html>/i.test(html)) add("low", "project:" + p.name, "Unclosed <html>", "The document end tag is missing.", function () {
            p.files[idxKey] = html + "\n</html>"; p.updated = now(); touched[p.id] = 1; save();
          });
          const refs = html.match(/(?:href|src)\s*=\s*["'][^"']+["']/gi) || [];
          refs.forEach(function (r) {
            const m = r.match(/["']([^"']+)["']/);
            if (!m) return;
            const ref = m[1];
            if (/^(https?:|data:|mailto:|#|\/\/)/i.test(ref)) return;
            const key = ref.replace(/^\.?\//, "").split("?")[0];
            if (!key || f[key] != null) return;
            if (!/\.(css|js|mjs|png|jpe?g|svg|webp|ico|json|txt|woff2?)$/i.test(key)) return;
            add("med", "project:" + p.name, "Broken asset reference", key + " is linked but missing from the project.", function () {
              p.files[key] = /\.(css|js|mjs)$/i.test(key) ? "/* created by ConsoleNinja */" : "";
              p.updated = now(); touched[p.id] = 1; save();
            });
          });
        }
        Object.keys(f).forEach(function (k) {
          const code = String(f[k]);
          if (/\.js$/i.test(k)) {
            if (/<\/script>/i.test(code)) add("high", "project:" + p.name, "Literal </script> in " + k, "This closes the host script tag and breaks the page.", function () {
              p.files[k] = code.replace(/<\/script>/gi, "<\\/script>"); p.updated = now(); touched[p.id] = 1; save();
            });
            else if (!syntaxOk(code)) add("high", "project:" + p.name, "JavaScript syntax error in " + k, "The bundle fails to parse, so the page ships broken.", function () {
              const bk = "_ninja_backup_" + k;
              if (p.files[bk] == null) p.files[bk] = code;
              p.files[k] = "/* ConsoleNinja quarantined a syntax error in " + k + ". Original kept at " + bk + " */\n";
              p.updated = now(); touched[p.id] = 1; save();
            });
          }
          if (/\.css$/i.test(k)) {
            const d = braceDelta(code);
            if (d > 0) add("med", "project:" + p.name, "Unbalanced CSS braces in " + k, d + " closing brace(s) missing \u2014 later rules are dropped.", function () {
              p.files[k] = code + "\n" + new Array(d + 1).join("}"); p.updated = now(); touched[p.id] = 1; save();
            });
          }
        });
      });

      /* deployments */
      const isAdmin = S.session && S.session.role === "admin";
      const deps = isAdmin ? S.deployments : S.deployments.filter(function (d) { return S.session && d.owner === S.session.id; });
      deps.forEach(function (d) {
        if (d.size > MAX_DEPLOY_GB) add("high", "deploy:" + d.id, "Deployment exceeds 25 GB", d.project + " is " + d.size + " GB; the pipeline limit is 25 GB.", null);
        if (!S.projects.some(function (p) { return p.name === d.project; })) add("low", "deploy:" + d.id, "Orphan deployment", d.project + " no longer exists in this workspace.", null);
        if (d.status === "failed" || d.status === "error") add("high", "deploy:" + d.id, "Failed deployment", d.project + " never reached production.", function () {
          const p = S.projects.find(function (x) { return x.name === d.project; });
          if (p) deployProject(p.id);
        });
      });

      return out;
    }

    /* ---------------------------- rendering ---------------------------- */
    function renderLog() {
      const box = $("#ninjaLog");
      if (!box) return;
      const logs = st().log.slice(-80);
      box.innerHTML = logs.length
        ? logs.map(function (l) {
            return "<span class='n " + l.kind + "'><span class='t'>" + time(l.t) + "</span>" + esc(l.msg) + "</span>";
          }).join("")
        : "<span class='n'>ConsoleNinja idle \u2014 run a check.</span>";
      box.scrollTop = box.scrollHeight;
    }
    function renderFindings() {
      const box = $("#ninjaFindings");
      if (!box) return;
      const list = live.length ? live : st().findings;
      if (!list.length) {
        box.innerHTML = "<div class='empty'>No issues found. The platform and its deployments are clean.</div>";
        return;
      }
      box.innerHTML = list.map(function (f) {
        return "<div class='find'><span class='sev " + f.sev + "'>" + f.sev + "</span><div><b>" + esc(f.title) +
          "</b><span class='d'>" + esc(f.area) + " \u2014 " + esc(f.detail) + "</span></div><span class='fix" +
          (f.fixable ? "" : " manual") + "'>" + (f.fixable ? "auto-fix" : "manual") + "</span></div>";
      }).join("");
    }
    function render() {
      const n = st();
      const list = live.length ? live : n.findings;
      const open = list.filter(function (f) { return f.sev !== "ok"; }).length;
      function set(id, v) { const e = $("#" + id); if (e) e.textContent = v; }
      set("nkChecks", n.checks);
      set("nkOpen", open);
      set("nkFixed", n.fixed);
      set("nkTamper", n.tampers + " tamper attempt" + (n.tampers === 1 ? "" : "s"));
      set("nkTamper2", n.tampers);
      set("nkLast", n.lastScan ? "last check " + time(n.lastScan) : "never run");
      const v = verify();
      set("nkIntg", v.ok ? "valid" : "tampered");
      set("nkSig", v.sig || "\u2014");
      set("nkWrite", n.locked ? "project files only" : "unrestricted");
      set("nkOpenFoot", open ? "needs attention" : "all clear");
      const chip = $("#nkLockChip");
      if (chip) { chip.innerHTML = (n.locked ? "\u{1F512} locked" : "\u{1F513} unlocked"); chip.className = "lock-chip" + (n.locked ? "" : " off"); }
      renderFindings(); renderLog();
    }

    /* ------------------------------ run ------------------------------ */
    function run(opts) {
      opts = opts || {};
      if (busy) return 0;
      busy = true;
      const n = st();
      const pill = $("#ninjaPill"), robot = $("#ninjaRobot");
      if (pill) { pill.className = "bot-pill busy"; pill.innerHTML = "<i></i> scanning"; }
      if (robot) robot.classList.add("scan");
      n.checks++;
      if (!opts.quiet) nlog("act", "Scanning " + SCOPE_LABEL + " \u2026");
      let findings = scan();
      live = findings.map(function (f) { return { sev: f.sev, area: f.area, title: f.title, detail: f.detail, fixable: !!f.fix, fix: f.fix }; });
      n.findings = live.map(function (f) { return { sev: f.sev, area: f.area, title: f.title, detail: f.detail, fixable: f.fixable }; });
      if (findings.length) {
        const high = findings.filter(function (f) { return f.sev === "high"; }).length;
        nlog("warn", findings.length + " finding(s) \u00b7 " + high + " high severity");
      } else if (!opts.quiet) {
        nlog("ok", "No issues found \u00b7 platform and deployments healthy");
      }
      if (opts.fix) {
        const fixable = findings.filter(function (f) { return f.fix; });
        fixable.forEach(function (f) {
          try { f.fix(); n.fixed++; nlog("ok", "Fixed: " + f.title + " (" + f.area + ")"); }
          catch (e) { nlog("err", "Fix failed: " + f.title); }
        });
        if (fixable.length) {
          save();
          if (typeof renderAll === "function") renderAll();
          findings = scan();
          live = findings.map(function (f) { return { sev: f.sev, area: f.area, title: f.title, detail: f.detail, fixable: !!f.fix, fix: f.fix }; });
          n.findings = live.map(function (f) { return { sev: f.sev, area: f.area, title: f.title, detail: f.detail, fixable: f.fixable }; });
          nlog("ok", "Re-check complete \u00b7 " + findings.length + " remaining");
        }
      }
      n.lastScan = now();
      save(); render();
      if (pill) { pill.className = "bot-pill"; pill.innerHTML = "<i></i> " + (findings.length ? "attention" : "healthy"); }
      if (robot) robot.classList.remove("scan");
      busy = false;
      if (opts.deploy) {
        const ids = Object.keys(touched);
        touched = {};
        if (ids.length) {
          nlog("act", "Redeploying " + ids.length + " corrected project(s) through the pipeline \u2026");
          ids.forEach(function (id) {
            const p = S.projects.find(function (x) { return x.id === id; });
            if (p) deployProject(p.id);
          });
        } else {
          nlog("warn", "Nothing to redeploy \u2014 no corrections were applied");
        }
      }
      return findings.length;
    }

    /* --------------------------- protection --------------------------- */
    function watch() {
      if (!window.MutationObserver) return;
      let reloading = false;
      const obs = new MutationObserver(function (muts) {
        let foreign = 0;
        muts.forEach(function (m) {
          if (m.addedNodes) m.addedNodes.forEach(function (nd) {
            if (nd.nodeType === 1 && nd.tagName === "SCRIPT" && !nd.src && nd.id !== "gpCore" && !nd.dataset.gp) {
              nd.remove(); foreign++;
            }
          });
          if (m.removedNodes) m.removedNodes.forEach(function (nd) {
            if (nd.nodeType === 1 && (nd.id === "app" || nd.id === "cover")) {
              nlog("err", "Core node #" + nd.id + " was removed \u2014 restoring the workspace");
              if (!reloading) { reloading = true; setTimeout(function () { location.reload(); }, 900); }
            }
          });
        });
        if (foreign) {
          st().tampers += foreign; save();
          nlog("warn", "Blocked " + foreign + " injected script(s) \u2014 outside ConsoleNinja scope");
          render();
        }
      });
      obs.observe(document.documentElement, { childList: true, subtree: true });

      const styleEl = document.getElementById("gpStyle");
      if (styleEl) {
        const snap = styleEl.textContent;
        setInterval(function () {
          if (styleEl.textContent !== snap) {
            styleEl.textContent = snap;
            st().tampers++; save();
            nlog("warn", "Design system restored after an external edit");
            render();
          }
        }, 4000);
      }
    }
    function lock(on) {
      const n = st();
      const want = on !== false;
      if (want === false && (!S.session || S.session.role !== "admin")) {
        n.locked = true; save(); render();
        nlog("warn", "Only the administrator can unlock the source");
        return false;
      }
      n.locked = want; save(); render();
      nlog(n.locked ? "ok" : "warn", n.locked ? "Source locked \u2014 core paths are read-only in the editor" : "Source unlocked by owner override");
      return n.locked;
    }
    function status() {
      const n = st(), v = verify();
      return "ConsoleNinja \u00b7 scope=" + SCOPE_LABEL + " \u00b7 checks=" + n.checks + " \u00b7 fixed=" + n.fixed +
        " \u00b7 tamper=" + n.tampers + " \u00b7 lock=" + (n.locked ? "on" : "off") + " \u00b7 signature=" + (v.sig || "\u2014");
    }

    function init() {
      const b1 = $("#ninjaScan"), b2 = $("#ninjaFix"), b3 = $("#ninjaVerify"), b4 = $("#ninjaLock");
      if (b1) b1.onclick = function () { const n = run({ fix: false }); toast("ConsoleNinja: " + (n ? n + " issue(s) found." : "all clear."), n ? "info" : "ok"); };
      if (b2) b2.onclick = function () { run({ fix: true, deploy: true }); toast("ConsoleNinja corrected and redeployed.", "ok"); };
      if (b3) b3.onclick = function () {
        const v = verify();
        if (v.ok) { toast("Integrity valid \u00b7 " + v.sig, "ok"); nlog("ok", "Integrity verified \u00b7 signature " + v.sig); }
        else { st().tampers++; save(); toast("Tampering detected \u2014 source does not match the signed build.", "err"); nlog("err", "Integrity failure \u00b7 " + v.reason); }
        render();
      };
      if (b4) b4.onclick = function () { lock(true); toast("Platform source re-locked.", "ok"); };
      watch(); render();
      setTimeout(function () { if (S.session) run({ fix: true, quiet: true }); }, 2600);
      setInterval(function () { if (S.session && !busy) run({ fix: true, quiet: true }); }, 90000);
    }

    return { init: init, run: run, scan: scan, verify: verify, render: render, lock: lock, status: status, isLocked: isLocked, log: nlog };
  })();
"""

anchor_js = "  /* ---------------------------- public API ---------------------------- */"
assert anchor_js in src
src = src.replace(anchor_js, JS + "\n" + anchor_js, 1)

# ---------------------------------------------------------------- 6. router
src = src.replace(
    '    networks: ["Networks", "External providers and deployment targets"],',
    '    networks: ["Networks", "External providers and deployment targets"],\n    ninja: ["ConsoleNinja", "Self-healing robot \u00b7 scoped to this platform"],',
    1)
src = src.replace(
    '    if (v === "networks") renderNetworks();',
    '    if (v === "networks") renderNetworks();\n    if (v === "ninja") Ninja.render();',
    1)

# ---------------------------------------------------------------- 7. editor lock
src = src.replace(
    '    area.value = p.files[path] != null ? p.files[path] : "";\n    $("#openFileName").textContent = path;\n    syncGutter();',
    '    area.value = p.files[path] != null ? p.files[path] : "";\n    area.readOnly = Ninja.isLocked(path);\n    const lk = $("#srcLock");\n    if (lk) { lk.innerHTML = area.readOnly ? "\\u{1F512} read-only" : "\\u{1F512} protected"; lk.className = "lock-chip" + (area.readOnly ? " off" : ""); }\n    $("#openFileName").textContent = path;\n    syncGutter();',
    1)
src = src.replace(
    '  function saveCurrentFile() {\n    const p = project();\n    if (!p || !currentFile) return;',
    '  function saveCurrentFile() {\n    const p = project();\n    if (!p || !currentFile) return;\n    if (Ninja.isLocked(currentFile)) { toast("Protected path \u2014 platform source is read-only.", "err"); return; }',
    1)

# ---------------------------------------------------------------- 8. terminal command
src = src.replace(
    '    if (cmd === "rate") {',
    '''    if (cmd === "ninja") {
      const sub = (args[0] || "status").toLowerCase();
      if (sub === "scan") { const n = Ninja.run({ fix: false }); log("ok", "ninja", "scan complete \\u00b7 " + n + " finding(s)"); return; }
      if (sub === "fix") { const n = Ninja.run({ fix: true }); log("ok", "ninja", "auto-correct complete \\u00b7 " + n + " remaining"); return; }
      if (sub === "deploy") { Ninja.run({ fix: true, deploy: true }); log("ok", "ninja", "corrected projects redeployed"); return; }
      if (sub === "lock") { Ninja.lock(true); log("ok", "ninja", "source locked"); return; }
      if (sub === "integrity") { const v = Ninja.verify(); log(v.ok ? "ok" : "err", "ninja", v.ok ? "signature valid \\u00b7 " + v.sig : "signature mismatch \\u00b7 " + v.sig); return; }
      log("info", "ninja", Ninja.status());
      return;
    }
    if (cmd === "rate") {''',
    1)

# ---------------------------------------------------------------- 9. help text
src = src.replace(
    'help: "commands: help, whoami, balance, rate <n>, deploy <project>, users, traffic, withdraw <amount>, clear, lock",',
    'help: "commands: help, whoami, balance, rate <n>, deploy <project>, ninja [scan|fix|deploy|integrity|lock], users, traffic, withdraw <amount>, clear, lock",',
    1)

# ---------------------------------------------------------------- 10. public API + boot
src = src.replace(
    '    withdraw: doWithdraw\n  };',
    '    withdraw: doWithdraw,\n    ninja: Ninja\n  };\n  try { Object.freeze(window.GP); } catch (e) {}',
    1)
src = src.replace(
    '  /* ---------------------------- boot ---------------------------- */\n  bind();',
    '  /* ---------------------------- boot ---------------------------- */\n  bind();\n  Ninja.init();',
    1)

# ---------------------------------------------------------------- 11. ids on core assets
src = src.replace("<style>", '<style id="gpStyle">', 1)
# main script tag: the last <script> before the closing </body>
idx = src.rfind("<script>")
assert idx != -1
src = src[:idx] + '<script id="gpCore">' + src[idx + len("<script>"):]

io.open(p, "w", encoding="utf-8").write(src)
print("patched", len(orig), "->", len(src))

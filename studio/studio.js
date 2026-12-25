const $ = (id) => document.getElementById(id);
const editor = $("editor");
const consoleBox = $("console");
let pyodide = null;
let runtimePromise = null;
let mediaItems = [];
let activeVideo = null;
let exportFrame = 0;

function log(text) { consoleBox.textContent += "\n" + text; consoleBox.scrollTop = consoleBox.scrollHeight; }
function setState(text, ready=false) {
  $("runtime-state").textContent = text;
  $("runtime-state").classList.toggle("ready", ready);
}

async function loadRuntime() {
  if (pyodide) return pyodide;
  if (runtimePromise) return runtimePromise;
  setState("Loading runtime…");
  runtimePromise = (async () => {
    if (typeof loadPyodide !== "function") throw new Error("Pyodide did not load. Check the connection and reload Studio.");
    const runtime = await loadPyodide();
    const root = "/home/pyodide/empmontag";
    runtime.FS.mkdirTree(root);
    for (const file of ["__init__.py", "lexer.py", "parser.py", "interpreter.py"]) {
      const response = await fetch("/empmontag/" + file, {cache:"no-store"});
      if (!response.ok) throw new Error("Runtime file unavailable (" + response.status + "): " + file + ". Reload Studio and try again.");
      runtime.FS.writeFile(root + "/" + file, await response.text());
    }
    runtime.runPython("import sys, importlib; sys.path.insert(0, '/home/pyodide'); importlib.invalidate_caches()");
    runtime.globals.set("__emp_smoke_source", 'let title = "Empmontag Studio"\nprint("Welcome to " + title)\nprint("مرحباً بالعالم")\n\nfn add(a, b) {\n    return a + b\n}\n\nprint("20 + 22 = " + str(add(20, 22)))');
    const smoke = runtime.runPython(`
import io
from empmontag.interpreter import Interpreter
_capture = io.StringIO()
Interpreter(output=lambda line: _capture.write(str(line) + "\\n")).run(__emp_smoke_source)
_capture.getvalue()
`);
    const smokeText = smoke.toString();
    smoke.destroy && smoke.destroy();
    const expected = ["Welcome to Empmontag Studio", "مرحباً بالعالم", "20 + 22 = 42"];
    if (!expected.every((line, index) => smokeText.split("\\n")[index] === line)) {
      throw new Error("Empmontag runtime self-test failed. Expected: " + expected.join(" | ") + " · Received: " + smokeText);
    }
    pyodide = runtime;
    setState("Runtime ready · on device", true);
    return runtime;
  })();
  try {
    return await runtimePromise;
  } catch (error) {
    pyodide = null;
    runtimePromise = null;
    setState("Runtime unavailable · retry");
    throw error;
  }
}

$("run-code").addEventListener("click", async () => {
  $("run-code").disabled = true;
  consoleBox.textContent = "Starting Empmontag…";
  try {
    const runtime = await loadRuntime();
    runtime.globals.set("__emp_source", editor.value);
    const output = runtime.runPython(`
import io, traceback
from empmontag.interpreter import Interpreter
_capture = io.StringIO()
try:
    _engine = Interpreter(output=lambda line: _capture.write(str(line) + "\\n"))
    _engine.run(__emp_source)
    _capture.getvalue()
except BaseException:
    "__EMP_ERROR__\\n" + traceback.format_exc()
`);
    const outputText = output.toString();
    output.destroy && output.destroy();
    if (outputText.startsWith("__EMP_ERROR__")) throw new Error(outputText.slice("__EMP_ERROR__".length).trim());
    consoleBox.textContent = outputText || "(Program finished with no output.)";
    log("✓ Finished locally.");
  } catch (error) {
    const detail = error && (error.message || error.stack) ? (error.message || error.stack) : String(error);
    consoleBox.textContent = "✕ Empmontag execution failed\n" + detail;
    consoleBox.scrollTop = consoleBox.scrollHeight;
    setState("Runtime error");
  } finally {
    $("run-code").disabled = false;
  }
});

$("open-file").addEventListener("click", () => $("source-file").click());
$("source-file").addEventListener("change", async (event) => {
  const file = event.target.files && event.target.files[0];
  if (!file) return;
  editor.value = await file.text();
  document.querySelector(".file-pill").textContent = file.name;
  consoleBox.textContent = "Loaded " + file.name + " locally.";
  event.target.value = "";
});
$("save-file").addEventListener("click", () => {
  const blob = new Blob([editor.value], {type:"text/plain;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = (document.querySelector(".file-pill").textContent || "main.emp").replace(/[^\w.\-\u0600-\u06ff]/g, "_");
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$("clear-console").addEventListener("click", () => consoleBox.textContent = "");

function releaseMedia() {
  for (const item of mediaItems) URL.revokeObjectURL(item.url);
  mediaItems = [];
  activeVideo = null;
  cancelAnimationFrame(exportFrame);
}
function renderMedia(files) {
  releaseMedia();
  const preview = $("media-preview");
  preview.replaceChildren();
  $("video-tools").hidden = true;
  if (!files.length) {
    preview.textContent = "No media selected";
    $("media-status").textContent = "Media stays on your device.";
    return;
  }
  const supported = files.filter(file => file.type.startsWith("image/") || file.type.startsWith("video/") || file.type.startsWith("audio/"));
  if (!supported.length) {
    preview.textContent = "No supported image, video or audio files were selected.";
    $("media-status").textContent = "Choose a supported media file.";
    return;
  }
  const grid = document.createElement("div");
  grid.className = "media-grid";
  for (const file of supported) {
    const item = {file, url:URL.createObjectURL(file), element:null};
    mediaItems.push(item);
    const card = document.createElement("article");
    card.className = "media-item";
    const name = document.createElement("div");
    name.className = "media-item-name";
    name.textContent = file.name;
    card.append(name);
    let element;
    if (file.type.startsWith("image/")) {
      element = document.createElement("img");
      element.alt = file.name;
      element.loading = "lazy";
      element.decoding = "async";
      element.src = item.url;
      element.addEventListener("error", () => {
        const error = document.createElement("small");
        error.className = "media-error";
        error.textContent = "This image format cannot be decoded by this browser. Try PNG, JPEG, GIF or WebP.";
        card.append(error);
      }, {once:true});
      element.addEventListener("load", () => {
        const dimensions = document.createElement("small");
        dimensions.className = "media-dimensions";
        dimensions.textContent = element.naturalWidth + " × " + element.naturalHeight + " px";
        card.append(dimensions);
      }, {once:true});
    } else if (file.type.startsWith("video/")) {
      element = document.createElement("video");
      element.src = item.url;
      element.controls = true;
      element.playsInline = true;
      element.preload = "metadata";
      element.addEventListener("loadedmetadata", () => {
        const dimensions = document.createElement("small");
        dimensions.className = "media-dimensions";
        dimensions.textContent = (element.videoWidth || "—") + " × " + (element.videoHeight || "—") + " px · " + (Number.isFinite(element.duration) ? element.duration.toFixed(1) + " s" : "");
        card.append(dimensions);
      }, {once:true});
      element.addEventListener("error", () => {
        const error = document.createElement("small");
        error.className = "media-error";
        error.textContent = "This format/codec cannot be previewed by this browser.";
        card.append(error);
      }, {once:true});
      element.addEventListener("play", () => {
        for (const other of mediaItems) if (other.element !== element && other.element instanceof HTMLVideoElement) other.element.pause();
        activeVideo = element;
        $("video-tools").hidden = false;
        $("clip-start").value = "0";
        $("clip-end").value = String(Math.min(5, element.duration || 5));
      });
    } else {
      element = document.createElement("audio");
      element.src = item.url;
      element.controls = true;
      element.preload = "metadata";
    }
    item.element = element;
    card.append(element);
    grid.append(card);
  }
  preview.append(grid);
  const total = supported.reduce((sum, file) => sum + file.size, 0);
  $("media-status").textContent = supported.length + " file(s) loaded locally · " + (total / 1048576).toFixed(2) + " MB total. Original files are not compressed or uploaded.";
}
$("media-file").addEventListener("change", event => {
  renderMedia(Array.from(event.target.files || []));
  event.target.value = "";
});
const dropzone = document.querySelector(".dropzone");
if (dropzone) {
  dropzone.addEventListener("dragover", event => {
    event.preventDefault();
    dropzone.classList.add("is-dragging");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("is-dragging"));
  dropzone.addEventListener("drop", event => {
    event.preventDefault();
    dropzone.classList.remove("is-dragging");
    renderMedia(Array.from(event.dataTransfer?.files || []));
  });
}

function waitForSeek(video, target) {
  return new Promise((resolve, reject) => {
    if (Math.abs(video.currentTime - target) < 0.02) return resolve();
    const timeout = setTimeout(() => {
      cleanup();
      reject(new Error("The browser could not seek to that timestamp."));
    }, 10000);
    const cleanup = () => {
      clearTimeout(timeout);
      video.removeEventListener("seeked", onSeeked);
      video.removeEventListener("error", onError);
    };
    const onSeeked = () => { cleanup(); resolve(); };
    const onError = () => { cleanup(); reject(new Error("The selected video could not be decoded.")); };
    video.addEventListener("seeked", onSeeked, {once:true});
    video.addEventListener("error", onError, {once:true});
    video.currentTime = target;
  });
}

$("export-clip").addEventListener("click", async () => {
  const video = activeVideo;
  if (!video || !Number.isFinite(video.duration)) {
    $("media-status").textContent = "Play the video you want to export first, then choose its start and end.";
    return;
  }
  if (!window.MediaRecorder || !HTMLCanvasElement.prototype.captureStream) {
    $("media-status").textContent = "This browser does not support local WebM export. Video preview can still work.";
    return;
  }
  const start = Number($("clip-start").value);
  const end = Number($("clip-end").value);
  if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || end <= start || end > video.duration) {
    $("media-status").textContent = "Choose a valid time range within the video duration.";
    return;
  }
  const button = $("export-clip");
  button.disabled = true;
  button.textContent = "Exporting on device…";
  try {
    video.pause();
    await waitForSeek(video, start);
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 1280;
    canvas.height = video.videoHeight || 720;
    const ctx = canvas.getContext("2d", {alpha:false});
    if (!ctx) throw new Error("Could not create the video canvas.");
    const canvasStream = canvas.captureStream(30);
    let audioTracks = [];
    const capture = video.captureStream || video.mozCaptureStream;
    if (capture) {
      try { audioTracks = capture.call(video).getAudioTracks(); } catch (_) {}
    }
    const stream = new MediaStream([...canvasStream.getVideoTracks(), ...audioTracks]);
    const mimeType = ["video/webm;codecs=vp9,opus","video/webm;codecs=vp8,opus","video/webm"].find(type => MediaRecorder.isTypeSupported(type));
    if (!mimeType) throw new Error("No supported WebM encoder was found in this browser.");
    const recorder = new MediaRecorder(stream, {mimeType});
    const chunks = [];
    recorder.ondataavailable = event => { if (event.data && event.data.size) chunks.push(event.data); };
    const stopped = new Promise((resolve, reject) => {
      recorder.onstop = resolve;
      recorder.onerror = () => reject(new Error("The browser stopped recording unexpectedly."));
    });
    let finished = false;
    const finish = () => {
      if (finished) return;
      finished = true;
      video.pause();
      if (recorder.state !== "inactive") recorder.stop();
      cancelAnimationFrame(exportFrame);
    };
    const draw = () => {
      if (finished) return;
      try { ctx.drawImage(video, 0, 0, canvas.width, canvas.height); }
      catch (_) { finish(); return; }
      if (video.ended || video.currentTime >= end) { finish(); return; }
      exportFrame = requestAnimationFrame(draw);
    };
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    recorder.start(250);
    await video.play();
    draw();
    const guard = setTimeout(finish, Math.max(1000, (end - start) * 1000 + 5000));
    await stopped;
    clearTimeout(guard);
    stream.getTracks().forEach(track => track.stop());
    if (!chunks.length) throw new Error("The browser produced an empty video file.");
    const blob = new Blob(chunks, {type:"video/webm"});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "empmontag-clip.webm";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    $("media-status").textContent = "Export complete · " + (blob.size / 1048576).toFixed(2) + " MB WebM saved locally." + (audioTracks.length ? "" : " Audio track was not exposed by this browser.");
  } catch (error) {
    $("media-status").textContent = "Export failed: " + (error.message || String(error));
  } finally {
    button.disabled = false;
    button.textContent = "Export video clip (WebM)";
  }
});
window.addEventListener("beforeunload", releaseMedia);

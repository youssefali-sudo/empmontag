const $ = (id) => document.getElementById(id);
const editor = $("editor");
const consoleBox = $("console");
let pyodide = null;
let currentMediaUrl = null;
let activeVideo = null;

function log(text) { consoleBox.textContent += "\\n" + text; consoleBox.scrollTop = consoleBox.scrollHeight; }
function setState(text, ready=false) {
  $("runtime-state").textContent = text;
  $("runtime-state").classList.toggle("ready", ready);
}
async function loadRuntime() {
  if (pyodide) return pyodide;
  setState("Loading local runtime…");
  if (typeof loadPyodide !== "function") throw new Error("Pyodide could not be loaded. Check your internet connection, then reload Studio.");
  pyodide = await loadPyodide();
  const root = "/home/pyodide/empmontag";
  pyodide.FS.mkdirTree(root);
  for (const file of ["__init__.py", "lexer.py", "parser.py", "interpreter.py"]) {
    const response = await fetch("../empmontag/" + file);
    if (!response.ok) throw new Error("Could not load runtime module: " + file);
    pyodide.FS.writeFile(root + "/" + file, await response.text());
  }
  pyodide.runPython("import sys; sys.path.insert(0, '/home/pyodide')");
  setState("Runtime ready · local", true);
  return pyodide;
}
$("run-code").addEventListener("click", async () => {
  $("run-code").disabled = true;
  consoleBox.textContent = "Starting Empmontag…";
  try {
    const runtime = await loadRuntime();
    runtime.globals.set("__emp_source", editor.value);
    const output = runtime.runPython(`
import io
from empmontag.interpreter import Interpreter
_capture = io.StringIO()
_engine = Interpreter(output=lambda line: _capture.write(str(line) + "\\n"))
_engine.run(__emp_source)
_capture.getvalue()
`);
    consoleBox.textContent = output || "(Program finished with no output.)";
    log("✓ Finished locally.");
  } catch (error) {
    log("✕ " + (error.message || String(error)));
  } finally {
    $("run-code").disabled = false;
  }
});
$("open-file").addEventListener("click", () => $("source-file").click());
$("source-file").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  editor.value = await file.text();
  document.querySelector(".file-pill").textContent = file.name;
  consoleBox.textContent = "Loaded " + file.name + " locally.";
});
$("save-file").addEventListener("click", () => {
  const blob = new Blob([editor.value], {type:"text/plain;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a"); a.href = url;
  a.download = document.querySelector(".file-pill").textContent || "main.emp";
  a.click(); URL.revokeObjectURL(url);
});
$("clear-console").addEventListener("click", () => consoleBox.textContent = "");
$("media-file").addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (!file) return;
  if (currentMediaUrl) URL.revokeObjectURL(currentMediaUrl);
  currentMediaUrl = URL.createObjectURL(file);
  activeVideo = null;
  const preview = $("media-preview");
  preview.replaceChildren();
  if (file.type.startsWith("video/")) {
    const video = document.createElement("video");
    video.src = currentMediaUrl; video.controls = true; video.playsInline = true;
    video.addEventListener("loadedmetadata", () => {
      activeVideo = video;
      $("clip-start").value = "0";
      $("clip-end").value = String(Math.min(5, video.duration || 5));
    });
    preview.append(video); $("video-tools").hidden = false;
  } else if (file.type.startsWith("audio/")) {
    const audio = document.createElement("audio"); audio.src = currentMediaUrl; audio.controls = true;
    preview.append(audio); $("video-tools").hidden = true;
  } else if (file.type.startsWith("image/")) {
    const image = document.createElement("img"); image.src = currentMediaUrl; image.alt = file.name;
    preview.append(image); $("video-tools").hidden = true;
  } else {
    preview.textContent = "Unsupported media type."; $("video-tools").hidden = true;
  }
  $("media-status").textContent = "Loaded locally: " + file.name + " · " + (file.size / 1048576).toFixed(2) + " MB";
});
$("export-clip").addEventListener("click", async () => {
  const video = activeVideo;
  if (!video || !video.duration) { $("media-status").textContent = "Select a video first."; return; }
  if (!window.MediaRecorder || !HTMLCanvasElement.prototype.captureStream) {
    $("media-status").textContent = "This browser does not support local WebM export.";
    return;
  }
  const start = Number($("clip-start").value);
  const end = Number($("clip-end").value);
  if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || end <= start || end > video.duration) {
    $("media-status").textContent = "Choose a valid start and end within the video duration.";
    return;
  }
  const button = $("export-clip"); button.disabled = true; button.textContent = "Exporting locally…";
  try {
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 1280; canvas.height = video.videoHeight || 720;
    const ctx = canvas.getContext("2d");
    const canvasStream = canvas.captureStream(30);
    let audioTracks = [];
    if (typeof video.captureStream === "function") audioTracks = video.captureStream().getAudioTracks();
    const stream = new MediaStream([...canvasStream.getVideoTracks(), ...audioTracks]);
    const mime = MediaRecorder.isTypeSupported("video/webm;codecs=vp9") ? "video/webm;codecs=vp9" : "video/webm";
    const recorder = new MediaRecorder(stream, {mimeType:mime});
    const chunks = [];
    recorder.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
    const done = new Promise((resolve, reject) => {
      recorder.onstop = resolve; recorder.onerror = () => reject(new Error("Recording failed"));
    });
    video.pause(); video.currentTime = start;
    await new Promise(resolve => video.addEventListener("seeked", resolve, {once:true}));
    recorder.start(250);
    await video.play();
    const draw = () => {
      if (video.paused || video.ended || video.currentTime >= end) {
        video.pause(); if (recorder.state !== "inactive") recorder.stop(); return;
      }
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      requestAnimationFrame(draw);
    };
    draw();
    await done;
    const blob = new Blob(chunks, {type:"video/webm"});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a"); link.href = url; link.download = "empmontag-clip.webm"; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    $("media-status").textContent = "Export complete. Saved a WebM file on your device.";
  } catch (error) {
    $("media-status").textContent = "Export error: " + (error.message || String(error));
  } finally {
    button.disabled = false; button.textContent = "Export video clip (WebM)";
  }
});
window.addEventListener("beforeunload", () => { if (currentMediaUrl) URL.revokeObjectURL(currentMediaUrl); });

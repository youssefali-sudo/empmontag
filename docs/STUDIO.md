# Empmontag Studio Preview

The Studio preview is a static browser application in the studio directory.

## Run it

Serve the repository root over HTTP (for example, with Python's built-in static server) and open /studio/ in a modern browser. Do not open index.html directly as a file: browser security rules can block module loading and local runtime files.

The first run downloads Pyodide from its public CDN and loads the Empmontag Python reference runtime into browser memory. After initialization, .emp programs execute inside the browser runtime. Source code is not sent to an Empmontag processing server.

## Editor features

- Edit a source program in the browser.
- Open an existing .emp file from the device.
- Save the current source as a .emp file.
- Run the source and view console output and errors.

## Local media preview and export

Media files are selected through the browser file picker and previewed using local object URLs. The video trim prototype renders a selected time range to a canvas and records a WebM file with MediaRecorder. No media upload or server-side transcoding occurs.

Limitations:
- Browser codec support varies. MOV and other formats may not play in every browser.
- Export currently targets WebM and may omit audio when captureStream audio tracks are unavailable.
- This is a simple clip-export prototype, not a multitrack timeline, professional editor, or frame-accurate transcoder.
- Large files can exceed browser memory limits. Keep source media local and use a capable device.

## Security and privacy

The Studio does not upload source or media files. The Pyodide loader and runtime dependencies are downloaded from a CDN; network access is therefore required for the first load. Do not run untrusted programs: the language runtime is experimental and is not a hardened sandbox.

# Reiview 1.0 · Windows x64

Local image sequence review with EXR passes, frame annotations, numbered pins and portable project installs.

## Windows release

Extract the entire folder to a writable location. Python 3.12, NumPy, OpenImageIO and OpenColorIO are included. Run Review.cmd. The local server binds to 127.0.0.1 starting at port 8742. Closing its console stops the server. The web interface defaults to English. Select 日本語 in the header for Japanese.

## Project-local installation (recommended for network projects)

Drop a project root onto Install.cmd or run the following from the master installation.

    runtime\python.exe -B -X utf8 start.py install "D:\Show"

The program creates a self-contained _Reiview folder. It includes its own runtime, source, History and Projects. Import.cmd uses the project name regardless of where the frames came from. Open Review.cmd in the same folder. A separate localhost port is chosen when the master is open. No external download or running master is required. The folder remains portable after a move. Store originals outside _Reiview. Closing viewers and removing _Reiview removes all review data and any custom code, so export wanted changes first. The installer refuses to overwrite an existing copy. Installation is a snapshot and does not sync with the master. ExportChanges.cmd records changes against the installed snapshot.

## Central library (optional)

Drop a project root onto Connect.cmd once. This creates a small _Review directory in the source project with launchers and reiview.json. Use _Review/Import.cmd for every shot belonging to this project, even when the input files come from different folders. Drop a single image or a folder containing one numbered sequence. Run _Review/Review.cmd to open the latest version. Reconnect after moving the installation. Skip _Review when cloning a project under a new name.

The main Import.cmd groups by the parent directory of the source. For consistent grouping, use the connected launcher or an explicit project key. Shot names default to the input folder name without a trailing _vNN. Pass --shot for generic folder names. Each import creates a version.

## Storage and cleanup

All generated project files are under Projects/<project-key>. A connected project's key is recorded in _Review/reiview.json. Each <shot>/<version> contains clip.json, frames/, passes.json and passes/ for EXR layers, notes.json and exports/ for saved PNGs. Save PNG writes to this folder and reports the path. The user controls the destination of drag-and-drop copies. Media responses request no browser disk caching. Drafts live in the current browser tab session. Save all before closing it.

Close the project tabs and stop its variant before removing Projects/<project-key>. This removes its previews, exported PNGs, notes, local code variant and variant history together. Keep any wanted notes or code exports first. The source project only contains launcher files in _Review. The app never moves or deletes source renders on import. Never put original renders inside the disposable project cache.

## Review

Send to Codex gathers open, unmarked notes for every frame and pass of this version plus drafts in this tab. Click the card to copy and paste into chat, or drag the whole card into the chat field. Neither action submits a chat message. After sending, click Mark sent to exclude only the saved notes from that batch from future New selections. Drafts stay pending until saved. All open includes previously marked notes. The sent status is shared by users of the same notes file. Existing notes without a sent timestamp start unmarked. Refresh to pick up other workstations’ notes.

Open, Resolved and Trash are separate views per pass. Resolve moves a card to Resolved and removes its markup from normal playback, timeline and session handoff. Click a resolved card to inspect its markup. Reopen restores it to Open. Delete moves a note to Trash. Restore returns it to its former status. Delete forever requires confirmation and removes the record from notes.json. Previously exported PNGs are independent files.

Choose Pin (P), click an image location, type a note, and press Ctrl+Enter. Each pin is a separate saved note with a number unique within its frame and pass. Click a pin to locate its card or a card to highlight its pin. Resolve hides a pin. Draft drawings stay separate when posting pins.

Tools include brush (B), rectangle (R), ellipse (E), line (L), arrow (A) and pan (H). Shift constrains proportions or angle. S/M/L sets stroke width. Ctrl+Z and Ctrl+Shift+Z undo and redo unsaved strokes. Hide markup / Show markup (M) toggles saved marks, drafts and pins without deleting data.

Space toggles playback. Left and right arrows step frames. Scroll to zoom and drag with the middle mouse button to pan. C focuses the comment box. Ctrl+Enter saves a note. Switch layers with the pass menu. Notes and drafts belong to the selected pass. Drag a note or the Send to Codex card to chat. Shift requests a PNG where supported. Large selections fall back to text.

## EXR

Single-part flat RGB/RGBA EXR with named layers, plus JPG, PNG and TIFF images. No deep or multipart support. Previews are JPEG. ACEScg metadata selects ACEScg input, otherwise the default is Linear Rec.709. The display transform is ACES 1.0 SDR Video. Arnold fps is read when available, with a fallback of 24. Depth uses a fixed range derived from the first frame. Nearby surfaces appear brighter. Cryptomatte previews visualize weighted IDs without matte extraction. Pass names determine interpretation. The browser preloads the selected pass.

## Local changes

Run _Review/Customize.cmd once to create Projects/<project-key>/_Variant. It has its own app, History and Projects subfolders and uses the main runtime. Launch through _Review. The variant starts with an empty library. Rename _Variant while stopped to switch back. For older connected projects, preserve any legacy _Review/Variant and reconnect before using this version.

Review and Import record source changes in History/Snapshots and History/log.jsonl at startup. ExportChanges.cmd creates one JSON in History/Exports with changed source files before and after edits. For a project variant, use its launcher and its History directory. Source tracking includes app text files, start.py and root CMD launchers. Binary assets and project data are excluded. Inspect changes before sharing. Resolve conflicts manually.

## Command line

    runtime\python.exe -B -X utf8 start.py publish --root "D:\Show" --shot "sh010" --fps 29.97 --open "D:\Show\render\sh010_v02"
    runtime\python.exe -B -X utf8 start.py history --inspect "D:\Changes\Reiview-changes.json"

Use --project instead of --root for an explicit project key. Use --space "ACEScg" for an EXR input override.

## Building from source

Use a standard Windows x64 CPython 3.12 installation with pip. Run these commands in the repository root.

    py -3.12 Development/setup_runtime.py
    py -3.12 Development/package.py
    Review.cmd

The setup script downloads pinned wheels into runtime/packages. The packaging script initializes the local history baseline and creates the standalone Windows ZIP under Releases. The repository excludes runtime binaries, local history, media, caches, comments and release archives. Keep the Windows ZIP separately for offline use.

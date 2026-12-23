// Only the commands named here exist, and only the app's start page may call them
// (capabilities/start.json names no other address).
fn main() {
    tauri_build::try_build(
        tauri_build::Attributes::new()
            .app_manifest(tauri_build::AppManifest::new().commands(&["lage", "verbinde", "automatisch"]))
            .plugin("l8scanner", tauri_build::InlinedPlugin::new().commands(&["scannen"])),
    )
    .expect("tauri-build");
}

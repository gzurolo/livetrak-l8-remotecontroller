//! L-8: thin shell around the remote control website. The page always comes from the Mac, only the start page is in here.
mod adresse;
mod netz;
#[cfg(target_os = "macos")]
mod rueckfrage;

use adresse::{ist_code, Ziel};
use netz::Antwort;
use serde::{Deserialize, Serialize};
use std::{fs, path::PathBuf, sync::Mutex, time::Duration};
use tauri::{webview::NewWindowResponse, AppHandle, Manager, State, Url, WebviewUrl, WebviewWindow, WebviewWindowBuilder};

#[derive(Clone, Serialize, Deserialize)]
struct Gemerkt {
    ziel: Ziel,
    code: Option<String>,
}

/// The one address the window may open besides the start page.
#[derive(Default)]
struct Erlaubt(Mutex<Option<Ziel>>);

fn datei(app: &AppHandle) -> Option<PathBuf> {
    app.path().app_config_dir().ok().map(|d| d.join("ziel.json"))
}

fn gemerkt(app: &AppHandle) -> Option<Gemerkt> {
    let g: Gemerkt = serde_json::from_slice(&fs::read(datei(app)?).ok()?).ok()?;
    // Even a damaged file must never lead outside the local network.
    Ziel::lies(&format!("{}:{}", g.ziel.host, g.ziel.port))?;
    Some(Gemerkt { code: g.code.filter(|c| ist_code(c)), ..g })
}

fn merke(app: &AppHandle, g: &Gemerkt) -> std::io::Result<()> {
    use std::io::Write;
    let ziel = datei(app).ok_or(std::io::ErrorKind::NotFound)?;
    if let Some(d) = ziel.parent() { fs::create_dir_all(d)?; }
    let neu = ziel.with_extension("neu");
    let mut o = fs::OpenOptions::new();
    o.write(true).create(true).truncate(true);
    #[cfg(unix)]
    std::os::unix::fs::OpenOptionsExt::mode(&mut o, 0o600);
    let mut f = o.open(&neu)?;
    f.write_all(&serde_json::to_vec(g)?)?;
    f.sync_all()?;
    fs::rename(neu, ziel)
}

fn standard() -> Option<Gemerkt> {
    // On the Mac the server usually runs on the same machine.
    cfg!(target_os = "macos").then(|| Gemerkt { ziel: Ziel { host: "localhost".into(), port: adresse::PORT }, code: None })
}

#[derive(Serialize)]
struct Lage {
    mac: bool,
    adresse: Option<String>,
    hier: bool,
    version: &'static str,
    sprache: Option<String>,
}

#[tauri::command]
fn lage(app: AppHandle) -> Lage {
    let g = gemerkt(&app).or_else(standard);
    Lage {
        mac: cfg!(target_os = "macos"),
        hier: g.as_ref().is_some_and(|g| g.ziel.ip().is_some_and(|i| i.is_loopback())),
        adresse: g.map(|g| g.ziel.anzeige()),
        version: env!("CARGO_PKG_VERSION"),
        sprache: sprache(),
    }
}

#[cfg(desktop)]
fn sprache() -> Option<String> { sys_locale::get_locale() }
#[cfg(mobile)]
fn sprache() -> Option<String> { None }

/// Checks address and code, then opens the page. Errors are keywords, the start page turns them into text.
async fn oeffne(app: &AppHandle, fenster: &WebviewWindow, erlaubt: &Erlaubt, g: Gemerkt, sichern: bool) -> Result<(), &'static str> {
    let ip = netz::aufloesen(&g.ziel).await.ok_or("keine-antwort")?;
    match netz::erkenne(ip, &g.ziel, Duration::from_millis(3500)).await {
        Antwort::L8 => {}
        Antwort::Fremd => return Err("fremd"),
        Antwort::Keine => return Err("keine-antwort"),
    }
    if let Some(c) = &g.code {
        match netz::code_status(ip, &g.ziel, c).await {
            Some(401) => return Err("code"),
            Some(429) => return Err("gesperrt"),
            Some(200) => {}
            _ => return Err("keine-antwort"),
        }
    }
    if sichern { merke(app, &g).map_err(|_| "speichern")?; }
    let url: Url = g.ziel.url(g.code.as_deref()).parse().map_err(|_| "adresse")?;
    *erlaubt.0.lock().unwrap() = Some(g.ziel);
    fenster.navigate(url).map_err(|_| "keine-antwort")
}

#[tauri::command]
async fn verbinde(app: AppHandle, fenster: WebviewWindow, erlaubt: State<'_, Erlaubt>, adresse: String, code: String) -> Result<(), &'static str> {
    let (ziel, im_link) = Ziel::lies(&adresse).ok_or("adresse")?;
    let code = code.trim();
    let code = if code.is_empty() { im_link } else if ist_code(code) { Some(code.to_string()) } else { return Err("code-form") };
    // If the code field stays empty for the same address, the remembered code still counts.
    let code = code.or_else(|| gemerkt(&app).filter(|g| g.ziel == ziel).and_then(|g| g.code));
    oeffne(&app, &fenster, &erlaubt, Gemerkt { ziel, code }, true).await
}

/// Opens the remembered Mac. With `suchen` it is searched for in the same network under a new address if needed.
#[tauri::command]
async fn automatisch(app: AppHandle, fenster: WebviewWindow, erlaubt: State<'_, Erlaubt>, suchen: bool) -> Result<(), &'static str> {
    let alt = gemerkt(&app).or_else(standard).ok_or("nichts")?;
    let fehler = match oeffne(&app, &fenster, &erlaubt, alt.clone(), false).await {
        Err(f @ ("keine-antwort" | "fremd")) => f,
        sonst => return sonst,
    };
    let ip = alt.ziel.ip();
    if !suchen || ip.is_some_and(|i| i.is_loopback()) { return Err(fehler); }
    let mut ergebnis = Err(fehler);
    for ziel in netz::suche(ip, alt.ziel.port).await {
        if ziel == alt.ziel { continue; }
        ergebnis = oeffne(&app, &fenster, &erlaubt, Gemerkt { ziel, code: alt.code.clone() }, true).await;
        if ergebnis.is_ok() { break; }
    }
    ergebnis
}

const START: &str = if cfg!(any(target_os = "android", windows)) { "http://tauri.localhost" } else { "tauri://localhost" };

fn darf_hin(app: &AppHandle, u: &Url) -> bool {
    if u.as_str().strip_prefix(START).is_some_and(|r| r.is_empty() || r.starts_with('/')) { return true; }
    let e = app.state::<Erlaubt>();
    let e = e.0.lock().unwrap();
    u.scheme() == "http" && u.username().is_empty() && e.as_ref().is_some_and(|z| u.host_str() == Some(z.host.as_str()) && u.port_or_known_default() == Some(z.port))
}

#[cfg(target_os = "macos")]
fn menue(app: &AppHandle) -> tauri::Result<()> {
    use tauri::menu::{MenuBuilder, MenuItemBuilder, SubmenuBuilder};
    let de = sprache().is_some_and(|s| s.starts_with("de"));
    let t = |d: &'static str, e: &'static str| if de { d } else { e };
    let punkt = |id: &str, text: &str, taste: &str| MenuItemBuilder::with_id(id, text).accelerator(taste).build(app);
    let haupt = SubmenuBuilder::new(app, "L-8")
        .about_with_text(t("Über L-8", "About L-8"), None).separator()
        .hide_with_text(t("L-8 ausblenden", "Hide L-8")).hide_others_with_text(t("Andere ausblenden", "Hide Others")).show_all_with_text(t("Alle einblenden", "Show All")).separator()
        .quit_with_text(t("L-8 beenden", "Quit L-8")).build()?;
    let verbindung = SubmenuBuilder::new(app, t("Verbindung", "Connection"))
        .item(&punkt("adresse", t("Andere Adresse …", "Other Address…"), "CmdOrCtrl+L")?)
        .item(&punkt("neu", t("Seite neu laden", "Reload Page"), "CmdOrCtrl+R")?).build()?;
    let bearbeiten = SubmenuBuilder::new(app, t("Bearbeiten", "Edit"))
        .cut_with_text(t("Ausschneiden", "Cut")).copy_with_text(t("Kopieren", "Copy")).paste_with_text(t("Einsetzen", "Paste")).select_all_with_text(t("Alles auswählen", "Select All")).build()?;
    let fenster = SubmenuBuilder::new(app, t("Fenster", "Window"))
        .minimize_with_text(t("Im Dock ablegen", "Minimize")).fullscreen_with_text(t("Vollbild", "Full Screen")).close_window_with_text(t("Fenster schließen", "Close Window")).build()?;
    app.set_menu(MenuBuilder::new(app).items(&[&haupt, &bearbeiten, &verbindung, &fenster]).build()?)?;
    app.on_menu_event(|app, e| {
        let Some(w) = app.get_webview_window("main") else { return };
        let _ = match e.id().as_ref() {
            "adresse" => w.navigate(format!("{START}/index.html?frei").parse().unwrap()),
            // Via the start page, so that a missing server shows its hint instead of an empty page.
            "neu" => w.navigate(format!("{START}/index.html").parse().unwrap()),
            _ => Ok(()),
        };
    });
    Ok(())
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let b = tauri::Builder::default().manage(Erlaubt::default());
    #[cfg(desktop)]
    let b = {
        use tauri_plugin_window_state::{Builder, StateFlags};
        b.plugin(Builder::default().with_state_flags(StateFlags::SIZE | StateFlags::POSITION | StateFlags::MAXIMIZED | StateFlags::FULLSCREEN).build())
    };
    #[cfg(target_os = "android")]
    let b = b.plugin(
        tauri::plugin::Builder::<_, ()>::new("l8scanner")
            .setup(|_, api| { api.register_android_plugin("local.l8.fernsteuerung", "ScannerPlugin")?; Ok(()) })
            .build(),
    );
    b.invoke_handler(tauri::generate_handler![lage, verbinde, automatisch])
        .setup(|app| {
            let h = app.handle().clone();
            #[cfg(target_os = "macos")]
            menue(&h)?;
            let w = WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .on_navigation(move |u| darf_hin(&h, u))
                .on_new_window(|_, _| NewWindowResponse::Deny)
                .background_color(tauri::window::Color(20, 21, 23, 255));
            #[cfg(desktop)]
            let w = w.title("L-8").inner_size(1280.0, 800.0).min_inner_size(640.0, 420.0);
            let w = w.build()?;
            #[cfg(target_os = "macos")]
            w.with_webview(|v| rueckfrage::ergaenze(v.inner(), sprache().is_some_and(|s| s.starts_with("de"))))?;
            #[cfg(not(target_os = "macos"))]
            let _ = w;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("L-8 konnte nicht starten");
}

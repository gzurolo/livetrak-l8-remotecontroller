//! On macOS wry shows neither confirm() nor alert(), but the website uses them to ask before deleting scenes.
//! So the existing UI delegate gets the two missing methods here.
use block2::Block;
use objc2::{ffi, msg_send, runtime::{AnyClass, AnyObject, Bool, Imp, Sel}, sel, MainThreadMarker};
use objc2_app_kit::{NSAlert, NSAlertFirstButtonReturn};
use objc2_foundation::{ns_string, NSString};
use std::{ffi::c_void, sync::atomic::{AtomicBool, Ordering}};

static DEUTSCH: AtomicBool = AtomicBool::new(false);

fn frage(text: &NSString, mit_abbruch: bool) -> bool {
    let Some(m) = MainThreadMarker::new() else { return false };
    let a = NSAlert::new(m);
    a.setMessageText(text);
    a.addButtonWithTitle(ns_string!("OK"));
    if mit_abbruch {
        let b = a.addButtonWithTitle(if DEUTSCH.load(Ordering::Relaxed) { ns_string!("Abbrechen") } else { ns_string!("Cancel") });
        b.setKeyEquivalent(ns_string!("\u{1b}"));
    }
    a.runModal() == NSAlertFirstButtonReturn
}

extern "C-unwind" fn confirm(_: &AnyObject, _: Sel, _: &AnyObject, text: &NSString, _: &AnyObject, fertig: &Block<dyn Fn(Bool)>) {
    fertig.call((Bool::new(frage(text, true)),));
}

extern "C-unwind" fn alert(_: &AnyObject, _: Sel, _: &AnyObject, text: &NSString, _: &AnyObject, fertig: &Block<dyn Fn()>) {
    frage(text, false);
    fertig.call(());
}

pub fn ergaenze(webview: *mut c_void, deutsch: bool) {
    DEUTSCH.store(deutsch, Ordering::Relaxed);
    // SAFETY: Tauri calls this on the main thread with the living WKWebView. The signatures match WKUIDelegate.
    unsafe {
        let v = &*(webview as *const AnyObject);
        let d: *mut AnyObject = msg_send![v, UIDelegate];
        if d.is_null() { return; }
        let k = (*d).class() as *const AnyClass as *mut AnyClass;
        let art = c"v@:@@@@?".as_ptr();
        ffi::class_addMethod(k, sel!(webView:runJavaScriptConfirmPanelWithMessage:initiatedByFrame:completionHandler:), std::mem::transmute::<*const (), Imp>(confirm as *const ()), art);
        ffi::class_addMethod(k, sel!(webView:runJavaScriptAlertPanelWithMessage:initiatedByFrame:completionHandler:), std::mem::transmute::<*const (), Imp>(alert as *const ()), art);
        // WebKit remembers what the delegate can do when it is set, so set it again.
        let _: () = msg_send![v, setUIDelegate: std::ptr::null_mut::<AnyObject>()];
        let _: () = msg_send![v, setUIDelegate: d];
    }
}

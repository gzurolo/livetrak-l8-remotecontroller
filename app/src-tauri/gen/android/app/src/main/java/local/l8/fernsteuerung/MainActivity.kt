package local.l8.fernsteuerung

import android.os.Bundle
import android.view.View
import android.view.WindowManager
import android.webkit.WebView
import androidx.activity.OnBackPressedCallback
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AlertDialog
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

class MainActivity : TauriActivity() {
  private val start = "http://tauri.localhost/"
  private var seite: WebView? = null
  private var frage: AlertDialog? = null

  private val zurueck = object : OnBackPressedCallback(true) {
    override fun handleOnBackPressed() {
      val w = seite
      if (w == null || w.url?.startsWith(start) != false) {
        // On the start page like the home button: the app stays open.
        moveTaskToBack(true)
      } else if (frage?.isShowing != true) {
        frage = AlertDialog.Builder(this@MainActivity)
          .setTitle(R.string.verlassen_frage)
          .setMessage(R.string.verlassen_text)
          .setPositiveButton(R.string.verlassen_ja) { _, _ -> w.loadUrl(start + "index.html?frei") }
          .setNegativeButton(R.string.verlassen_nein, null)
          .show()
      }
    }
  }

  override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()
    super.onCreate(savedInstanceState)
    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
    // In full screen the bars have height 0. Camera cut-out, keyboard and split screen need room.
    ViewCompat.setOnApplyWindowInsetsListener(findViewById<View>(android.R.id.content)) { v, i ->
      val r = i.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.ime())
      v.setPadding(r.left, r.top, r.right, r.bottom)
      WindowInsetsCompat.CONSUMED
    }
    vollbild()
  }

  private fun vollbild() {
    WindowCompat.getInsetsController(window, window.decorView).run {
      systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
      hide(WindowInsetsCompat.Type.systemBars())
    }
  }

  // Tauri registers its own back handlers, the last one registered wins.
  private fun zurueckNachVorn() {
    zurueck.remove()
    onBackPressedDispatcher.addCallback(zurueck)
  }

  override fun onWebViewCreate(webView: WebView) {
    super.onWebViewCreate(webView)
    seite = webView
    webView.post { zurueckNachVorn() }
  }

  override fun onResume() {
    super.onResume()
    zurueckNachVorn()
  }

  override fun onWindowFocusChanged(hasFocus: Boolean) {
    super.onWindowFocusChanged(hasFocus)
    if (hasFocus) vollbild()
  }

  override fun onDestroy() {
    frage?.dismiss()
    super.onDestroy()
  }
}

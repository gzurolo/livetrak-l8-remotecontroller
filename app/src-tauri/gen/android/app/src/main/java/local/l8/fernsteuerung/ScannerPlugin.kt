package local.l8.fernsteuerung

import android.app.Activity
import androidx.activity.result.ActivityResult
import app.tauri.annotation.ActivityCallback
import app.tauri.annotation.Command
import app.tauri.annotation.TauriPlugin
import app.tauri.plugin.Invoke
import app.tauri.plugin.JSObject
import app.tauri.plugin.Plugin
import com.google.zxing.client.android.Intents
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions

/** Scans the QR code on the device with ZXing, without Google Play services. The camera is only requested here. */
@TauriPlugin
class ScannerPlugin(private val activity: Activity) : Plugin(activity) {
  @Command
  fun scannen(invoke: Invoke) {
    val o = ScanOptions()
      .setCaptureActivity(ScanActivity::class.java)
      .setDesiredBarcodeFormats(ScanOptions.QR_CODE)
      .setPrompt(activity.getString(R.string.scan_hinweis))
      .setBeepEnabled(false)
      .setOrientationLocked(false)
      .addExtra(Intents.Scan.SHOW_MISSING_CAMERA_PERMISSION_DIALOG, false)
    startActivityForResult(invoke, ScanContract().createIntent(activity, o), "fertig")
  }

  @ActivityCallback
  fun fertig(invoke: Invoke, ergebnis: ActivityResult) {
    val d = ergebnis.data
    invoke.resolve(JSObject().apply {
      put("text", d?.getStringExtra(Intents.Scan.RESULT) ?: "")
      put("grund", if (d?.getBooleanExtra(Intents.Scan.MISSING_CAMERA_PERMISSION, false) == true) "kamera" else "")
    })
  }
}

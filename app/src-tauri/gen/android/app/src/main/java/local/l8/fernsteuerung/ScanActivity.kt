package local.l8.fernsteuerung

import android.os.Build
import android.os.Bundle
import android.view.View
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import com.journeyapps.barcodescanner.CaptureActivity

/** From Android 15 on every app draws under the system bars. Without padding the scanner hint would be hidden there. */
class ScanActivity : CaptureActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    if (Build.VERSION.SDK_INT < 35) return
    ViewCompat.setOnApplyWindowInsetsListener(findViewById<View>(android.R.id.content)) { v, i ->
      val r = i.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
      v.setPadding(r.left, r.top, r.right, r.bottom)
      WindowInsetsCompat.CONSUMED
    }
  }
}

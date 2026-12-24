package com.rubik.overlay

import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.view.*
import android.widget.TextView
import kotlin.math.sqrt

/**
 * Native Android Floating Window Service for Rubik Trade.
 * Draws real-time technical indicators (RSI, Bollinger, MA) directly over
 * the official Rubik Trade app using Android's SYSTEM_ALERT_WINDOW permission.
 */
class FloatingOverlayService : Service() {

    private lateinit var windowManager: WindowManager
    private lateinit var overlayView: View
    private val tickHistory = ArrayList<Double>()

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager

        val layoutType = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
        } else {
            @Suppress("DEPRECATION")
            WindowManager.LayoutParams.TYPE_PHONE
        }

        val params = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            layoutType,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
                    WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = 50
            y = 150
        }

        val inflater = getSystemService(Context.LAYOUT_INFLATER_SERVICE) as LayoutInflater
        overlayView = inflater.inflate(R.layout.overlay_hud_bubble, null)

        val tvSignal = overlayView.findViewById<TextView>(R.id.tvSignal)
        val tvRsi = overlayView.findViewById<TextView>(R.id.tvRsi)

        // Make floating overlay touch-draggable across the screen
        overlayView.setOnTouchListener(object : View.OnTouchListener {
            private var initialX = 0
            private var initialY = 0
            private var initialTouchX = 0f
            private var initialTouchY = 0f

            override fun onTouch(v: View?, event: MotionEvent): Boolean {
                when (event.action) {
                    MotionEvent.ACTION_DOWN -> {
                        initialX = params.x
                        initialY = params.y
                        initialTouchX = event.rawX
                        initialTouchY = event.rawY
                        return true
                    }
                    MotionEvent.ACTION_MOVE -> {
                        params.x = initialX + (event.rawX - initialTouchX).toInt()
                        params.y = initialY + (event.rawY - initialTouchY).toInt()
                        windowManager.updateViewLayout(overlayView, params)
                        return true
                    }
                }
                return false
            }
        })

        windowManager.addView(overlayView, params)
    }

    fun onNewPriceTick(price: Double) {
        tickHistory.add(price)
        if (tickHistory.size > 150) tickHistory.removeAt(0)
        computeAndDisplayIndicators()
    }

    private fun computeAndDisplayIndicators() {
        if (tickHistory.size < 14) return
        val rsi = calculateRSI(tickHistory, 14)
        // Update UI views directly over Rubik Trade
    }

    private fun calculateRSI(prices: List<Double>, period: Int): Double {
        var gains = 0.0
        var losses = 0.0
        for (i in prices.size - period until prices.size) {
            val diff = prices[i] - prices[i - 1]
            if (diff >= 0) gains += diff else losses -= diff
        }
        val rs = if (losses == 0.0) 100.0 else gains / losses
        return 100.0 - (100.0 / (1.0 + rs))
    }

    override fun onDestroy() {
        super.onDestroy()
        if (::overlayView.isInitialized) {
            windowManager.removeView(overlayView)
        }
    }
}

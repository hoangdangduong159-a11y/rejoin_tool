package com.rejoin.autostart

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.util.Log

/**
 * Android Boot Receiver for Rejoin Tool v4.0.
 * Automatically awakens and launches Rejoin Daemon inside Termux environment on device reboot.
 */
class BootReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED) return

        val pendingResult = goAsync()

        Thread {
            try {
                // 1. Verify Termux presence
                try {
                    context.packageManager.getPackageInfo("com.termux", 0)
                } catch (e: PackageManager.NameNotFoundException) {
                    Log.w("RejoinAutoBoot", "Termux not found on device, skipping boot launch.")
                    return@Thread
                }

                val toolDir = "/data/data/com.termux/files/home/rejoin_tool"
                val checkProcess = Runtime.getRuntime().exec(arrayOf("sh", "-c", "pgrep -f '[r]ejoin'"))
                val pid = checkProcess.inputStream.bufferedReader().readLine()
                checkProcess.waitFor()

                if (!pid.isNullOrBlank()) {
                    Log.i("RejoinAutoBoot", "Rejoin daemon already running (PID $pid), skipping.")
                    return@Thread
                }

                // 2. Dispatch daemon startup command via Termux shell
                val bootCommand = "nohup sh -c 'export PATH=\$PATH:/data/data/com.termux/files/usr/bin && " +
                        "export TERM=xterm-256color && " +
                        "export TMPDIR=/data/data/com.termux/files/usr/tmp && " +
                        "export LD_LIBRARY_PATH=/data/data/com.termux/files/usr/lib && " +
                        "cd $toolDir && exec ./rejoin daemon start --web' >/dev/null 2>&1 &"

                Runtime.getRuntime().exec(arrayOf("su", "-c", bootCommand))
                Log.i("RejoinAutoBoot", "Dispatched Rejoin daemon startup via root shell.")

            } catch (e: Exception) {
                Log.e("RejoinAutoBoot", "Error during boot trigger", e)
            } finally {
                pendingResult.finish()
            }
        }.start()
    }
}

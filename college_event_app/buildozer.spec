[app]

# ─── App identity ────────────────────────────────────────────────────────────
title        = College Event App
package.name = collegeevents
package.domain = com.technoindia
version      = 1.0.0

# ─── Source ──────────────────────────────────────────────────────────────────
source.dir  = .
source.include_exts    = py,png,jpg,jpeg,kv,atlas,db,json,txt
source.include_patterns = assets/*,assets/images/*,assets/qr_codes/*,kv/*
source.exclude_dirs    = venv,__pycache__,.git,tests,.buildozer,bin

# ─── Requirements ─────────────────────────────────────────────────────────────
# Keep kivy 2.2.1 to match desktop dev version. qrcode pulls in pillow.
requirements = python3,kivy==2.2.1,kivymd==1.2.0,pillow,qrcode

# ─── Orientation / display ───────────────────────────────────────────────────
orientation = portrait
fullscreen  = 0

# ─── Icon & presplash ────────────────────────────────────────────────────────
#icon.filename     = %(source.dir)s/assets/images/tig_logo.png
#presplash.filename = %(source.dir)s/assets/images/tig_logo.png

# ─── Android settings ────────────────────────────────────────────────────────
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,CAMERA,VIBRATE
android.api     = 33
android.minapi  = 26
android.ndk     = 25b
android.sdk     = 33
android.archs   = arm64-v8a, armeabi-v7a

android.allow_backup = True
android.release_artifact = apk

# Accept SDK licenses automatically
android.accept_sdk_license = True

# ─── Kivy-specific ───────────────────────────────────────────────────────────
# Keep p4a (python-for-android) on a stable tag
#p4a.branch = stable

# ─── Buildozer ───────────────────────────────────────────────────────────────
[buildozer]
log_level   = 2
warn_on_root = 1

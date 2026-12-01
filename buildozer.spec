[app]
title = Kora Roleplay
package.name = koraroleplay
package.domain = org.kora
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,html,js,css
version = 1.0.0
requirements = python3,kivy==2.3.0,pyjnius

orientation = portrait
fullscreen = 0

# Android Permissions
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_AUDIO

# Android Settings & Path
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.sdk_path = /opt/android-sdk

[buildozer]
log_level = 2
warn_on_root = 1

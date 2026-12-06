[app]
title = RootScanner
package.name = rootscanner
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

# 【关键修复】强制使用 p4a 的 master 稳定分支，不要用带有 38.0.0.rc1 的 develop 分支
p4a.branch = master
android.build_tools_version = 33.0.2

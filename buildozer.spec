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

# 锁死稳定版参数
android.api = 33
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 33.0.2
android.accept_sdk_license = True

# 强制使用稳定分支，彻底避开 38.0.0.rc1
p4a.branch = master

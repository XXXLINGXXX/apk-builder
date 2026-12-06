name: Build APK

on:
  push:
    branches: [ "main" ]

jobs:
  build:
    runs-on: ubuntu-22.04

    steps:
    - name: Checkout code
      uses: actions/checkout@v4

    - name: Set up JDK 17
      uses: actions/setup-java@v4
      with:
        distribution: 'temurin'
        java-version: '17'

    - name: Install dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y git zip unzip python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev

    - name: Install Buildozer
      run: |
        pip3 install --upgrade pip
        pip3 install buildozer cython==0.29.33

    - name: Build with Buildozer (硬改源码版)
      run: |
        mkdir -p ~/.buildozer/android/platform
        git clone https://github.com/kivy/python-for-android.git ~/.buildozer/android/platform/python-for-android || true
        cd ~/.buildozer/android/platform/python-for-android
        # 强行改掉 38.0.0.rc1 报错源头
        grep -rl '38.0.0.rc1' . | xargs sed -i 's/38.0.0.rc1/33.0.2/g' || true
        cd $GITHUB_WORKSPACE
        buildozer android debug

    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: package
        path: bin/*.apk

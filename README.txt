FF MAX HEADSHOT TRAINING PANEL
==============================

IMPORTANT COMPATIBILITY
- Pydroid 3 runs the Python/Kivy version (main.py).
- Kotlin source is supplied separately in kotlin_reference/MainActivity.kt.
- Pydroid 3 cannot compile or run Kotlin.
- To build the Kotlin version as an APK, use Android Studio with a Kotlin + Jetpack Compose project.
- This is a standalone training tracker. It does not connect to Free Fire and does not automate gameplay.

PYDROID 3 SETUP
1. Extract this ZIP into a folder on your phone.
2. Open Pydroid 3.
3. Open its Pip menu and install: kivy
4. In Pydroid 3, open main.py from the extracted folder.
5. Press Run.
6. The app creates/updates player_data.json in the project folder.

FILES
- main.py: Kivy user interface
- storage.py: JSON load/save and statistics helpers
- player_data.json: initial player data
- kotlin_reference/MainActivity.kt: Kotlin Compose reference implementation
- requirements.txt: Python dependency

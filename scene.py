name: FactForge 3D AI Agent

on:
  workflow_dispatch:
  schedule:
    - cron: '30 7 * * 1,4'

permissions:
  contents: read

jobs:
  render:
    runs-on: ubuntu-latest
    timeout-minutes: 60

    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4

      - name: Install 3D Rendering Tools
        run: |
          sudo apt-get update
          sudo apt-get install -y \
            blender \
            ffmpeg \
            espeak-ng \
            libegl1 \
            libgl1 \
            libopengl0 \
            libgl1-mesa-dri \
            libx11-6 \
            libxext6 \
            libxrender1 \
            xvfb

      - name: Check Blender Version
        run: |
          blender --version

      - name: Generate 3D Educational Video
        env:
          LIBGL_ALWAYS_SOFTWARE: "1"
          EGL_PLATFORM: "surfaceless"
        run: |
          xvfb-run -a python3 generate.py

      - name: Save Generated Video
        if: success()
        uses: actions/upload-artifact@v4
        with:
          name: FactForge-3D-Video
          path: output/
          retention-days: 5

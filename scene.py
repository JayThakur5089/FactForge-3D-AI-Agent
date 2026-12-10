name: FactForge 3D AI Agent

on:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  render:
    runs-on: ubuntu-24.04
    timeout-minutes: 60

    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4

      - name: Enable Ubuntu Repositories
        run: |
          sudo apt-get update
          sudo apt-get install -y software-properties-common
          sudo add-apt-repository -y universe
          sudo apt-get update

      - name: Install Rendering Tools
        run: |
          sudo apt-get install -y \
            blender \
            ffmpeg \
            espeak-ng \
            libegl1 \
            libgl1 \
            libopengl0 \
            libgl1-mesa-dri \
            xvfb

      - name: Check Tools
        run: |
          blender --version
          ffmpeg -version
          espeak-ng --version

      - name: Generate 3D Video
        env:
          LIBGL_ALWAYS_SOFTWARE: "1"
          EGL_PLATFORM: "surfaceless"
        run: |
          python3 generate.py

      - name: Upload Video
        if: success()
        uses: actions/upload-artifact@v4
        with:
          name: FactForge-3D-Video
          path: output/
          retention-days: 5

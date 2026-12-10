# FactForge 3D - zero-cost starter

A working starter for original, procedural 3D science Shorts. Generates a Blender 3D animation, English offline narration (espeak-ng), an MP4 and YouTube title/description. No paid API key.

## Local usage
Install Blender, FFmpeg and espeak-ng, then run `python generate.py`. Set `FACT_INDEX=1` to render the second fact. Outputs appear in `output/`.

## Laptop-off scheduling
1. Create your own **public** GitHub repository (only if comfortable making the code and facts public). Upload the files, including `.github/workflows/render.yml`.
2. Open Actions > Render 3D Short > Run workflow. It also has a twice-weekly schedule; GitHub schedules can be delayed or skipped.
3. Download `factforge-short` from the successful workflow's Artifacts section. Review accuracy, visuals, pronunciation and rights before publishing.
4. Upload the MP4 manually through YouTube Studio. Automated public upload is NOT configured. OAuth authorization and YouTube API audit restrictions make that a separate setup.

## Important quality and limitations
- This is **real procedural 3D**, not text-to-video AI. It has simple planet models, orbital motion and a moving camera. It is **not** cinematic Pixar quality. The default voice is robotic. It is a prototype, not a guaranteed viral content machine.
- The 10-second animation is a visual loop, while narration can be longer; the final video ends when frames end. Extend frames, design scene cuts, improve voice and add synced captions before production publishing.
- Facts are curated in `facts.json`; they are NOT automatically researched or verified by an LLM. The starter is a deterministic generator and scheduler, not yet an autonomous research agent.
- GitHub-hosted runners have resource/time limits. Public repository standard runners may be free, subject to GitHub terms. Heavy renders may time out.
- YouTube monetization requires original, authentic content. Avoid mass-produced repetitive videos and factually incorrect claims.
- Keep the repository free of credentials and secrets. Review and license-check all future third-party assets and voices.

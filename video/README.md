# Loopy launch video

~73s high-energy launch video built with **Remotion** + punchy motion graphics.

- **Resolution:** 1920×1080 @ 30fps (~2,200 frames)
- **Style:** Loopy cream/pink/teal palette, EB Garamond + Geist, fast cuts
- **Audio:** Procedural bed in `public/launch-music.wav` — drop in your licensed track anytime

## Quick start

```bash
cd video
npm install
npm run music    # generate soundtrack
npm run dev      # Remotion Studio preview
npm run render   # → out/loopy-launch.mp4
```

High quality export:

```bash
npm run render:hq
```

## Replace music

Put your track at `public/launch-music.wav` (or edit `LaunchVideo.tsx` to use `.mp3`).

## Motion graphics

Remotion-native SVG animations in `src/components/motion/` (Lottie-style, render-safe):

| Component | Use |
|-----------|-----|
| `LoopIconMotion` | Brand loop mark |
| `PipelinePulseMotion` | Pipeline energy |
| `CompressBarsMotion` | SuperCompress visual |
| `ShipCheckMotion` | Ship / done moment |

Reference Lottie JSON specs live in `src/lottie/` if you want to import into After Effects.

## Scene map (~90s)

1. Logo smash intro
2. Hook — full loop headline
3. Tavily → Firecrawl → SuperCompress
4. Coding agents montage
5. Nebius routing
6. Dashboard UI demo (loop button, timeline)
7. Terminal `loopy serve` / `loopy run`
8. Composio ship + integration grid
9. Local-first message
10. Token stats + recap
11. Rapid pipeline flash
12. CTA — tryloopy.vercel.app

# Thumbnail style guide: Stories Of Kabir and Little Glow Films

Written Nov 29 2026. Method, look and checks for every thumbnail on both channels.
Scripts: `thumbnails/src/thumb.py` (adds title, brand mark, ink pass) and `thumbnails/src/phone_check.py`
(phone-size sheet). Fonts in `thumbnails/fonts/` (Young Serif, Lora, Gloock; all SIL Open Font Licence).

## 1. What YouTube allows (checked Nov 29 2026)
- Custom thumbnails need a **verified channel** (phone verification at youtube.com/verify). Without it you
  can only pick an auto frame. (Google Help "Add custom thumbnails", answer 72431.)
- **Long videos:** 16:9. **Shorts:** 9:16. JPG or PNG. Google now allows up to 50 MB and recommends
  3840x2160 (videos) / 2160x3840 (Shorts). We deliver **1280x720 JPG under 2 MB** for long videos because
  the YouTube upload tool we use through Composio still states the old 2 MB limit; that size is sharp
  on every screen. Shorts covers: **1080x1920 JPG under 2 MB**.
- **Shorts custom thumbnails:** YouTube started letting YouTube Partner Program channels upload them on
  Jul 24 2026, "expanding to more creators over time" (YouTube blog). Channels without the upload button
  pick a frame from the video (any frame on mobile, one of three suggestions on desktop).
  The API (`thumbnails.set`) accepts Shorts once processing has finished, but only where the channel has
  the feature. Vertical videos with a 16:9 thumbnail get a 4:5 crop on Home and Subscriptions.
- There is a daily cap on custom thumbnail uploads per channel ("Daily custom thumbnail limit reached").
- Made-for-kids videos have no separate thumbnail rules, but YouTube's thumbnail policy (no violent,
  sexual or misleading images) is applied strictly to them. Nothing scary, gory or bait-and-switch.

**So for every Short:** bake the 9:16 cover in as **frame 0 of the video, replacing a frame, not adding
one** (Craft Studio, native-video: keeps duration and audio sync; every platform's frame picker and
Instagram/X previews then show it). Also upload it as the custom Shorts thumbnail once the channel has
that button. For long videos, upload the 16:9 file.

## 2. What gets clicked (what we act on)
- **A face, big and clear.** vidIQ's Jun 2026 study of 500 breakout long videos: a human face in 69%
  of all, 80% of the top 50. Genuine, well-lit expression beats an exaggerated one (only 5% used one).
  For us: the main character's face fills a quarter to a third of the frame.
- **Few words.** Median 5 words; 1-3 words is the single biggest group with text. We use **2-5 words**
  that ask a question or state a surprise the title doesn't repeat.
- **Contrast and one focus.** Heavy, easy-to-read type with a stroke or halo; uncluttered; one thing
  to look at. Nothing important in the **bottom-right corner** (YouTube's time stamp sits there).
- **Readable at phone size.** Test at 360, 160 and 120 px wide on a white and a black feed.
- **Consistent series look** so a returning child recognises the channel at a glance (Google's tips).
- **Honest.** The picture and words must be in the video. No spoilers of the twist (no flowers under
  the sheet for Maghar), but no promises the video doesn't keep. Kids' channels lose trust fast.

## 3. Stories Of Kabir
**Look:** detailed pen-and-ink storybook illustration, fine cross-hatching, dark sepia ink on warm
cream parchment, ONE accent colour: saffron (sunrise glow, marigolds). Matches the channel banner and
the videos' pen line art, but with far richer detail (the film frames themselves are too thin to read
on a phone, see §5).
**Kabir's design (keep every time):** elderly, thin, gentle; long white beard; plain white cloth cap;
white shawl over homespun kurta; wooden staff; barefoot; calm knowing smile, kind crinkled eyes.
**Type:** Young Serif. Dark ink `#2B1C10` with a cream `#F7ECD4` halo (stroke 10 px at 112-128 px
size) and a soft shadow. One key word in saffron `#C45812`. Sentence case. 2-5 words.
**Layout:** face on one side (rule of thirds), title on the open parchment side; or a scene with the
title in a calm top band (parchment fade behind it if the art is busy).
**Brand mark:** small saffron sun + "Stories Of Kabir", bottom-left (28, 660). Same on every thumbnail.
**Rule from Jaspreet (Nov 29): the cover is vertical for a Short, and Kabir must look like the Kabir in the
video.** So for every Short, draw the 1080x1920 cover with the film's own pen engine and figures
(`thumbnails/src/kabir_cover.py <film source dir> <out.png>`): the film's Kabir pushed in to about 1.4x, the
scene's own props, the title in the film's FreeSerif Bold with one saffron word. Re-run it after any change
to the film's drawings. The richer AI art below is only for long videos, and only once a matching
Kabir design is settled.
**Art route for long videos (in order):**
1. Generate the illustration with **kie.ai Nano Banana** (`google/nano-banana`, about 4 credits, 1344x768)
   through Composio, prompt = scene + the Kabir design above + the style block below. No text in the art.
   Fix small faults with `google/nano-banana-edit` (about 4 credits) instead of regenerating.
2. Free fallback when kie credits are out: an open model on our Kaggle GPU quota
   (FLUX.2 klein 4B or Qwen-Image-2512, Apache-2.0, commercial use allowed).
3. Video frames only if the film gets the detail pass and a frame reads at phone size.
Note: Craft Studio's imagery file excludes paid image APIs and ranks free hand-run routes (ChatGPT
Free, Gemini app). Those need you to generate by hand, which clashes with the no-manual-steps rule,
so kie.ai is first here at about 2 US cents an image. Your call if you'd rather go free-only.

Style block used in prompts:
> Highly detailed traditional pen-and-ink storybook illustration, fine cross-hatching and stippling,
> dark sepia-brown ink on warm aged cream parchment, like a hand-drawn engraving in a classic
> children's book. Only ONE accent colour: a soft saffron-marigold watercolour wash where described.
> Strong value contrast, clear readable silhouettes, uncluttered. No text, letters, signature,
> watermark or border.

## 4. Little Glow Films (Jelly and Beam)
Method set now; first thumbnail waits for the new **bee** Beam design in daylight (no old firefly art).
**Look:** the film's own Blender render, so the thumbnail matches what kids then watch. Bright daylight,
saturated but soft colours, toy-like 3D.
**Art route:** render a dedicated **thumbnail shot in Blender** from the episode file (Eevee, 2560x1440,
then downscaled): Jelly and Beam's faces big, both reacting to the episode's gag (the rivalry: one
smug, one outraged), a clean blurred background, the gag prop visible. Pose and expression keyed for
the still, not grabbed mid-motion. Cycles only if the GPU quota allows. kie.ai edit only to polish
(never to redraw the characters, so they stay on-model).
**Type:** rounded heavy sans (Bricolage Grotesque Bold or Outfit Bold), white with a thick dark
outline, 1-3 words (the gag: "Not my honey!"). One accent colour from the episode.
**Brand mark:** small Little Glow Films mark bottom-left, same place as Kabir's.
**Shorts:** same 9:16 frame-0 rule as §1.

## 5. Why not video frames for Kabir (checked on The Last Journey to Maghar v3)
The film's frames are thin stick-figure lines on beige with lots of empty space. At 160 px wide they
read as a blank beige card. Thumbnails need richer art than the film until the film's detail pass lands.

## 6. Checklist before showing a thumbnail
1. 2-3 options with different hooks (face / question / scene).
2. Look at each at full size: hands, faces, eyes, anything drawn wrong (fix with an edit).
3. `phone_check.py` sheet: title readable and face clear at 160 px, on light and dark feeds.
4. Nothing in the bottom-right corner; brand mark bottom-left.
5. Words are in the video; no spoiler; nothing scary.
6. 16:9 1280x720 JPG under 2 MB; for a Short also a 1080x1920 cover for frame 0.
7. Save to the video's Drive subfolder (personal account) and put the link in the tracker.
8. Nothing goes on YouTube until Jaspreet okays the pick.

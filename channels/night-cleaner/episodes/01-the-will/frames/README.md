# Episode 1 key frames (2026-12-28)
Originals 1536x2720 on Higgsfield; pass the job id as `image_references` / start frame. Local copies in `build/hf` (gitignored).

| Shot | Job id | Note |
|---|---|---|
| 1 | 5b8c372b-47f7-4f2c-af6e-85e5c00f29ea | hook, coffee pour |
| 2 | e4db5b07-d152-43bd-adc5-7f8ec70dfecd | whisper |
| 3 | 92c51260-8cec-495c-8edd-457558e072ac | tower |
| 4 | b6631bdf-d346-4e56-9167-bc3d01af5566 | third cup removed (first take cab7f793) |
| 5 | d5f28636-97b1-409c-a7b9-c417195fef61 | empty chair |
| 6 | cd678033-332f-4967-af84-70a23b8a16fb | covered portrait |
| 7 | 8d9f001c-7eb7-423c-8a9f-b9aa27d9af84 | stray hand + cup removed LOCALLY: upload `build/hf/s07f.png` (or frames/07.jpg), do not use the job id |
| 8 | 2e1ec506-f75d-481c-bf9f-845d601d3757 | footprints |
| 9 | 6b19bac1-8bcf-42a7-b728-70127809615b | stairwell |
| 10 | 99cf6ea2-85f9-41ad-8edb-a3b01121b235 | envelope |
| 11 | 1d26a957-944c-4985-8a89-8513b8160a9d | letter POV (first take 852c8c1a had four hands) |
| 12 | ebafd1ac-e453-4cca-ad71-3178236e5ce3 | one door, bun fixed (earlier takes 00270c96, d2164070) |

Logo 1d6d71cb-1411-4010-ae59-1a96a03aeb5f, banner 91f56908-770e-437d-b294-bc416c01344e → `branding/make.py`.

## Clip tests, shot 1 (5 s, 720p, 24 fps, 5 credits each, start_image = shot 1)
- A `clips/01_a.mp4`: grok_video_v15_lite, job cf0ad1b5-eadc-4daf-a916-691133d16fed. Sharp, natural pour, real push-in; crops Victor's arm at the end. About 1 minute.
- B `clips/01_b.mp4`: cinematic_studio_video_v2 std silent, job 88a2e1b6-f636-4cd6-9c09-b0474bb96273. Framing stays, softer face. About 2.5 minutes.
Recommended: A. Waiting for the user's choice.

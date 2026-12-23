# Free films: from the owner's own pictures to a new piece of the ride (23 Dec)

This is how the first new piece was made (World 1, through the rainbow circles, into World 2), without paying and without Google Flow.

1. **The free video tool:** Hugging Face Space `Upsampler/wan-2-2-14b-image-to-video` (Wan 2.2, free licence Apache 2.0). Start it with the tool `dynamic_space` of the SECOND Hugging Face connection (`Hugging_face`, small f; in the first one starting is switched off).
   Tool name `wan_2_2_14b_image_to_video_generate_video`, with `input_image` (start picture), `end_image` (end picture), `prompt`, `duration_seconds`, `steps` 4, `guidance_scale` 1, `guidance_scale_2` 1, `seed`, `randomize_seed` false.
   - **The connection cuts off after 60 seconds and the film is then lost.** 4 steps and up to 4 seconds is safe. 5 seconds with 6 steps was cut off twice.
   - **Free time per day:** 210 seconds on the owner's account. 4 seconds of film ask for 58 and use about 35. 3.5 seconds ask for 50. So about 5 pieces a day. When it is used up, the error says when it starts again. Never go around that limit.
   - Pictures need a web address: put them on the Space `mcp-tools-wan-2-2-first-last-frame.hf.space` with `curl -F files=@start.png https://.../gradio_api/upload` and use `https://.../gradio_api/file=PATH`. Neutral file names only.
   - The film comes as 480 x 832, 16 pictures a second. It shows x 0 to 480, y 10.6 to 837.4 of the film's 848.
2. **Start and end picture decide everything.** Both were the owner's own pictures, so the world stays the owner's world. Pictures: `Studio/for-kling/longer-world-1.png` (ride picture 0), `Studio/free-films/picture-rainbow-circles-in-world-1.png` (picture 12 of the second Flow film; laundry and cloud painted out with `clean_mid.py`, `tint_mid.py`), `Studio/for-kling/longer-world-2.png` (ride picture 148).
3. `speed.py` measures how fast the walls come closer, `smooth.py` makes 30 pictures a second (RIFE 4.25 lite, MIT, `huggingface.co/t9749/rife-4.25-lite-onnx`, into `dl/m_rife425l/model.onnx`) and evens out the speed.
4. `sharp.py` makes 720 x 1248 (the ride's own sharpener). `mix_new.py` makes the sound: the film's own music, a whoosh and bells at each rainbow circle, a splash at the blue ring.
5. `join.py` puts it together: ride pictures 0 to 47 (the original), the new piece, then the ride from picture 148 to the end. Picture 48 of the ride is the same view as picture 0, that is why the join cannot be seen.

The films as they came out of the tool are in `Studio/free-films/`.

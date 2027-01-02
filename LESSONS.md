# Lessons

What we learned while tuning MertVox for Turkish, December 2026 and January 2027. The judge was **one listener** in blind tests, so read the numbers as hints, not as proof.

## What worked

| Lesson | Evidence |
|---|---|
| Match the reference voice to the feeling of the text. | The biggest step: 6 of 8 readings human-like and 6 of 8 emotional in one round. |
| Use a lively Turkish speaking style and convert it to a clean voice. | 7 of 10 human-like with converted lively references; 0 of 2 with the plain donor voice in the round before. |
| Give every language a reference from a native reader. | Words were right in 11 languages. In Chinese two of seven voices gave long broken noise, in Arabic and Italian one of two: always check the words. |
| Take the reference from the saddest passage of a reader, not from any lively one. | Software measure, not a listener: 0 is neutral, 1 an actor's sad reading. English went from -0.04 to 0.65 on average, Italian from -0.09 to 0.56. German, Chinese, Indonesian and Japanese did not improve. |
| Turn the treble of the reference down (14 dB above 6 kHz) when the readings hiss. | The listener heard hiss in most sad readings before and none after, but found them a little dull. The hiss follows the reference. |
| Read the whole text in one pass. | Joined sentences sounded like different speakers. |
| Temperature 0.8, guidance 1.5, 10 steps. | Kept as the winner over many rounds. |
| Normal punctuation. | 4 of 6, against 2 of 6 with the commas removed. |
| For a male voice, write a text whose feeling changes from sentence to sentence, joined with words such as "sonra", "üstelik" or "-ken". | One listener, a few clips: texts with one feeling sounded like reading aloud, whatever the reference voice. |
| Drop readings that get rough towards the end. | The listener heard crackle at the end of one reading and called another cleaner; noise between the harmonics in the last third agreed (-9.6 and -13.0 dB). |
| Choose a bright donor for the voice colour. | The listener called the first male voice muffled. Its donor recording was already about 10 dB weaker above 4 kHz than others, and the engine copies that. |
| For a male voice, use the donor's plain recording as the reference, without voice conversion and without a treble boost. | Software measure: a melody closer to real speakers, and for two of four donors much less hiss (-32 to -39 dB, real recordings -35, converted references -22 to -27). The other two stay at -23 to -30. One listener liked all four voices, but still heard that they are AI and found them too fast. |
| Guidance 2.0 for these plain recordings. | Software measure, few readings: more even from seed to seed than 1.5. |
| Make many takes and choose. | The same settings give a great take and a robotic one. |
| 30 % of the Turkish adapter. | At 100 % the female voice turned male in our test. |

## Learning from conversations (version 0.9.0)

About 7 hours of a podcast (three people), 3 hours of recorded conversations (15 men) and half an hour of the old reading voice; LoRA of rank 32 on all layers, learning rate 1e-4, 16 clips per step.

- **Train the layers that draw the sound too.** Earlier runs trained only the large language model and changed almost nothing (0.2-0.3 %). With all layers it fell by about 1 % at most.
- **Stop early.** After 89 steps one word was wrong in 32 readings. After 267 steps the readings became too fast (6.1-6.4 syllables per second).
- **Always give a reference of the same person, and keep the share of each speaker small.** In the first run the engine listened less and less to its reference voice and had to stop at step 178. With both changes it lasted until step 283. `savrin` still moved away from its reference (similarity 0.85 to 0.80 at step 89); `varen` did not (0.89 to 0.88).
- **The result is small.** Blind, one listener, two pairs per voice (one from each run, both after 89 steps): the trained weights were chosen in 2 of 2 for `varen` and 1 of 2 for `savrin`, and the listener called the clips almost the same. Our software score saw no clear difference (varen 17 to 18, savrin 32 to 36 of 100, 16 readings each). So only `varen` uses them.

## Choosing five English voices (version 0.10.0)

Measured by software only; nobody has listened yet. 41 recordings (Kyutai donations, VCTK) read two texts, the best went on to seven more: 40 readings for each of the five voices.

- **Guidance 2.0 instead of 1.5 matters most for a plain recording.** 8 voices, 2 texts, 3 seeds, the same 48 readings each time, wrong words: 58 at 1.5 and 1 at 2.0. The voice also stayed closer to its recording (similarity 0.75 and 0.83).
- **The Turkish adapter steadies English too.** Without it there were 84 (1.5) and 51 (2.0) wrong words, mostly from readings that broke or jumped in pitch.
- **Count the broken readings, not only the average.** Several studio recordings had the best average score but broke in 10 to 20 % of the readings. The chosen five: 198 of 200 without lost words, jumps in pitch or pauses over 2.2 seconds.
- **A recording without pauses gives readings without pauses.** One long sentence, read without a break, made the engine rush on between sentences.
- The old voice `en` passed the same check in 6 of 12 readings at guidance 1.5 and in 9 of 12 at 2.0. Since version 0.10.1 `en` and `en-sad` read at 2.0 too: 58 of 60 readings of four texts passed (29 of 30 each). The two others had one pause that was too long.

## What did not work

| Idea | Result |
|---|---|
| Using our own best reading as the next reference voice | 2 of 6 human-like, 0 of 6 emotional |
| Writing the feeling as an instruction before the text | 1 of 4 |
| Rewriting the text into very casual speech | 0 of 4 |
| Longer reference recordings | 1 of 4 |
| Fine-tuning on Turkish audiobooks | 1 of 4 |
| Fine-tuning on emotional speech, with and without the feeling written before the text | Software measures, not a listener. In three runs the test loss fell by only 0.2-0.3 %. After the largest one (54 hours, 12 languages) "very surprised" was not livelier than "flat" and 14 of 24 Turkish readings had a fault, against 5 of 24 before. The weights were not published. |
| Our own Turkish adapter from 5 hours of read sentences (805 speakers) | The test loss fell by 4 %, but words were wrong in 3 of 12 readings. Joining sentences into longer clips made it worse: 9 of 15 |
| Training on the listener's ratings | no better than chance (0.500) |
| Giving the transcript of the reference as well | less sad on average, and half of the Chinese readings broke |
| Adding breaths | did not raise the ratings |
| Making single words shorter to vary the rhythm | the listener found the reading too fast; lengthen the important words instead |
| Shortening pauses a lot | sounds rushed. We cut one reading from 18.9 to 15.0 seconds and the listener called it too fast. Count syllables per second with the pauses: 5.9-6.3 was too fast, 4.9-5.35 brought no complaint |
| Automatic scores for "human-like" | none separated good readings from bad ones; the ear decides |

## Speed

All measured on one Mac (M5 Pro), mostly single runs with other programs open.

| Change | Effect |
|---|---|
| float16 instead of float32 on the graphics chip | about twice as fast, half the memory |
| Attention only over the filled part of the cache, small Metal programs, joined matrices | one reading from 0.85 to 1.73 seconds of speech per second of work, in float32 |
| Several takes of a text side by side | about 6-7 instead of 3.5 for three takes |
| Reading the stop signal one step later, so that the GPU never waits | 2.9 to 3.45 |
| Large language model on the processor, the rest on the card | 2.9 GB on the card instead of 6.3; 0.9-1.8 instead of 1.2-3.0 |
| MLX instead of PyTorch | the same speed for one take (3.5), so we kept one engine for all systems |
| 8-bit language models (MLX) | a little faster (4.1), but the word check failed in 2 of 12 readings, against 0 of 12 in float16 |

Same texts and seeds, 12 readings per side, checked by software: 0 and 3 of 255 words wrong with the new engine (takes together, single) and 7 with the old one. All 3, and 3 of the 7, are a subtitle credit that the speech recogniser adds itself. Length, pace and hiss were in the same range. Fewer solver steps would be faster too, but published tests found more wrong words, so we kept 10.

## Technical traps

- **Tiny numeric changes give another take.** Solver rounding, cache size and weight precision each change the reading, like a new seed. That does not make it better or worse. Do not judge a change by one take.
- **16-bit attention on Apple GPUs.** With PyTorch 2.9.1, `is_causal=True`, 16-bit weights and gradients off, attention was wrong by 36-55 %. An explicit mask fixes it (see `training/train_mac.py`). The cause is [PyTorch issue 195910](https://github.com/pytorch/pytorch/issues/195910). `fast.py` makes speech in float16 on Apple GPUs and never uses `is_causal=True`.
- **float16, not bfloat16, on Apple GPUs.** After the prompt the state of the language model was 0.1-0.2 % away from float32 with float16 and 0.6-1.2 % with bfloat16 (4 texts).
- **The GPU may write into memory that is already free.** `tensor.to("cpu", non_blocking=True)` on an Apple GPU returns before the numbers arrive. When the new tensor was dropped at once, the program crashed later somewhere else. `fast.py` copies into a tensor it keeps.
- **PyTorch is pinned to 2.9.1.** With 2.16.0 VoxCPM 2.0.3 does not start (`torch.jit.script` is missing).
- **The small adapter is close to the full model.** Adapter and full weights differ by about 7 % of the change, through rounding. In 8 readings each, both had all words right; 6 and 2 passed our pause check. That is too few to call one better.

- **A 16-bit loss hides slow progress.** `training/train_mac.py` used a 16-bit mask, so the loss was rounded to steps of 0.004 and a slow run looked as if it had stopped. The mask is now float32. Runs made with the older script may have been ended too early.

- **One-pass `loudnorm` in ffmpeg damages short speech.** It changes the gain while it runs: the first 0.2 seconds crackled and the level drifted by 5 dB. Measure the loudness first, then apply one constant gain.

## How to test a change

1. Change one thing. Keep the current settings as the comparison.
2. Use new texts, the same seeds, and no hand-picking.
3. Drop readings with wrong words or pauses, by the same rule for both sides.
4. Let a person rate at most four clips without knowing which is which.
5. Repeat with other texts before you believe it.

## Open problems

Emotion on demand, the same quality on every text, real readings and speed on NVIDIA and AMD GPUs and on Windows and Linux computers, and ratings by native speakers of other languages. Training on emotional speech did not solve the first one for us. We now work on the text and on the tone of single words.

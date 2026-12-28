# Train on your own recordings

`training/train_mac.py` trains a LoRA adapter for VoxCPM2 on an Apple Silicon Mac. It was tested on a 24 GB M5 Pro. On NVIDIA use the [official VoxCPM training scripts](https://github.com/OpenBMB/VoxCPM).

Be realistic: our own Turkish trainings made **no difference the listener could hear**. Try a better reference voice first; it needs no training.

## 1. Recordings

- Only recordings whose licence or speaker allows training. Being online is not permission.
- Clean speech, 3-15 seconds per file, one speaker per file, at least two files per speaker.
- Exact text of what is said. Keep about 5 % for testing.

`data.jsonl`, one recording per line:

```json
{"audio": "/data/anna-001.wav", "text": "I opened the door, and nobody was there.", "speaker": "anna", "test": false}
```

## 2. Train

```bash
python training/train_mac.py data.jsonl --name my-voice --steps 600
```

Files go to `trained/my-voice/step-N.safetensors`. If memory runs out, add `--micro 2`. The test loss should fall; stop when it rises.

## 3. Use it and compare

```bash
mertvox say "TEXT" --adapter trained/my-voice/step-600.safetensors --takes 6
mertvox say "TEXT" --takes 6 --out output-without
```

For Turkish your adapter is added on top of the built-in one; for every other language it replaces it. Listen to both without knowing which is which. A lower loss alone proves nothing.

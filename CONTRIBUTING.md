# Add your model's result

Failures are as useful as passes. One run on your own hardware is enough.

1. Fork the repo, then `cp models.example.json models.json` and fill in your endpoint and model tag. Use a clear run
   name such as `qwen4-35b-q4-rtx4090`: it becomes the file name.
2. Say what it runs on, then run the gate:

   ```sh
   export GATE_HARDWARE="Ollama on Linux (RTX 4090 24 GB, all on GPU)"    # PowerShell: $env:GATE_HARDWARE = "..."
   python test1-python/run.py qwen4-35b-q4-rtx4090
   ```

   This writes `test1-python/results/<name>.json` and copies the model's code to `test1-python/solutions/<name>/`.
   A run stops after 50 minutes.
3. Add `"by": "your-github-name"` to the results file.
4. Run `python regrade.py`. It grades your saved code again and must match your result.
5. Open a pull request with those two paths. The same check runs on it.

**Please don't** edit the model's code, retry until it passes without saying so, or include `models.json` (it is ignored
by git because it can hold your server address).

Test 2 works the same way with `python test2-gdscript/run.py <name>`, and needs Godot 4.6. It is not re-graded
automatically yet.

Found a gap in the hidden tests, or a wrong solution they let through? Open an issue. That is worth more than another
passing model.

# Additional Hindi voices

The four reference clips use the same original line so you can compare how each voice sounds. The names in the app are aliases for synthetic voices.

> पहली बारिश की वो शाम आज भी याद है। स्टेशन पर सब लोग जल्दी में थे, और हम एक छोटी सी दुकान पर चाय पी रहे थे।

| File | Hindi voice | Description |
| --- | --- | --- |
| `meera.wav` | `hf_alpha` | Female, clear and steady |
| `kavya.wav` | `hf_beta` | Female, soft and calm |
| `kabir.wav` | `hm_psi` | Male, warm and measured |
| `rohan.wav` | `hm_omega` | Male, bright and lively |

These clips were synthesized locally with the [Hindi presets](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) from [Kokoro-82M v1.0](https://huggingface.co/hexgrad/Kokoro-82M) using the [ONNX Community FP16 conversion](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231), expanded to FP32 for CPU inference. Both model repositories list [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).

The app uses the 24 kHz, 16-bit mono WAV files as references. Each clip measures −19.5 LUFS integrated so voice previews play at a consistent level. Running the app does not require Kokoro or any of its model files.

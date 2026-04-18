import json
import os
import sys

from faster_whisper import WhisperModel


def main():
    input_path = "input/video.mp4"
    output_path = "output/asr.json"
    os.makedirs("output", exist_ok=True)

    compute_type = "float16"
    try:
        import torch
        if torch.cuda.is_available():
            print("CUDA detected, using GPU")
            compute_type = "float16"
        else:
            print("CUDA not available, using CPU")
            compute_type = "int8"
    except ImportError:
        print("torch not found, checking cuda directly")
        try:
            import subprocess
            result = subprocess.run(["nvidia-smi"], capture_output=True, text=True)
            if result.returncode == 0:
                print("CUDA detected via nvidia-smi, using GPU")
                compute_type = "float16"
            else:
                print("CUDA not available, using CPU")
                compute_type = "int8"
        except FileNotFoundError:
            print("nvidia-smi not found, using CPU")
            compute_type = "int8"

    print(f"Loading whisper model (large-v2)...")
    model = WhisperModel("large-v2", device="cuda", compute_type=compute_type)

    print(f"Transcribing {input_path}...")
    segments, info = model.transcribe(
        input_path,
        language="zh",
        beam_size=5,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500)
    )

    print(f"Detected language: {info.language} (probability: {info.language_probability:.2f})")

    results = []
    total = sum(1 for _ in segments)
    for i, segment in enumerate(segments):
        results.append({
            "text": segment.text.strip(),
            "start": round(segment.start, 2),
            "end": round(segment.end, 2)
        })
        print(f"[{i+1}/{total}] {segment.start:.2f}s -> {segment.end:.2f}s: {segment.text.strip()}")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nSaved {len(results)} segments to {output_path}")


if __name__ == "__main__":
    main()
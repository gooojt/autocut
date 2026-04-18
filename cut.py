import json
import subprocess
import os


def main():
    input_video = "input/video.mp4"
    groups_path = "output/groups.json"
    output_dir = "clips"
    
    os.makedirs(output_dir, exist_ok=True)
    
    with open(groups_path, "r", encoding="utf-8") as f:
        groups = json.load(f)
    
    for i, group in enumerate(groups, 1):
        clip_path = os.path.join(output_dir, f"clip_{i:03d}.mp4")
        start = group["start"]
        end = group["end"]
        text = group["text"]
        
        cmd = [
            "ffmpeg",
            "-y",
            "-ss", str(start),
            "-i", input_video,
            "-t", str(end - start),
            "-c", "copy",
            "-avoid_negative_ts", "make_zero",
            clip_path
        ]
        
        print(f"Creating clip_{i:03d}.mp4: {start:.2f}s -> {end:.2f}s")
        print(f"  Text: {text[:50]}...")
        
        subprocess.run(cmd, capture_output=True)
    
    print(f"\nCreated {len(groups)} clips in {output_dir}/")


if __name__ == "__main__":
    main()
import json
import os
from faster_whisper import WhisperModel


def main():
    input_dir = "output/mixed"
    output_path = "output/mixed_asr.json"
    
    # 加载模型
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
        print("torch not found, using CPU")
        compute_type = "int8"
    
    print("Loading whisper model (large-v2)...")
    model = WhisperModel("large-v2", device="cuda", compute_type=compute_type)
    
    # 获取视频文件
    video_files = []
    for file in os.listdir(input_dir):
        if file.endswith(".mp4"):
            video_files.append(file)
    
    if not video_files:
        print("No video files found in", input_dir)
        return
    
    results = []
    
    for video_file in video_files:
        video_path = os.path.join(input_dir, video_file)
        print(f"Processing {video_file}...")
        
        # 语音识别
        segments, info = model.transcribe(
            video_path,
            language="zh",
            beam_size=5,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500)
        )
        
        # 转换为列表以便多次使用
        segments_list = list(segments)
        
        # 提取完整文本
        full_text = " ".join([segment.text.strip() for segment in segments_list])
        
        # 获取视频时长（从最后一个segment的end时间）
        end_time = segments_list[-1].end if segments_list else 0
        
        # 构建结果
        result = {
            "file": video_file,
            "text": full_text.strip(),
            "start": 0,
            "end": round(end_time, 2)
        }
        
        results.append(result)
        print(f"  Text: {full_text[:100]}...")
        print(f"  Duration: {end_time:.2f}s")
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nProcessed {len(video_files)} videos")
    print(f"Saved results to {output_path}")


if __name__ == "__main__":
    main()
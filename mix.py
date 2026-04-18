import os
import random
import subprocess
import json


def get_video_duration(video_path):
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        return float(result.stdout.strip())
    return 0


def get_video_files(directory):
    videos = []
    for file in os.listdir(directory):
        if file.endswith(".mp4"):
            video_path = os.path.join(directory, file)
            duration = get_video_duration(video_path)
            if duration > 0:
                videos.append({"path": video_path, "duration": duration})
    return videos


def generate_mixed_video(real_clips, ai_clips, target_duration=60, max_ai_in_a_row=2):
    clips = []
    total_duration = 0
    ai_count = 0
    
    while total_duration < target_duration - 10:
        # 计算当前比例
        real_ratio = sum(c["duration"] for c in clips if c["type"] == "real") / max(total_duration, 1)
        
        # 决定下一段类型
        if ai_count >= max_ai_in_a_row:
            # 必须选real
            clip_type = "real"
            clip_pool = real_clips
        else:
            # 根据比例决定
            if real_ratio < 0.6 and real_clips:
                clip_type = "real"
                clip_pool = real_clips
            elif ai_clips:
                clip_type = "ai"
                clip_pool = ai_clips
            else:
                clip_type = "real"
                clip_pool = real_clips
        
        if not clip_pool:
            break
        
        # 随机选择一个视频
        clip = random.choice(clip_pool)
        
        # 检查添加后是否超过目标时长+10
        if total_duration + clip["duration"] > target_duration + 10:
            continue
        
        # 添加到序列
        clips.append({"type": clip_type, "path": clip["path"], "duration": clip["duration"]})
        total_duration += clip["duration"]
        
        # 更新AI计数
        if clip_type == "ai":
            ai_count += 1
        else:
            ai_count = 0
    
    return clips


def create_video_from_clips(clips, output_path):
    # 创建临时文件列表
    temp_list = "temp_clips.txt"
    with open(temp_list, "w", encoding="utf-8") as f:
        for clip in clips:
            f.write(f"file '{clip['path']}'\n")
    
    # 使用ffmpeg拼接
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", temp_list,
        "-c", "copy",
        output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # 清理临时文件
    if os.path.exists(temp_list):
        os.remove(temp_list)
    
    return result.returncode == 0


def main():
    real_clips_dir = "clips"
    ai_clips_dir = "ai_clips"
    output_dir = "output/mixed"
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取视频文件
    real_clips = get_video_files(real_clips_dir)
    ai_clips = get_video_files(ai_clips_dir)
    
    if not real_clips:
        print("Error: No real clips found in", real_clips_dir)
        return
    
    if not ai_clips:
        print("Warning: No AI clips found in", ai_clips_dir)
        print("Using real clips only")
    
    # 生成视频数量
    num_videos = 2
    target_duration = 60
    
    for i in range(1, num_videos + 1):
        # 设置随机种子（伪随机）
        random.seed(i * 42)
        
        # 生成混剪序列
        clips = generate_mixed_video(real_clips, ai_clips, target_duration)
        
        if not clips:
            print(f"Error: Could not generate clips for video {i}")
            continue
        
        # 计算实际时长
        total_duration = sum(c["duration"] for c in clips)
        
        # 输出路径
        output_path = os.path.join(output_dir, f"video_{i:03d}.mp4")
        
        # 创建视频
        print(f"Creating video {i:03d}...")
        print(f"  Target duration: {target_duration}s")
        print(f"  Actual duration: {total_duration:.2f}s")
        print(f"  Clips: {len(clips)} (Real: {sum(1 for c in clips if c['type'] == 'real')}, AI: {sum(1 for c in clips if c['type'] == 'ai')})")
        
        success = create_video_from_clips(clips, output_path)
        
        if success:
            print(f"  Saved to: {output_path}")
        else:
            print(f"  Failed to create video")
        
        print()


if __name__ == "__main__":
    main()
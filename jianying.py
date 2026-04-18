import json
import os


def get_video_files(directory):
    """获取目录下的视频文件"""
    videos = []
    for file in sorted(os.listdir(directory)):
        if file.endswith(".mp4"):
            video_path = os.path.abspath(os.path.join(directory, file))
            videos.append({
                "file": file,
                "path": video_path
            })
    return videos


def get_broll_files(directory):
    """获取空镜素材文件"""
    brolls = []
    if os.path.exists(directory):
        for file in os.listdir(directory):
            if file.endswith(".mp4"):
                broll_path = os.path.abspath(os.path.join(directory, file))
                brolls.append({
                    "file": file,
                    "path": broll_path
                })
    return brolls


def calculate_video_duration(video_file):
    """计算视频时长（模拟，实际项目中可以使用ffprobe）"""
    # 这里使用文件名中的数字作为时长参考，实际项目中应该使用真实时长
    import re
    match = re.search(r'_([0-9]+)\.mp4', video_file)
    if match:
        return int(match.group(1)) / 10
    return 10.0  # 默认10秒


def generate_jianying_project(mixed_dir, broll_dir, broll_map_path, output_path):
    """生成剪映草稿工程文件"""
    # 读取broll映射
    with open(broll_map_path, "r", encoding="utf-8") as f:
        broll_map = json.load(f)
    
    # 获取混剪视频
    mixed_videos = get_video_files(mixed_dir)
    
    # 获取空镜素材
    broll_files = get_broll_files(broll_dir)
    default_broll = broll_files[0] if broll_files else None
    
    # 如果没有混剪视频，创建模拟数据
    if not mixed_videos:
        print("Warning: No mixed videos found, using simulated data")
        # 模拟5个混剪视频
        for i in range(1, 6):
            video_file = f"video_{i:03d}.mp4"
            video_path = os.path.abspath(os.path.join(mixed_dir, video_file))
            mixed_videos.append({
                "file": video_file,
                "path": video_path
            })
    
    # 构建项目结构
    project = {
        "tracks": [
            {
                "type": "video",
                "clips": []
            },
            {
                "type": "video",
                "clips": []
            }
        ]
    }
    
    # 轨道1：口播视频
    track1_clips = []
    current_time = 0.0
    
    for video in mixed_videos:
        duration = calculate_video_duration(video["file"])
        track1_clips.append({
            "file": video["file"],
            "path": video["path"],
            "start": round(current_time, 2),
            "end": round(current_time + duration, 2),
            "type": "video"
        })
        current_time += duration
    
    # 轨道2：空镜
    track2_clips = []
    current_time = 0.0
    
    # 按时间顺序处理每个口播视频
    for clip in track1_clips:
        clip_duration = clip["end"] - clip["start"]
        
        # 查找对应的broll
        matched_brolls = []
        for item in broll_map:
            if item["file"] == clip["file"]:
                matched_brolls = item.get("broll", [])
                break
        
        # 转换broll文件名到完整路径
        broll_paths = []
        for broll_file in matched_brolls:
            for broll in broll_files:
                if broll["file"] == broll_file:
                    broll_paths.append(broll)
                    break
        
        # 如果没有匹配的空镜，使用默认素材
        if not broll_paths and default_broll:
            broll_paths = [default_broll]
        
        # 平均分配空镜到时间轴
        if broll_paths:
            num_brolls = len(broll_paths)
            segment_duration = clip_duration / num_brolls
            
            for i, broll in enumerate(broll_paths):
                segment_start = clip["start"] + (i * segment_duration)
                segment_end = clip["start"] + ((i + 1) * segment_duration)
                
                track2_clips.append({
                    "file": broll["file"],
                    "path": broll["path"],
                    "start": round(segment_start, 2),
                    "end": round(segment_end, 2),
                    "type": "video"
                })
        else:
            # 兜底：使用第一个口播视频作为空镜
            track2_clips.append({
                "file": clip["file"],
                "path": clip["path"],
                "start": clip["start"],
                "end": clip["end"],
                "type": "video"
            })
    
    # 确保轨道不为空
    if not track1_clips:
        # 兜底：创建一个默认视频
        video_file = "default_video.mp4"
        video_path = os.path.abspath(os.path.join(mixed_dir, video_file))
        track1_clips.append({
            "file": video_file,
            "path": video_path,
            "start": 0.0,
            "end": 10.0,
            "type": "video"
        })
    
    if not track2_clips:
        # 兜底：使用第一个轨道的内容
        if track1_clips:
            clip = track1_clips[0]
            track2_clips.append({
                "file": clip["file"],
                "path": clip["path"],
                "start": clip["start"],
                "end": clip["end"],
                "type": "video"
            })
    
    # 更新项目结构
    project["tracks"][0]["clips"] = track1_clips
    project["tracks"][1]["clips"] = track2_clips
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=2)
    
    print(f"Generated Jianying project with {len(track1_clips)} clips in track 1 and {len(track2_clips)} clips in track 2")
    print(f"Saved to {output_path}")
    
    return project


def main():
    mixed_dir = "output/mixed"
    broll_dir = "broll"
    broll_map_path = "output/broll_map.json"
    output_path = "output/jianying_project.json"
    
    # 确保mixed目录存在
    os.makedirs(mixed_dir, exist_ok=True)
    
    generate_jianying_project(mixed_dir, broll_dir, broll_map_path, output_path)


if __name__ == "__main__":
    main()
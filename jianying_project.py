import json
import os
import shutil
import platform


def create_project_structure(output_dir):
    """创建工程目录结构"""
    project_dir = os.path.join(output_dir, "output_project")
    
    # 创建主目录
    os.makedirs(project_dir, exist_ok=True)
    
    # 创建media目录及其子目录
    media_dir = os.path.join(project_dir, "media")
    os.makedirs(os.path.join(media_dir, "real"), exist_ok=True)
    os.makedirs(os.path.join(media_dir, "ai"), exist_ok=True)
    os.makedirs(os.path.join(media_dir, "broll"), exist_ok=True)
    os.makedirs(os.path.join(media_dir, "clips"), exist_ok=True)
    
    return project_dir


def copy_files(source_dir, target_dir, file_pattern="*.mp4"):
    """复制文件到目标目录"""
    import glob
    files = glob.glob(os.path.join(source_dir, file_pattern))
    
    for file in files:
        filename = os.path.basename(file)
        target_path = os.path.join(target_dir, filename)
        shutil.copy2(file, target_path)
        print(f"Copied {filename} to {target_dir}")
    
    return len(files)


def generate_timeline(media_dir, broll_map_path):
    """生成timeline.json"""
    # 读取broll映射
    broll_map = []
    if os.path.exists(broll_map_path):
        with open(broll_map_path, "r", encoding="utf-8") as f:
            broll_map = json.load(f)
    
    # 获取clips目录下的视频
    clips_dir = os.path.join(media_dir, "clips")
    broll_dir = os.path.join(media_dir, "broll")
    
    clips = []
    for file in sorted(os.listdir(clips_dir)):
        if file.endswith(".mp4"):
            clips.append(file)
    
    brolls = []
    for file in os.listdir(broll_dir):
        if file.endswith(".mp4"):
            brolls.append(file)
    
    # 构建timeline
    timeline = {
        "tracks": [
            {
                "name": "main",
                "type": "video",
                "clips": []
            },
            {
                "name": "broll",
                "type": "video",
                "clips": []
            }
        ]
    }
    
    # 主轨道（口播）
    current_time = 0.0
    for clip in clips:
        clip_path = os.path.join("media", "clips", clip)
        # 模拟时长
        duration = 10.0
        
        timeline["tracks"][0]["clips"].append({
            "file": clip_path,
            "start": round(current_time, 2),
            "end": round(current_time + duration, 2)
        })
        current_time += duration
    
    # 空镜轨道
    current_time = 0.0
    for clip in clips:
        clip_duration = 10.0
        
        # 查找对应的broll
        matched_brolls = []
        for item in broll_map:
            if item["file"] == clip:
                matched_brolls = item.get("broll", [])
                break
        
        # 如果没有匹配的broll，使用默认broll
        if not matched_brolls and brolls:
            matched_brolls = brolls[:3]
        
        # 平均分配空镜
        if matched_brolls:
            num_brolls = len(matched_brolls)
            segment_duration = clip_duration / num_brolls
            
            for i, broll in enumerate(matched_brolls):
                broll_path = os.path.join("media", "broll", broll)
                segment_start = current_time + (i * segment_duration)
                segment_end = current_time + ((i + 1) * segment_duration)
                
                timeline["tracks"][1]["clips"].append({
                    "file": broll_path,
                    "start": round(segment_start, 2),
                    "end": round(segment_end, 2)
                })
        
        current_time += clip_duration
    
    return timeline


def generate_import_guide(project_dir):
    """生成导入指南"""
    guide_content = "# 剪映工程导入指南\n\n"
    guide_content += "## 步骤1：打开剪映\n"
    guide_content += "1. 启动剪映软件\n"
    guide_content += "2. 点击「导入」按钮\n\n"
    guide_content += "## 步骤2：导入媒体文件\n"
    guide_content += "1. 选择 `media` 目录\n"
    guide_content += "2. 导入所有视频文件\n\n"
    guide_content += "## 步骤3：导入时间线\n"
    guide_content += "1. 点击「文件」→「导入」→「导入时间线」\n"
    guide_content += "2. 选择 `timeline.json` 文件\n\n"
    guide_content += "## 步骤4：调整细节\n"
    guide_content += "1. 检查视频轨道对齐情况\n"
    guide_content += "2. 调整空镜位置和时长\n"
    guide_content += "3. 添加转场效果（可选）\n\n"
    guide_content += "## 注意事项\n"
    guide_content += "- 确保所有媒体文件路径正确\n"
    guide_content += "- 如果遇到导入失败，请检查文件格式是否支持\n"
    guide_content += "- 建议使用剪映最新版本\n"
    
    guide_path = os.path.join(project_dir, "import_guide.txt")
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(guide_content)
    
    return guide_path


def generate_open_bat(project_dir):
    """生成一键打开批处理文件"""
    if platform.system() == "Windows":
        bat_content = "@echo off\n"
        bat_content += "echo 打开剪映工程目录...\n"
        bat_content += f"explorer \"{project_dir}\"\n"
        bat_content += "echo.\n"
        bat_content += "echo 请按照 import_guide.txt 中的步骤导入剪映\n"
        bat_content += "echo.\n"
        bat_content += "pause\n"
        
        bat_path = os.path.join(project_dir, "open_project.bat")
        with open(bat_path, "w", encoding="utf-8") as f:
            f.write(bat_content)
        
        # 设置执行权限
        os.chmod(bat_path, 0o755)
        
        return bat_path
    return None


def main():
    """主函数"""
    # 输入目录
    input_dirs = {
        "clips": "clips",
        "broll": "broll",
        "output": "output"
    }
    
    # 创建工程结构
    project_dir = create_project_structure(input_dirs["output"])
    media_dir = os.path.join(project_dir, "media")
    
    # 复制文件
    print("=== 复制媒体文件 ===")
    copy_files(input_dirs["clips"], os.path.join(media_dir, "clips"))
    copy_files(input_dirs["broll"], os.path.join(media_dir, "broll"))
    
    # 生成timeline.json
    print("\n=== 生成时间线 ===")
    broll_map_path = os.path.join(input_dirs["output"], "broll_map.json")
    timeline = generate_timeline(media_dir, broll_map_path)
    
    timeline_path = os.path.join(project_dir, "timeline.json")
    with open(timeline_path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)
    
    print(f"Generated timeline.json")
    
    # 生成导入指南
    print("\n=== 生成导入指南 ===")
    guide_path = generate_import_guide(project_dir)
    print(f"Generated import_guide.txt")
    
    # 生成一键打开批处理文件
    print("\n=== 生成一键打开文件 ===")
    bat_path = generate_open_bat(project_dir)
    if bat_path:
        print(f"Generated open_project.bat")
    
    print("\n=== 工程创建完成 ===")
    print(f"工程目录: {project_dir}")
    print("请按照以下步骤操作:")
    print("1. 运行 open_project.bat 打开工程目录")
    print("2. 按照 import_guide.txt 中的步骤导入剪映")
    print("3. 调整视频轨道和空镜位置")


if __name__ == "__main__":
    main()
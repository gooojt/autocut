import json
import os
import shutil


def load_timeline(json_path):
    """加载时间轴JSON文件"""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def process_timeline(timeline_data, output_dir):
    """处理时间轴数据"""
    project_dir = os.path.join(output_dir, "output_project")
    media_dir = os.path.join(project_dir, "media")
    
    # 创建目录结构
    os.makedirs(os.path.join(media_dir, "clips"), exist_ok=True)
    os.makedirs(os.path.join(media_dir, "broll"), exist_ok=True)
    
    # 提取主轨道和空镜轨道
    main_track = None
    broll_track = None
    
    for track in timeline_data.get("tracks", []):
        if track.get("id") == "main":
            main_track = track
        elif track.get("id") == "broll":
            broll_track = track
    
    # 生成broll映射
    broll_map = []
    if main_track and broll_track:
        for main_clip in main_track.get("clips", []):
            # 查找时间重叠的空镜
            matched_brolls = []
            for broll_clip in broll_track.get("clips", []):
                # 检查时间重叠
                if not (broll_clip["end"] <= main_clip["start"] or broll_clip["start"] >= main_clip["end"]):
                    matched_brolls.append(os.path.basename(broll_clip["file"]))
            
            broll_map.append({
                "file": os.path.basename(main_clip["file"]),
                "broll": matched_brolls[:3]  # 最多3个空镜
            })
    
    # 保存broll映射
    broll_map_path = os.path.join(output_dir, "broll_map.json")
    with open(broll_map_path, "w", encoding="utf-8") as f:
        json.dump(broll_map, f, ensure_ascii=False, indent=2)
    
    return broll_map


def generate_project(timeline_data, output_dir):
    """生成剪映工程"""
    # 处理时间轴
    broll_map = process_timeline(timeline_data, output_dir)
    
    # 生成工程结构
    project_dir = os.path.join(output_dir, "output_project")
    
    # 保存timeline.json到工程目录
    timeline_path = os.path.join(project_dir, "timeline.json")
    with open(timeline_path, "w", encoding="utf-8") as f:
        json.dump(timeline_data, f, ensure_ascii=False, indent=2)
    
    # 生成导入指南
    generate_import_guide(project_dir)
    
    # 生成一键打开批处理文件
    generate_open_bat(project_dir)
    
    print(f"剪映工程已生成到: {project_dir}")
    print(f"Broll映射已生成到: {os.path.join(output_dir, 'broll_map.json')}")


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
    
    guide_path = os.path.join(project_dir, "import_guide.txt")
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(guide_content)


def generate_open_bat(project_dir):
    """生成一键打开批处理文件"""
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


def main():
    """主函数"""
    # 输入文件
    timeline_json = "timeline.json"
    output_dir = "output"
    
    if not os.path.exists(timeline_json):
        print(f"错误：{timeline_json} 文件不存在")
        print("请先使用时间轴编辑器生成 timeline.json 文件")
        return
    
    # 加载时间轴数据
    timeline_data = load_timeline(timeline_json)
    
    # 生成工程
    generate_project(timeline_data, output_dir)


if __name__ == "__main__":
    main()
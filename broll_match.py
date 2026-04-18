import json
import os
import re


def get_broll_files(directory):
    broll_files = []
    for file in os.listdir(directory):
        if file.endswith(".mp4"):
            broll_files.append(file)
    return broll_files


def fuzzy_match(keyword, broll_file):
    # 简单的模糊匹配：检查关键词是否在文件名中
    return keyword in broll_file


def match_broll(keywords, broll_files, default_broll):
    matched_broll = []
    
    for keyword in keywords:
        # 为每个关键词匹配1-3个空镜
        matches = []
        for broll in broll_files:
            if fuzzy_match(keyword, broll):
                matches.append(broll)
                if len(matches) >= 3:
                    break
        
        matched_broll.extend(matches)
    
    # 去重
    matched_broll = list(set(matched_broll))
    
    # 如果没有匹配，使用默认素材
    if not matched_broll:
        matched_broll = default_broll
    
    return matched_broll[:3]  # 最多返回3个


def main():
    keywords_path = "output/keywords.json"
    broll_dir = "broll"
    output_path = "output/broll_map.json"
    
    # 读取关键词
    try:
        with open(keywords_path, "r", encoding="utf-8") as f:
            keywords_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: {keywords_path} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: {keywords_path} is not valid JSON")
        return
    
    # 获取空镜素材
    broll_files = get_broll_files(broll_dir)
    
    # 默认素材（如果有的话）
    default_broll = broll_files[:3] if broll_files else []
    
    results = []
    
    for item in keywords_data:
        video_file = item.get("file", "")
        keywords = item.get("keywords", [])
        
        # 匹配空镜
        matched_broll = match_broll(keywords, broll_files, default_broll)
        
        result = {
            "file": video_file,
            "broll": matched_broll
        }
        
        results.append(result)
        print(f"Matched {len(matched_broll)} brolls for {video_file}")
        print(f"  Brolls: {matched_broll}")
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nProcessed {len(results)} videos")
    print(f"Saved broll map to {output_path}")


if __name__ == "__main__":
    main()
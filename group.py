import json


def group_segments(segments):
    if not segments:
        return []
    
    groups = []
    current_group = []
    
    for seg in segments:
        current_group.append(seg)
        
        # 当达到3-5句时，合并成一组
        if len(current_group) >= 3:
            # 随机选择3-5句，这里为了简单，直接取3-5句
            # 实际应用中可以根据语义或长度进行调整
            if len(current_group) >= 3 and len(current_group) <= 5:
                # 合并当前组
                group = {
                    "text": " ".join([s["text"] for s in current_group]),
                    "start": current_group[0]["start"],
                    "end": current_group[-1]["end"]
                }
                groups.append(group)
                current_group = []
    
    # 处理剩余的句子
    if current_group:
        group = {
            "text": " ".join([s["text"] for s in current_group]),
            "start": current_group[0]["start"],
            "end": current_group[-1]["end"]
        }
        groups.append(group)
    
    return groups


def main():
    input_path = "output/clean_asr.json"
    output_path = "output/groups.json"
    
    # 读取清洗后的数据
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            segments = json.load(f)
    except FileNotFoundError:
        print(f"Error: {input_path} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: {input_path} is not valid JSON")
        return
    
    # 分组处理
    grouped_segments = group_segments(segments)
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(grouped_segments, f, ensure_ascii=False, indent=2)
    
    print(f"Grouped {len(segments)} segments into {len(grouped_segments)} groups")
    print(f"Saved grouped result to {output_path}")


if __name__ == "__main__":
    main()
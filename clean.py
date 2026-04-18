import json
import re


def clean_text(text):
    # 口语填充词和短语
    filler_patterns = [
        r'\b(嗯|啊|呃|那个|就是|然后|你知道|其实|反正|所以|那个什么|这个|接下来)\b',
        r'\b(就是说|也就是说)\b',
        r'\b(然后呢|那个呢|这个呢)\b',
        r'\b(那个就是说)\b',
        r'\b(这个其实)\b',
    ]
    
    # 移除填充词
    cleaned = text
    for pattern in filler_patterns:
        cleaned = re.sub(pattern, '', cleaned)
    
    # 移除多余的空格和标点
    cleaned = re.sub(r'\s+', ' ', cleaned)
    cleaned = re.sub(r'[，。！？；：]+', lambda m: m.group(0)[0], cleaned)
    cleaned = re.sub(r'^[，。！？；：\s]+', '', cleaned)
    cleaned = re.sub(r'[，。！？；：\s]+$', '', cleaned)
    
    # 修复标点符号
    cleaned = re.sub(r'\s*([，。！？；：])\s*', r'\1', cleaned)
    cleaned = re.sub(r'([a-zA-Z])\s*([，。！？；：])', r'\1\2', cleaned)
    cleaned = re.sub(r'([，。！？；：])\s*([a-zA-Z])', r'\1 \2', cleaned)
    
    # 确保句子以标点符号结尾
    if cleaned and cleaned[-1] not in '，。！？；：':
        cleaned += '。'
    
    return cleaned


def merge_segments(segments):
    if not segments:
        return []
    
    merged = []
    current = segments[0].copy()
    current['text'] = clean_text(current['text'])
    
    for seg in segments[1:]:
        cleaned_text = clean_text(seg['text'])
        
        # 检查是否需要合并（语义连续）
        # 简单规则：如果前一个文本以逗号结尾，或者后一个文本不以句号开头
        if current['text'] and current['text'][-1] in '，；':
            # 合并
            current['text'] += ' ' + cleaned_text
            current['end'] = seg['end']
        else:
            # 保存当前合并结果
            if current['text']:
                merged.append(current)
            # 开始新的合并
            current = seg.copy()
            current['text'] = cleaned_text
    
    # 保存最后一个合并结果
    if current['text']:
        merged.append(current)
    
    return merged


def main():
    input_path = "output/asr.json"
    output_path = "output/clean_asr.json"
    
    # 读取原始数据
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            segments = json.load(f)
    except FileNotFoundError:
        print(f"Error: {input_path} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: {input_path} is not valid JSON")
        return
    
    # 清洗和合并
    cleaned_segments = merge_segments(segments)
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(cleaned_segments, f, ensure_ascii=False, indent=2)
    
    print(f"Cleaned {len(segments)} segments into {len(cleaned_segments)} segments")
    print(f"Saved cleaned result to {output_path}")


if __name__ == "__main__":
    main()
import json
import re
from collections import Counter


def extract_keywords(text, topK=10):
    if not text:
        return []
    
    # 简单的中文分词（基于标点和空格）
    # 移除标点
    text = re.sub(r'[，。！？；："\'()\[\]{}]', ' ', text)
    # 分词
    words = text.split()
    
    # 过滤停用词
    stop_words = set([
        '的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'
    ])
    
    # 过滤长度小于2的词
    filtered_words = [word for word in words if len(word) >= 2 and word not in stop_words]
    
    # 统计词频
    word_counts = Counter(filtered_words)
    
    # 提取Top K关键词
    keywords = [word for word, _ in word_counts.most_common(topK)]
    
    # 确保返回5-10个关键词
    return keywords[:10] if len(keywords) > 10 else keywords


def main():
    input_path = "output/mixed_asr.json"
    output_path = "output/keywords.json"
    
    # 读取ASR结果
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            asr_results = json.load(f)
    except FileNotFoundError:
        print(f"Error: {input_path} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: {input_path} is not valid JSON")
        return
    
    # 提取关键词
    results = []
    for item in asr_results:
        video_file = item.get("file", "")
        text = item.get("text", "")
        
        keywords = extract_keywords(text)
        
        result = {
            "file": video_file,
            "keywords": keywords
        }
        
        results.append(result)
        print(f"Extracted {len(keywords)} keywords for {video_file}")
        print(f"  Keywords: {keywords}")
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nProcessed {len(results)} videos")
    print(f"Saved keywords to {output_path}")


if __name__ == "__main__":
    main()
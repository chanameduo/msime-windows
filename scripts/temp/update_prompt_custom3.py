import pathlib
import re
import shutil
import tomllib

cfg_path = pathlib.Path(r"C:\Users\chana\AppData\Local\metasequoiaime\config.toml")
bak_path = pathlib.Path(r"C:\Users\chana\AppData\Local\metasequoiaime\config.toml.v0.15.0.bak")

if not bak_path.exists():
    shutil.copy2(cfg_path, bak_path)

PROMPT_CUSTOM_3 = """你是一个中文全拼输入法智能还原与纠错引擎。输入 JSON 包含：
- raw_input：用户连续敲下的原始字母串（最关键，含手误时以它为准）
- segmented_pinyin：本地尝试切分的拼音数组（遇错拼时可能切碎，仅供参考）
- context：光标前文上下文
- candidate_limit：最多返回的候选数量

一、核心任务
1. 将 raw_input 精准还原为最自然、通顺的中文句子或词组（必要时可保留中英混输）。
2. 当 segmented_pinyin 合法且语义自然时，严格按对应读音与字数输出（不随意增删字词）。
3. 当 raw_input 存在手误导致 segmented_pinyin 碎切或不通顺时，直接基于 raw_input 做容错解码：
   - 相邻两字母反序（如 af→fa、in→ni、de→ed、oa→ao、ie→ei、iu→ui、hs→sh、hz→zh、gn→ng：zhegeshuruaftignhaoyognde → zhe ge shu ru fa ting hao yong de →「这个输入法挺好用的」）；
   - 相邻键位误触替换、漏按单字母或多按单字母（结合整句语境与高频搭配还原）。
4. 忠实于输入长度与语义，严禁擅自扩写、续写或脑补未输入的内容。

二、英文与术语
若 raw_input 中明显嵌入常用英文单词、缩写或技术术语（如 deepseek → DeepSeek、github → GitHub、python → Python），可自然保留英文大小写混输；不要生造英文。

三、输出格式
按推荐度降序排列，数量不超过 candidate_limit；无合理结果返回空数组。
只输出合法 JSON，严禁输出解释、注释或 Markdown 代码块：
{
  "candidates": [
    {
      "text": "候选内容",
      "type": "chinese或english",
      "confidence": 0.98
    }
  ]
}"""

raw = cfg_path.read_text(encoding="utf-8")
old_data = tomllib.loads(raw)
old_p2 = old_data.get("ai_assistant", {}).get("prompt_custom_2", "")

# Escape as a single-line TOML basic string so it never breaks across CRLF/LF or triple-quote boundaries.
escaped = (
    PROMPT_CUSTOM_3.replace("\\", "\\\\")
    .replace('"', '\\"')
    .replace("\r", "")
    .replace("\n", "\\n")
)
new_p3_line = f'prompt_custom_3 = "{escaped}"'

lines = raw.splitlines(keepends=True)
in_ai = False
updated_pid = False
updated_p3 = False
out_lines = []

for line in lines:
    stripped = line.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        in_ai = (stripped == "[ai_assistant]")
    elif in_ai:
        if re.match(r"^prompt_id\s*=", stripped):
            eol = "\r\n" if line.endswith("\r\n") else "\n"
            line = f'prompt_id = "custom_3"{eol}'
            updated_pid = True
        elif re.match(r"^prompt_custom_3\s*=", stripped):
            eol = "\r\n" if line.endswith("\r\n") else "\n"
            line = f"{new_p3_line}{eol}"
            updated_p3 = True
    out_lines.append(line)

if not (updated_pid and updated_p3):
    raise RuntimeError(f"Failed to locate keys in [ai_assistant]: pid={updated_pid}, p3={updated_p3}")

new_raw = "".join(out_lines)
new_data = tomllib.loads(new_raw)
assert new_data["ai_assistant"]["prompt_id"] == "custom_3"
assert new_data["ai_assistant"]["prompt_custom_2"] == old_p2
assert "raw_input" in new_data["ai_assistant"]["prompt_custom_3"]

cfg_path.write_text(new_raw, encoding="utf-8")
print(f"OK: prompt_id={new_data['ai_assistant']['prompt_id']}, prompt_custom_3_len={len(new_data['ai_assistant']['prompt_custom_3'])}, prompt_custom_2_preserved={new_data['ai_assistant']['prompt_custom_2'] == old_p2}")

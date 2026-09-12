import json
import os
import re

transcript_path = "/Users/sayakghosh/.gemini/antigravity-ide/brain/3230facb-88f7-4fcd-8198-814885b35d5f/.system_generated/logs/transcript_full.jsonl"
output_path = "/Users/sayakghosh/Desktop/NORMIVA/NORMIVA_BIS_Metadata_v2.json"

try:
    with open(transcript_path, 'r') as f:
        for line in f:
            data = json.loads(line)
            if data.get("type") == "USER_INPUT" and "NORMIVA_BIS_Metadata_v2.json" in data.get("content", ""):
                content = data.get("content", "")
                
                # Match anything that looks like a JSON block
                match = re.search(r'\{.*"project":\s*"NORMIVA".*\}', content, re.DOTALL)
                if match:
                    json_str = match.group(0)
                    with open(output_path, 'w') as out:
                        out.write(json_str)
                    print(f"Extracted JSON to {output_path}")
                    try:
                        parsed = json.loads(json_str)
                        print(f"JSON is valid. Record count: {parsed.get('record_count')}")
                    except json.JSONDecodeError as e:
                        print(f"JSON Decode Error: {e}")
                    break
                else:
                    print("Could not find the JSON block via regex.")
except Exception as e:
    print(f"Error: {e}")

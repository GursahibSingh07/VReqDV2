import json
import os

def clean_key(key: str) -> str:
    prefixes = ('_', '#', '@')
    if key.startswith(prefixes):
        key = key[1:]
    return key

def cast_value(value):
    if isinstance(value, str):
        val_lower = value.strip().lower()
        
        if val_lower == "true": return True
        if val_lower == "false": return False
        if val_lower == "null": return None
        
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            return value 
            
    elif isinstance(value, dict):
        return build_isg_node(value)
        
    elif isinstance(value, list):
        return [cast_value(item) for item in value]
        
    return value

def build_isg_node(raw_data: dict) -> dict:
    isg_node = {}
    for key, value in raw_data.items():
        clean_k = clean_key(key)
        isg_node[clean_k] = cast_value(value)
    return isg_node

def main():
    input_file = 'SceneGraph\scene.json'
    output_file = 'SceneGraph\scene.isg'

    # 1. Load the raw JSON specification
    if not os.path.exists(input_file):
        print(f"Error: Could not find {input_file}")
        return

    with open(input_file, 'r') as f:
        try:
            raw_scene = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON: {e}")
            return

    isg_scene = build_isg_node(raw_scene)

    with open(output_file, 'w') as f:
        json.dump(isg_scene, f, indent=4)
        
    print(f"Successfully compiled ISG. Exported to {output_file}")

if __name__ == "__main__":
    main()
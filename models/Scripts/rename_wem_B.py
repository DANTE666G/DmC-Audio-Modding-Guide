import os
import re

# Path configuration
MAPPING_FILE = 'banks.txt'
WEM_FOLDER = 'Extracted_WEM'

def batch_rename():
    if not os.path.exists(MAPPING_FILE):
        print(f"[Error] Mapping file not found: {MAPPING_FILE}")
        return
    if not os.path.exists(WEM_FOLDER):
        print(f"[Error] Folder not found: {WEM_FOLDER}")
        return

    # 1. Read banks.txt and parse mappings
    mapping_dict = {}
    id_name_pattern = re.compile(r'(\d+)\s+([\w\-_]+)')
    parentheses_pattern = re.compile(r'(?:ID|id)\s*=\s*(\d+)\s*\(([\w\-_]+)\)')

    print("Parsing banks.txt...")
    with open(MAPPING_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            paren_match = parentheses_pattern.search(line)
            if paren_match:
                sound_id = paren_match.group(1)
                file_name = paren_match.group(2)
                mapping_dict[sound_id] = file_name
                continue
                
            match = id_name_pattern.search(line)
            if match:
                sound_id = match.group(1)
                file_name = match.group(2)
                if not file_name.isdigit():
                    mapping_dict[sound_id] = file_name

    print(f"Successfully loaded {len(mapping_dict)} mappings. Starting renaming...\n")

    # 2. Traverse the Extracted_WEM folder to rename files
    success_count = 0
    conflict_resolved_count = 0
    fail_count = 0
    
    # Regex: Matches "any digits (hexadecimal).wem"
    file_pattern = re.compile(r'^(\d+)\s*\(?([0-9a-fA-F]+)\)?\.wem$')

    for file in os.listdir(WEM_FOLDER):
        if not file.lower().endswith('.wem'):
            continue
            
        match = file_pattern.match(file)
        if match:
            dec_id = match.group(1) # Leading decimal
            hex_id = match.group(2) # Hex in parentheses
            
            try:
                converted_hex_id = str(int(hex_id, 16))
            except ValueError:
                converted_hex_id = None

            target_id = None
            if dec_id in mapping_dict:
                target_id = dec_id
            elif converted_hex_id and converted_hex_id in mapping_dict:
                target_id = converted_hex_id

            if target_id:
                old_path = os.path.join(WEM_FOLDER, file)
                
                # Append unique hex_id from parentheses to eliminate duplicate name conflicts
                # Renamed format e.g., VO_UNDERGROUNDWORLD_PA_c80f2dd0.wem
                new_name = f"{mapping_dict[target_id]}_{hex_id}.wem"
                new_path = os.path.join(WEM_FOLDER, new_name)
                
                # If a file with the same name still somehow exists against all odds, append dec_id
                if os.path.exists(new_path):
                    new_name = f"{mapping_dict[target_id]}_{hex_id}_{dec_id}.wem"
                    new_path = os.path.join(WEM_FOLDER, new_name)
                    conflict_resolved_count += 1
                
                try:
                    os.rename(old_path, new_path)
                    print(f"[Success] {file} -> {new_name}")
                    success_count += 1
                except Exception as e:
                    print(f"[Failed] Failed to rename {file}: {e}")
                    fail_count += 1
            else:
                fail_count += 1
        else:
            # Fallback plan
            simple_match = re.match(r'^(\d+)', file)
            if simple_match:
                sound_id = simple_match.group(1)
                if sound_id in mapping_dict:
                    old_path = os.path.join(WEM_FOLDER, file)
                    new_name = f"{mapping_dict[sound_id]}_{sound_id}.wem"
                    new_path = os.path.join(WEM_FOLDER, new_name)
                    try:
                        os.rename(old_path, new_path)
                        success_count += 1
                    except:
                        fail_count += 1
                else:
                    fail_count += 1

    print(f"\nProcessing complete!")
    print(f"Successfully renamed: {success_count} file(s) (including {conflict_resolved_count} resolved name conflict(s))")
    print(f"Unmatched file(s): {fail_count} ")

if __name__ == '__main__':
    batch_rename()

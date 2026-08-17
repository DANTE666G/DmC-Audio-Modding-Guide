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

    # 1. Read banks.txt and parse mappings with Bank header tracking
    # mapping_dict format: sound_id -> list of file_names or dict with bank context
    # To handle duplicates across banks, we map sound_id to a list of names/banks or prioritize uniqueness.
    mapping_dict = {}
    
    # Regular expressions for parsing banks.txt
    bank_header_pattern = re.compile(r'^(?:Bank|bank|BNK)\s*:\s*([\w\-_]+)', re.IGNORECASE)
    id_name_pattern = re.compile(r'(\d+)\s+([\w\-_]+)')
    parentheses_pattern = re.compile(r'(?:ID|id)\s*=\s*(\d+)\s*\(([\w\-_]+)\)')

    print("Parsing banks.txt...")
    current_bank = "Global"
    
    with open(MAPPING_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line_str = line.strip()
            
            # Check if line indicates a new Bank section
            bank_match = bank_header_pattern.search(line_str)
            if bank_match:
                current_bank = bank_match.group(1)
                continue

            # Check for parentheses pattern: ID = 12345 (Sound_Name)
            paren_match = parentheses_pattern.search(line_str)
            if paren_match:
                sound_id = paren_match.group(1)
                file_name = paren_match.group(2)
                
                if sound_id not in mapping_dict:
                    mapping_dict[sound_id] = []
                # Store tuple of (bank_name, sound_name)
                mapping_dict[sound_id].append((current_bank, file_name))
                continue
                
            # Check for standard pattern: 12345 Sound_Name
            match = id_name_pattern.search(line_str)
            if match:
                sound_id = match.group(1)
                file_name = match.group(2)
                if not file_name.isdigit():
                    if sound_id not in mapping_dict:
                        mapping_dict[sound_id] = []
                    mapping_dict[sound_id].append((current_bank, file_name))

    # Calculate total unique mappings count
    total_mappings = sum(len(v) for v in mapping_dict.values())
    print(f"Successfully loaded {total_mappings} mapping rule(s) across {len(mapping_dict)} unique ID(s). Starting renaming...\n")

    # 2. Traverse Extracted_WEM folder to rename files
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
            dec_id = match.group(1)  # Leading decimal ID
            hex_id = match.group(2)  # Hexadecimal ID inside parentheses
            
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
                
                # Get mapped candidates for this ID
                candidates = mapping_dict[target_id]
                
                # Use the first mapped result (or combine bank prefix if needed)
                bank_name, mapped_name = candidates[0]
                
                # If mapped_name already contains bank prefix or if bank is Global
                if bank_name != "Global":
                    base_new_name = f"{bank_name}_{mapped_name}_{hex_id}"
                else:
                    base_new_name = f"{mapped_name}_{hex_id}"
                
                new_name = f"{base_new_name}.wem"
                new_path = os.path.join(WEM_FOLDER, new_name)
                
                # If a file with the same name still somehow exists, append dec_id or index
                if os.path.exists(new_path):
                    new_name = f"{base_new_name}_{dec_id}.wem"
                    new_path = os.path.join(WEM_FOLDER, new_name)
                    conflict_resolved_count += 1
                
                try:
                    os.rename(old_path, new_path)
                    print(f"[Success] {file} -> {new_name}")
                    success_count += 1
                except Exception as e:
                    print(f"[Failed] Could not rename {file}: {e}")
                    fail_count += 1
            else:
                fail_count += 1
        else:
            # Fallback strategy
            simple_match = re.match(r'^(\d+)', file)
            if simple_match:
                sound_id = simple_match.group(1)
                if sound_id in mapping_dict:
                    old_path = os.path.join(WEM_FOLDER, file)
                    bank_name, mapped_name = mapping_dict[sound_id][0]
                    
                    if bank_name != "Global":
                        new_name = f"{bank_name}_{mapped_name}_{sound_id}.wem"
                    else:
                        new_name = f"{mapped_name}_{sound_id}.wem"
                        
                    new_path = os.path.join(WEM_FOLDER, new_name)
                    try:
                        os.rename(old_path, new_path)
                        print(f"[Success] {file} -> {new_name}")
                        success_count += 1
                    except Exception as e:
                        print(f"[Failed] Could not rename {file}: {e}")
                        fail_count += 1
                else:
                    fail_count += 1

    print(f"\nProcessing complete!")
    print(f"Successfully renamed: {success_count} file(s) (including {conflict_resolved_count} resolved name conflict(s))")
    print(f"Unmatched file(s): {fail_count}")

if __name__ == '__main__':
    batch_rename()
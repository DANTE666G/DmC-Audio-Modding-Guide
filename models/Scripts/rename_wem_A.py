import os
import re
from collections import defaultdict

MAPPING_FILE = 'banks.txt'
WEM_FOLDER = 'Extracted_WEM'

def hex_to_signed_int32(hex_str):
    """Convert hexadecimal string to 32-bit signed integer (Int32)"""
    val = int(hex_str, 16)
    if val & (1 << 31):
        val -= (1 << 32)
    return str(val)

def batch_rename():
    if not os.path.exists(MAPPING_FILE):
        print(f"[Error] Mapping file not found: {MAPPING_FILE}")
        return
    if not os.path.exists(WEM_FOLDER):
        print(f"[Error] Folder not found: {WEM_FOLDER}")
        return

    # 1. Build Dictionaries
    # id_to_name: Direct ID -> String Name (e.g., 13458314 -> The_Escape_Serverroom_Rage_Intro)
    id_to_name = {}
    # media_to_bank: sourceID -> Bank ID (e.g., 79275298 -> 13458314)
    media_to_bank = {}

    # Regex Extraction Rules
    # Rule 1: Match ID declarations containing English names, e.g., fileID = 13458314 (The_Escape_...) or bankID = 13458314 (The_Escape_...)
    named_id_pattern = re.compile(r'(?:ID|id|bankID|fileID)\s*=\s*(-?\d+|0x[0-9a-fA-F]+)\s*\(([\w\-_]+)\)')
    # Rule 2: Match FileName inside STID blocks
    filename_pattern = re.compile(r'FileName\s*=\s*([\w\-_]+)')
    # Rule 3: Find binding relationships between sourceID and uFileID
    source_id_pattern = re.compile(r'sourceID\s*=\s*(-?\d+|0x[0-9a-fA-F]+)')
    ufile_id_pattern = re.compile(r'uFileID\s*=\s*(-?\d+|0x[0-9a-fA-F]+)')

    print("Parsing banks.txt to build mapping links...")
    
    last_source_id = None

    with open(MAPPING_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line_str = line.strip()

            # A. Collect direct ID -> Name mappings
            paren_match = named_id_pattern.search(line_str)
            if paren_match:
                raw_id = paren_match.group(1).lower()
                name = paren_match.group(2)
                id_to_name[raw_id] = name
                # Also store unsigned/decimal format to ensure match hits
                if raw_id.startswith("0x"):
                    dec_val = str(int(raw_id, 16))
                    id_to_name[dec_val] = name
                continue

            # B. Collect sourceID relationship chains
            src_match = source_id_pattern.search(line_str)
            if src_match:
                last_source_id = src_match.group(1).lower()
                if last_source_id.startswith("0x"):
                    last_source_id = str(int(last_source_id, 16))
                continue

            # If uFileID is read immediately after, bind sourceID to that Bank/File ID
            if last_source_id:
                ufile_match = ufile_id_pattern.search(line_str)
                if ufile_match:
                    bank_id = ufile_match.group(1).lower()
                    if bank_id.startswith("0x"):
                        bank_id = str(int(bank_id, 16))
                    media_to_bank[last_source_id] = bank_id
                    last_source_id = None  # Reset after binding

    print(f"Successfully collected {len(id_to_name)} known name(s) and {len(media_to_bank)} audio->Bank link(s). Starting rename...\n")

    # 2. Iterate and Rename Files
    success_count = 0
    conflict_resolved_count = 0
    failure_reasons = defaultdict(list)

    file_pattern = re.compile(r'^(\d+)\s*\(?([0-9a-fA-F]+)\)?\.wem$')

    for file in os.listdir(WEM_FOLDER):
        if not file.lower().endswith('.wem'):
            continue

        match = file_pattern.match(file)
        if match:
            dec_id = match.group(1)
            hex_id = match.group(2).lower()

            uint32_id = str(int(hex_id, 16))
            int32_id = hex_to_signed_int32(hex_id)

            mapped_name = None
            found_bank_id = None

            # Strategy 1: Look directly for this audio's own name
            for candidate in [uint32_id, int32_id, dec_id, hex_id, f"0x{hex_id}"]:
                if candidate in id_to_name:
                    mapped_name = id_to_name[candidate]
                    break

            # Strategy 2: If the audio lacks a direct name, follow the chain to find its parent Bank name
            if not mapped_name:
                for candidate in [uint32_id, int32_id, dec_id, hex_id]:
                    if candidate in media_to_bank:
                        found_bank_id = media_to_bank[candidate]
                        if found_bank_id in id_to_name:
                            mapped_name = f"Bank_{id_to_name[found_bank_id]}"
                        else:
                            mapped_name = f"Bank_{found_bank_id}"
                        break

            if mapped_name:
                old_path = os.path.join(WEM_FOLDER, file)
                base_new_name = f"{mapped_name}_{hex_id}"
                new_name = f"{base_new_name}.wem"
                new_path = os.path.join(WEM_FOLDER, new_name)

                if os.path.exists(new_path):
                    new_name = f"{base_new_name}_{dec_id}.wem"
                    new_path = os.path.join(WEM_FOLDER, new_name)
                    conflict_resolved_count += 1

                try:
                    os.rename(old_path, new_path)
                    print(f"[Success] {file} -> {new_name}")
                    success_count += 1
                except Exception as e:
                    reason = f"File system rename failed ({e})"
                    failure_reasons[reason].append(file)
            else:
                reason = "Mapping information for audio or parent Bank not found in banks.txt"
                failure_reasons[reason].append(file)
        else:
            reason = "Non-standard filename format"
            failure_reasons[reason].append(file)

    total_failed = sum(len(files) for files in failure_reasons.values())

    print("\n" + "="*50)
    print("           Execution Results & Diagnostic Report          ")
    print("="*50)
    print(f"Successfully renamed: {success_count} file(s) (including {conflict_resolved_count} conflict resolution(s))")
    print(f"Failed to rename:     {total_failed} file(s)")

    if total_failed > 0:
        print("\nFailure Reason Breakdown:")
        for reason, files in failure_reasons.items():
            print(f"\n❌ [{len(files)} file(s)] Reason: {reason}")
            print("   Sample file(s):", ", ".join(files[:3]) + ("..." if len(files) > 3 else ""))

if __name__ == '__main__':
    batch_rename()

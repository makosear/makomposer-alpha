import os
import json
from collections import defaultdict

# Character mapping
CHARACTER_MAP = {
    "001": "TAKUMI",
    "002": "TAKEMARU",
    "003": "HIRUKO",
    "004": "DARUMI",
    "005": "EITO",
    "006": "TUBASA",
    "007": "GAKU",
    "008": "IMA",
    "009": "KAKO",
    "010": "SHOMA",
    "011": "NOZOMI",
    "012": "KURARA",
    "013": "KYOSIKA",
    "014": "YUGAMU",
    "015": "MOKO",
    "016": "IVA",
    "017": "YUREI",
    "018": "SIREI",
    "019": "NIGOU",
    "101": "BOSS1",
    "102": "BOSS2",
    "103": "BOSS3",
    "104": "BOSS4",
    "105": "BOSS5",
    "106": "BOSS6",
    "107": "BOSS7",
    "108": "BOSS8",
    "109": "BOSS9",
    "110": "BOSS10",
    "111": "BOSS11",
    "112": "BOSS0",
    "113": "BIG_BOSS",
    "099": "BATTLE_HERO",
    "204": "SIREI_TEACHER",
    "205": "NIGOU_TEACHER",
    "206": "REAPMAN",
    "207": "SPIRITUAL_WOMAN",
    "208": "MYSTERIOUS_MAN",
    "209": "OLD_MAN",
    "210": "KAMYUN",
    "211": "MOB_MAN",
    "212": "MOB_WOMAN",
    "213": "MOB_BOY",
    "214": "MOB_GIRL",
    "215": "KAKO_G",
    "216": "FUTULUM_PEOPLE1",
    "217": "FUTULUM_PEOPLE2",
    "218": "FUTULUM_PEOPLE3",
    "251": "OTHER_HERO",
    "252": "OTHER_TAKEMARU",
    "253": "OTHER_HIRUKO",
    "254": "OTHER_DARUMI",
    "255": "OTHER_EITO",
    "256": "OTHER_TUBASA",
    "257": "OTHER_GAKU",
    "258": "OTHER_IMA",
    "259": "OTHER_KAKO",
    "260": "OTHER_SHOMA",
    "261": "OTHER_NOZOMI",
    "262": "OTHER_KURARA",
    "263": "OTHER_KYOSIKA",
    "264": "OTHER_YUGAMU",
    "265": "OTHER_MOKO",
    "266": "OTHER_IVA",
    "267": "OTHER_YUREI",
    "268": "OTHER_SIREI",
    "269": "OTHER_NIGOU",
    "270": "OTHER_BIG_BOSS",
    "271": "OTHER_EITO2",
    "272": "OTHER_EITO3",
    "273": "OTHER_EITO4",
    "274": "OTHER_EITO5",
    "275": "FUTULUM_CHILD",
    "276": "ORGANIZER",
    "277": "ORGANIZER2",
    "278": "ORGANIZER3",
    "279": "ORGANIZER4",
    "280": "ORGANIZER5",
    "281": "ORGANIZER6",
    "282": "MOB_BOY2",
    "283": "FUTULUM_GIRL"
}

def process_sprites(directory):
    # Group files by character
    character_files = defaultdict(list)
    
    # Scan directory for PNG files
    for filename in os.listdir(directory):
        if filename.lower().endswith('.png') and filename.startswith('t_pic_chr'):
            parts = filename.split('_')
            if len(parts) >= 3:
                char_num = parts[2][3:]  # Get the number after "chr"
                char_num = char_num.zfill(3)
                character_files[char_num].append(filename)
    
    # Process each character
    for char_num, files in character_files.items():
        char_name = CHARACTER_MAP.get(char_num, f"UNKNOWN_{char_num}").lower()
        sprite_data = {
            "name": char_name,
            "sprites": {}
        }
        
        # Sort files by their number (e.g., "1000" in "t_pic_chr001_1000.png")
        sorted_files = sorted(files, key=lambda x: int(x.split('_')[3].split('.')[0]))
        
        # Create sprite mapping with local paths
        for filename in sorted_files:
            # Extract the sprite number (e.g., "1000" from "t_pic_chr001_1000.png")
            sprite_num = filename.split('_')[3].split('.')[0]
            # Use the exact number as the key (e.g., "1000.png")
            key = f"{sprite_num}.png"
            value = f"./{filename}"
            sprite_data["sprites"][key] = value
        
        # Write to JSON file
        output_filename = f"{char_name}.json"
        with open(os.path.join(directory, output_filename), 'w') as f:
            json.dump(sprite_data, f, indent=2)
        
        print(f"Created {output_filename} with {len(files)} sprites")

if __name__ == "__main__":
    directory = r"D:\Games\THL Modding\makomposer-hundredline\public\Sprites (UNMARKED SPOILERS)"
    process_sprites(directory)

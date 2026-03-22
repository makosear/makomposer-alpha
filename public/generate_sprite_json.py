import os
import json

def process_sprites(base_directory):
    # Iterate through the items in your base 'sprites' folder
    for char_folder in os.listdir(base_directory):
        char_path = os.path.join(base_directory, char_folder)
        
        # Check if it's a directory (e.g., 'ange', 'chihiro')
        if os.path.isdir(char_path):
            char_name = char_folder.lower()
            sprite_data = {
                "name": char_name,
                "sprites": {}
            }
            
            # Get all PNG files inside this character's specific folder
            png_files = [f for f in os.listdir(char_path) if f.lower().endswith('.png')]
            
            # Sort files alphabetically
            png_files.sort()
            
            for filename in png_files:
                # Key: "an cho.png", Value: "./ange/an cho.png"
                key = filename
                value = f"./{char_folder}/{filename}"
                sprite_data["sprites"][key] = value
            
            # Write the JSON file to the base 'sprites' directory
            output_filename = f"{char_name}.json"
            output_path = os.path.join(base_directory, output_filename)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(sprite_data, f, indent=2)
            
            print(f"Created {output_filename} with {len(png_files)} sprites")

if __name__ == "__main__":
    # Update this path to point to your new 'sprites' directory
    directory = r"C:\Users\Julio\Documents\makomposer-alpha\public\sprites" 
    process_sprites(directory)
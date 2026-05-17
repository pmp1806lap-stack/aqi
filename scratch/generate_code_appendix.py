import os

files_to_include = [
    "main.py",
    "run_app.bat",
    "arduino/code",
    "backend/__init__.py",
    "backend/aqi_calculator.py",
    "backend/config.py",
    "backend/data_store.py",
    "backend/live_api.py",
    "backend/predictor.py",
    "backend/sensor_reader.py",
    "backend/sensor_service.py",
    "frontend/__init__.py",
    "frontend/app.py",
    "frontend/styles.py",
    "frontend/components/__init__.py",
    "frontend/components/aqi_card.py",
    "frontend/components/chart.py",
    "frontend/components/date_list.py",
    "frontend/components/header.py",
    "frontend/components/pollutant_cards.py",
    "frontend/components/station_row.py"
]

output_file = "baocao/PhuLucCode.md"
base_dir = r"c:\Users\pmp18\OneDrive\Desktop\GiaoDien (1)"

with open(os.path.join(base_dir, output_file), "w", encoding="utf-8") as f_out:
    f_out.write("# Phụ lục: Mã nguồn dự án\n\n")
    
    for relative_path in files_to_include:
        full_path = os.path.join(base_dir, relative_path)
        if os.path.exists(full_path) and os.path.isfile(full_path):
            f_out.write(f"## File: `{relative_path}`\n\n")
            
            # Determine extension for syntax highlighting
            ext = os.path.splitext(relative_path)[1].lower()
            lang = "python"
            if ext == ".bat":
                lang = "bat"
            elif ext == ".ino" or relative_path.endswith("arduino/code"):
                lang = "cpp"
            elif ext == ".html":
                lang = "html"
            elif ext == ".js":
                lang = "javascript"
            elif ext == ".css":
                lang = "css"
            
            try:
                with open(full_path, "r", encoding="utf-8") as f_in:
                    content = f_in.read()
                
                f_out.write(f"```{lang}\n")
                f_out.write(content)
                if not content.endswith('\n'):
                    f_out.write("\n")
                f_out.write("```\n\n")
            except Exception as e:
                f_out.write(f"Error reading file: {e}\n\n")

print(f"Successfully generated {output_file}")

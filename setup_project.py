
from pathlib import Path
from zipfile import ZipFile
from tkinter import Tk, filedialog

# Create project folders
project = Path(__file__).resolve().parent

folders = [
    "data/raw",
    "data/processed",
    "notebooks",
    "sql",
    "src",
    "results",
    "reports"
]

for folder in folders:
    (project / folder).mkdir(parents=True, exist_ok=True)

# Select the downloaded dataset
root = Tk()
root.withdraw()

zip_path = filedialog.askopenfilename(
    title="Select Synthea Dataset ZIP",
    filetypes=[("ZIP files", "*.zip")]
)

root.destroy()

if not zip_path:
    print("No dataset selected.")
    raise SystemExit

# Required CSV files
required_files = {
    "patients.csv",
    "conditions.csv",
    "medications.csv",
    "encounters.csv",
    "procedures.csv"
}

# Extract the required files
found = set()

with ZipFile(zip_path, "r") as dataset:
    for file in dataset.namelist():
        name = Path(file).name.lower()

        if name in required_files:
            destination = project / "data/raw" / name

            if not destination.exists():
                destination.write_bytes(dataset.read(file))

            found.add(name)
            print(f"Ready: {name}")

missing = required_files - found

if missing:
    print("Missing files:", missing)
else:
    print("Project setup completed successfully!")

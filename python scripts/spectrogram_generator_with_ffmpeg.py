import os
import subprocess
import argparse

# --- SETTINGS ---
# Path to the FFmpeg executable (adjust if necessary)
# './' indicates it is in the same folder where this script is running
FFMPEG_BIN = "./ffmpeg-7.0.2-amd64-static/ffmpeg"

def main():
    # Initialize Argument Parser
    parser = argparse.ArgumentParser(description="Generate spectrogram videos from WAV audio files.")
    parser.add_argument("input_folder", type=str, help="Input folder containing .wav files")
    
    # 'nargs'='?' makes this argument optional. 'default' sets the fallback value.
    parser.add_argument("output_folder", type=str, nargs='?', default="Videos_Output", help="Output folder to save the videos (Default: Videos_Output)")

    args = parser.parse_args()

    # Assign arguments to variables
    input_folder = args.input_folder
    output_folder = args.output_folder

    # 1. Check if FFmpeg exists at the specified path
    if not os.path.exists(FFMPEG_BIN) and not os.path.isfile(FFMPEG_BIN):
        print(f"CRITICAL ERROR: FFmpeg not found at: {FFMPEG_BIN}")
        print("Check if the path is correct. If you haven't downloaded it yet, run these commands in your terminal:")
        print("  $ wget https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz")
        print("  $ tar xvf ffmpeg-release-amd64-static.tar.xz")
        return

    # 2. Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Folder created: {output_folder}")

    # 3. List files in the input folder
    if not os.path.exists(input_folder):
        print(f"ERROR: The input folder '{input_folder}' does not exist.")
        return

    files = os.listdir(input_folder)
    wavs = [f for f in files if f.lower().endswith('.wav')]
    total = len(wavs)

    print(f"Found {total} .wav files to process in '{input_folder}'.\n")

    # Assemble FFmpeg command with 'gain' parameter to the filter string
    filter_str = (
        f"[0:a]showspectrum=s=640x640:overlap=0.5:mode=combined:color=magma:"
        f"slide=scroll:scale=log:gain=1[v]"
    )

    # 4. Processing loop
    for i, filename in enumerate(wavs, 1):
        input_path = os.path.join(input_folder, filename)
        
        # Generate output filename (replace .wav with .mp4)
        output_name = os.path.splitext(filename)[0] + ".mp4"
        output_path = os.path.join(output_folder, output_name)

        print(f"[{i}/{total}] Processing: {filename} ...")

        # Assemble FFmpeg command
        # Use list to avoid issues with spaces in filenames
        command = [
            FFMPEG_BIN,
            "-y",                     # Overwrite if it already exists
            "-i", input_path,         # Input file
            "-filter_complex", filter_str,
            "-map", "[v]",            # Map generated video
            "-map", "0:a",            # Map original audio
            "-r", "30",               # Frame rate
            "-c:v", "libx264",        # Video codec
            "-preset", "fast",        # Encoding speed (ultrafast, superfast, fast, medium, slow)
            "-c:a", "aac",            # Audio codec
            output_path               # Output file
        ]

        try:
            # Execute command and hide messy ffmpeg output (use capture_output=False to debug)
            subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"    -> Success! Saved in: {output_path}")
        except subprocess.CalledProcessError as e:
            # Updated to give a generic execution error without assuming file corruption/compression
            print(f"    -> ERROR: FFmpeg execution failed (Code: {e.returncode})")
        except Exception as e:
            print(f"    -> Unexpected error: {e}")


    print("\n--- Processing Finished ---")

if __name__ == "__main__":
    main()
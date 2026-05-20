import yt_dlp
from pathlib import Path


def download_audio(url, output_dir="downloads", fmt="mp3", quality=0):
    """
    Download and extract audio from a YouTube video using yt-dlp.

    Args:
        url (str): YouTube video URL.
        output_dir (str): Directory to save the audio file.
        fmt (str): Output audio format (mp3, wav, flac, opus, etc.).
        quality (int): VBR quality (0 = best, 9 = worst).

    Returns:
        str: Path to the downloaded audio file.
    """

    # Ensure output directory exists
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Output template (clean filename)
    output_template = str(output_dir / "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": False,  # Set to True for silent mode
        "noplaylist": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": fmt,
                "preferredquality": str(quality),
            },
            {
                "key": "FFmpegMetadata",
            }
        ],
        "progress_hooks": [lambda d: print_status(d)]
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        audio_file = str(Path(filename).with_suffix(f".{fmt}"))
        return audio_file


    print(f"\nSaved to {out_path}")
def print_status(d):
    """Optional: progress printout."""
    if d["status"] == "downloading":
        print(f"Downloading: {d['_percent_str']} at {d['_speed_str']} ETA {d['_eta_str']}", end="\r")
    elif d["status"] == "finished":
        print(f"\n✅ Done: {d['filename']}")


if __name__ == "__main__":
    
    url = input("URL: ")
    print('Downloading...')
    download_audio(url, output_dir=".", fmt="mp3")
    print('Download complete.')
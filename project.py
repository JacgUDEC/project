import os, argparse, threading
from pyfiglet import Figlet
from time import sleep

print_lock = threading.Lock()
anim_active = threading.Event()
current_frame = ""

parser = argparse.ArgumentParser(description="Plylist is a program that creates local music playlists in m3u8 format")
parser.add_argument("-c", "--cli", nargs=2, metavar=("path","file"), help="Create a playlist using a CLI, receives the music path and the name of the m3u8 file", type=str)

def main():
    args = parser.parse_args()
    if args.cli:
        path, plyname = args.cli
        print(createply(path, plyname))
    else:
        print(welcome())
        path = input("What is the path to the music folder? ")
        plyname = input("What is the name of the playlist? ")
        process(path, plyname, True)
        

def welcome():
    f = Figlet(font='future')
    return f.renderText('Plylist')

def is_music_file(name):
    EXTENSIONS = (".mp3", ".flac", ".wav", ".ogg", ".m4a", ".wma")
    return not name.startswith(".") and name.lower().endswith(EXTENSIONS)

def find_music_files(path):
    with os.scandir(path) as direct:
        return [f.path for f in direct if is_music_file(f.name)]


def createply(path, plyname="new_playlist", slow=False): #Sorry for the mess
    output = os.path.join("output", plyname + ".m3u8")
    if os.path.exists(output):
        return f'\nThere is already a playlist called "{plyname}"'

    try:
        songs = find_music_files(path)
    except FileNotFoundError:
        sleep(0.5)
        safe_print("\n:", end="")
        sleep(0.5)
        safe_print("(")
        sleep(1.5)
        return "\nThe path does not exist!"

    if not songs:
        return "\nThere are no music files in the directory!"

    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w") as text:
        for song in songs:
            text.write(f"{os.path.abspath(song)}\n")
            safe_print(os.path.basename(song))
            if slow:
                sleep(0.01) 
    
    return "\nAll done!"

def safe_print(*args, **kwargs):
    with print_lock:
        if anim_active.is_set():
            print("\r\033[2K", end="")
        print(*args, **kwargs)
        if anim_active.is_set():
            print(current_frame, end="", flush=True)

def animation(stop_event): #I don't want to go through something like that again—it was hard :')
    global current_frame
    frames = ["  🎵  ", 
              "   🎵 ", 
              "    🎵", 
              "   🎵 ",
              "  🎵  ", 
              " 🎵   ", 
              "🎵    ", 
              " 🎵   "]
    print("\033[?25l", end="", flush=True)
    anim_active.set()
    try:
        i = 0
        while not stop_event.is_set():
            with print_lock:
                current_frame = frames[i % len(frames)]
                print("\r\033[2K" + frames[i % len(frames)], end="", flush=True)
            i += 1
            stop_event.wait(0.25)
    finally:
        with print_lock:
            anim_active.clear()
            print("\r\033[2K\033[?25h", end="", flush=True)

def process(path, plyname, slow):
    stop_event = threading.Event()
    animation_thread = threading.Thread(target=animation, args=(stop_event,), daemon=True)
    animation_thread.start()
    try:
        print(createply(path, plyname, slow))
    finally:
        stop_event.set()
        animation_thread.join()

if __name__ == "__main__":
    main()
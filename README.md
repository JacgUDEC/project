
# PLYLIST
#### Video Demo:  <https://youtu.be/N21Cpqsy2M8?si=IAnBo5hsqsQdTYTU>
#### Description:
Plylist is a program written in **Python** that has only one function: create a playlist!
## Basic usage
### Main mode
The program's main mode is when you don't use any arguments, in which case it will display the following “menu”:
```
~ python project.py
┏━┓╻  ╻ ╻╻  ╻┏━┓╺┳╸
┣━┛┃  ┗┳┛┃  ┃┗━┓ ┃ 
╹  ┗━╸ ╹ ┗━╸╹┗━┛ ╹ 

What is the path to the music folder? 
What is the name of the playlist?
```
**Music folder:** The program will ask for the path to the directory where all the music files you want to add to the playlist are located.

**Playlist name:** The program will ask for the name you want to assign to the playlist.
### CLI mode
The program has a second mode, which is CLI mode. Use the “-c” or “--cli” argument, which takes the path to the folder containing the music and the name of the new playlist.
```
usage: project.py [-h] [-c path file]

Plylist is a program that creates local music playlists in m3u8 format

options:
  -h, --help           show this help message and exit
  -c, --cli path file  Create a playlist using a CLI, receives the music path and the name of the m3u8 file
```
This mode is intended for when you need to use the program quickly.
## Files
### Python files
#### project.py
This is the main Python file; it contains all the program's functions.
#### test_project.py

It is responsible for testing project.py with the following functions:

- `test_is_music_file()`
- `test_find_music_files()`
- `test_find_music_files_empty_and_missing()`
- `test_welcome()`
- `test_createply()`
- `test_createply_errors()`

### Requirements file
#### requirements.txt
A file containing the libraries needed to run the program (`pyfiglet`), which are installed using `pip install -r requirements.txt`
## Python code
### Main Python functions

The `main()` function is responsible for initializing the arguments (in this case, “-c” and “--cli”) and checking whether the user provided them. This allows the program to enter “agile” mode; otherwise, it proceeds to the main screen and the default program.
```python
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
```
#
The `welcome()` function is responsible for rendering the program's title using the “pyfiglet” library and the “future” font.
```python
def welcome():
    f = Figlet(font='future')
    return f.renderText('Plylist')
```
#
The `is_music_file()` function tells us whether a file is a music file or not. It takes the “name” argument, which is the file name including its extension, and returns True if the extension corresponds to a music file and False if it does not.
```python
def is_music_file(name):
    EXTENSIONS = (".mp3", ".flac", ".wav", ".ogg", ".m4a", ".wma")
    return not name.startswith(".") and name.lower().endswith(EXTENSIONS)
```
#
The `find_music_files()` function returns a complete list of all audio files in a given path. It takes a “path” argument, which is the path to be scanned, checks the directory for audio files using the `is_music_file()` function, and then returns a `list` containing the path to each of those files.
```python
def find_music_files(path):
    with os.scandir(path) as direct:
        return [f.path for f in direct if is_music_file(f.name)]
```
#
The `createply()` function is responsible for creating the playlist file; it takes 3 arguments.

- (`str`) “path”: the path where the audio files are stored.
- (`str`) “plyname”: the name that will be assigned to the playlist
- (`bool`) “slow”: indicates whether to use fast creation or the default method, based on user experience

The function first checks whether a playlist with the given name already exists; if so, it returns ‘There is already a playlist called “playlist name”’. 

It then attempts to find audio files in the given path; if that path does not exist, it returns “The path does not exist!”.

It will check if the path contains audio files; if there are no audio files, it will return “There are no music files in the directory!”.

Finally, it will write the paths to an m3u8 file and return “All done!”.

```python
def createply(path, plyname="new_playlist", slow=False):
    output = os.path.join("output", plyname + ".m3u8")
    if os.path.exists(output):
        return f'\nThere is already a plylist called "{plyname}"'

    try:
        songs = find_music_files(path)
    except FileNotFoundError:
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
```
#
The `safe_print()` function is responsible for printing text without interfering with the animation. It accepts a variable number of arguments.

It uses the variable `print_lock = threading.Lock()` to print only one thing at a time; if the animation is active, it prints the text(s) from the arguments and then prints the current animation frame.
```python
def safe_print(*args, **kwargs):
    with print_lock:
        if anim_active.is_set():
            print("\r\033[2K", end="")
        print(*args, **kwargs)
        if anim_active.is_set():
            print(current_frame, end="", flush=True)
```
#
The `animation()` function is responsible for displaying a small animation below the “log” of tracks in the playlist; it receives the `stop_event` argument, which tells it when to stop.

The function first retrieves the global variable `current_frame` so it can later set the current frame to that variable; this is for use in the previous function. It then sets the frames that will be used to create the animation, hides the terminal cursor, sets the `anim_active` event, and—if the `stop_event` is not set—prints one frame every 250 milliseconds. Finally, if the `stop_event` is set, it signals that the `anim_active` event has ended, clears the line, and restores the cursor.
```python
def animation(stop_event):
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
```
#
The `process()` function is responsible for starting the animation and creating the playlist; it receives the same arguments as `createply()` since it will pass them on to that function.

First, the function creates the `stop_event` and `animation_thread` events and starts the `animation_thread` with the parameter `daemon=True` so that the program remains in the animation loop if something goes wrong. It then calls the `createply()` function; when that finishes, it sets the `stop_event` and terminates the `animation_thread`.
```python
def process(path, plyname, slow):
    stop_event = threading.Event()
    animation_thread = threading.Thread(target=animation, args=(stop_event,), daemon=True)
    animation_thread.start()
    try:
        print(createply(path, plyname, slow))
    finally:
        stop_event.set()
        animation_thread.join()
```
## Design
I designed this program with a focus on the user experience and ease of use. For this same reason, I created the “slow” parameter in `createply()`. I also included a small animation to make the program more intuitive and a fast mode (CLI mode) designed for quick use.

I separated the logic into several functions: `is_music_file()`, `find_music_files()`, `welcome()`, and `createply()`. This is because I wanted to test them using pytest. For this same reason, I decided not to use `sys.exit()` in the functions and to simply return a message.

To make the animation user-friendly, I decided to separate the process of creating lists from the animation into separate threads, and I implemented a lock in the `safe_print()` function so that the printed paths wouldn't conflict with the animation.

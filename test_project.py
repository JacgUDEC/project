import os
import pytest
from project import is_music_file, find_music_files, welcome, createply


def test_is_music_file():
    assert is_music_file("song.mp3") is True
    assert is_music_file("SONG.FLAC") is True
    assert is_music_file("track.m4a") is True
    assert is_music_file(".hidden.mp3") is False
    assert is_music_file("notes.txt") is False
    assert is_music_file("mp3") is False


def test_find_music_files(tmp_path):
    (tmp_path / "a.mp3").write_text("")
    (tmp_path / "b.flac").write_text("")
    (tmp_path / "c.txt").write_text("")
    (tmp_path / ".hidden.mp3").write_text("")

    result = find_music_files(tmp_path)
    names = sorted(os.path.basename(p) for p in result)
    assert names == ["a.mp3", "b.flac"]


def test_find_music_files_empty_and_missing(tmp_path):
    assert find_music_files(tmp_path) == []
    with pytest.raises(FileNotFoundError):
        find_music_files(tmp_path / "does_not_exist")


def test_welcome():
    text = welcome()
    assert isinstance(text, str)
    assert text.strip() != ""
    assert "\n" in text


def test_createply(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # "output/" se crea dentro de tmp_path
    music = tmp_path / "music"
    music.mkdir()
    (music / "a.mp3").write_text("")
    (music / "b.wav").write_text("")
    (music / "c.txt").write_text("")

    assert "All done" in createply(str(music), "mylist")

    playlist = tmp_path / "output" / "mylist.m3u8"
    assert playlist.exists()
    lines = set(playlist.read_text().splitlines())
    assert lines == {str(music / "a.mp3"), str(music / "b.wav")}


def test_createply_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    music = tmp_path / "music"
    music.mkdir()

    # carpeta sin música
    assert "no music files" in createply(str(music), "empty")
    assert not (tmp_path / "output" / "empty.m3u8").exists()

    # ruta inexistente
    assert "does not exist" in createply(str(tmp_path / "nope"), "x")

    # playlist duplicada
    (music / "a.mp3").write_text("")
    createply(str(music), "dup")
    assert "already a playlist" in createply(str(music), "dup")
# YouTube Music Playlist Copier

Turn a playlist link into a list you can paste into a message, save as text or open in a spreadsheet. The Python desktop app reads playlist metadata only. It does not download audio or video.

## Start the app

Use Python 3.10+ with Tkinter. On Windows, you can use [run.bat](run.bat) or run these commands from the project folder.

```sh
python -m pip install -r requirements.txt
python ytmusic_playlist_copier.py
```

## Copy a playlist

Paste a YouTube Music playlist URL, select **Get Songs** and check the preview. Turn on **Include artist names** if you want each line to read `Song — Artist`.

| Action | Output |
| --- | --- |
| **Copy All** | The formatted list on your clipboard |
| **Save TXT** | One entry per line, encoded as UTF-8 |
| **Save CSV** | Separate `Song` and `Artist` columns, with an Excel-friendly UTF-8 signature |

The first occurrence of each title and artist pair is kept in playlist order. Matching ignores capitalisation. The same title by two different artists stays in the list twice.

## If a playlist won’t load

Check that the playlist is accessible without signing in. Private playlists may be unavailable. If a previously accessible link stops working, update the metadata extractor with `python -m pip install --upgrade yt-dlp`.

[Application source](ytmusic_playlist_copier.py) · [Dependencies](requirements.txt)

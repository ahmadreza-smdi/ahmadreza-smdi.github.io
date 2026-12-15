# Add a public weekly video

Allow about five minutes of hands-on time with final files and copy ready. The checks and Pages build take longer. Work in the website checkout on main. Nothing runs on a schedule.

1. Post the video yourself. Copy the public YouTube video or Short URL and its actual publication day. Run `git pull --ff-only` and check `git status -sb` for unrelated edits. Leave the untracked .gitignore alone.
2. Put the final `film.mp4`, `cover.jpg` and bilingual `build/cues.json` in a project folder with a unique lowercase hyphenated name. Each cue needs start and end in seconds plus en and fa text. For two matching SRT files, pass `--transcript en.srt --fa-transcript fa.srt`.
3. Supply the two titles (15–60 characters) and summaries (120–160 characters, English 10–30 words). Use one run. A public LinkedIn post is optional with `--linkedin`. Public visibility is yours to confirm. The script checks URL format locally.

   ```sh
   python3 scripts/add_weekly_video.py "$PROJECT" --youtube "$PUBLIC_VIDEO" --date "$YYYY_MM_DD" \
     --title "$EN_TITLE" --description "$EN_SUMMARY" --fa-title "$FA_TITLE" --fa-description "$FA_SUMMARY"
   ```

4. Review the watch pages, transcript, chapter labels and links with `git diff` and `git status -sb`. Default chapters use up to four literal caption cues. To pick the cues yourself, supply `--chapters headings.json` at step 3 with a list of at least two objects containing cue (starting at 1), en and fa. The Persian business-systems hub carries the weekly list for additions while the Persian technology hub is held until 2 February 2027. Each new page links to its actual hub.
5. After the local suite passes, stage only the reviewed outputs with `git add -- <reviewed paths>`. Include the new assets, HTML and Markdown in both languages. Review `git diff --cached --stat`, then run `git commit -m "Add weekly film and captions"`.
6. Publish only a passing, reviewed tree. Run the exact one-time Pages command printed by the publisher, then finish the live check.

   ```sh
   git pull --ff-only
   python3 scripts/check_all.py
   git pull --ff-only
   git push origin main
   python3 scripts/publish.py --dry-run
   python3 scripts/publish.py
   # Run the printed Pages command here.
   python3 scripts/check_all.py --live
   ```

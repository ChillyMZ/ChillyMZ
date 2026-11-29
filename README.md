# ChillyMZ

Home page and free reader for Martin E. Zoller (ChillyMZ): https://chillymz.github.io/ChillyMZ/

The pages are generated. Don't edit `index.html`, `books/` or `read/` by hand.

## Add or change a book

1. Edit `_build/books.json`.
   - A book that isn't out yet needs: `slug`, `series`, `number`, `title`, `status: "coming"`, `label` (e.g. "Coming 2028") and `blurb`. Its page gets an email sign-up.
   - To make a book readable: set `status: "free"`, add `cover` (an image in `img/`), `chapters` (a JSON file shaped like `_build/chapters.json`) and `ratingsBook` (its id on the ratings site).
2. Run `python3 _build/build_site.py` from this folder.
3. Commit and push.

The home page tiles, the "My books" shelf, every book page, every chapter page and `sitemap.xml` update automatically.

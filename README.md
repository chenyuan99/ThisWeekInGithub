# This Week in GitHub

An independent bilingual project digest based on [IT咖啡馆’s weekly series](https://www.youtube.com/playlist?list=PLqkIviEoQbqO7K7lbC7u5-lBOVysGyirv). [Issue 141](https://www.youtube.com/watch?v=_NIE5FS_tF8) features FreeHand, AutoClip, Orca, CrossDesk and OpenUI. The archive indexes the 126 visible videos as of December 13, 2026. Videos remain on YouTube.

## Run and deploy

Serve `dist` with any static host. For local development, run `python3 -m http.server 8080 -d dist` and open http://localhost:8080. No build or API key is required. Use HTTP or HTTPS for embedded YouTube playback. Bookmarks and the language preference stay in the current browser.

## Update an issue

The archive is a snapshot. In dist/app.js append each new ID and corresponding issue number to the source arrays before reversal. Prepend the bilingual topic, replace the five project records and update the date and duration in render. The two annual recaps use years as their identifiers. Review the archive count and featured URL assertions in test.cjs when adding videos.

## Test

With Node 20+, run `npm install --no-save --package-lock=false jsdom@24` followed by `node test.cjs`. The smoke test exercises DOM interactions with mocked canvas and dialog APIs. Check responsive layout and YouTube playback separately in a browser.

#!/bin/bash
# the film is written in three pieces (helpers, sets, scenes); film.js is what the page loads
cd "$(dirname "$0")" && cat film_head.js film_tail.js film_scenes.js > film.js

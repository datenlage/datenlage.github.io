#!/usr/bin/env bash
# Speichert geänderte Daten im Repository (mit Wiederholung, falls gleichzeitig ein anderer Lauf gespeichert hat).
set -e
git config user.name "daten-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add data
if git diff --cached --quiet; then echo "Keine Änderungen."; exit 0; fi
git commit -m "$1"
for i in 1 2 3 4 5; do
  git pull --rebase -X theirs && git push && exit 0
  sleep $((i * 5))
done
exit 1

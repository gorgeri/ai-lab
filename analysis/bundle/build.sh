#!/bin/sh
# Builds BUNDLE-2026-12-02.ru.md from existing files. Run from ai-lab root.
set -e
out=BUNDLE-2026-12-02.ru.md
{
  echo "# Пакет на 2 декабря 2026"; echo
  echo "Всё, что сделано за прогон: бриф, результаты, статьи, OSS, PhD и что осталось тебе."; echo
  cat analysis/bundle/only-you.md; echo
  sed 's/^# /# Бриф: /' RESEARCHER-BRIEF.ru.md; echo
  for f in leader-result sleep-pilot noise-check lit-notes; do cat analysis/$f.md; echo; done
  sed -n '1,/^## Что изменено/p' analysis/oss-pr-draft.md | sed '$d'; echo
  cat analysis/phd-paths.md
} > $out
echo $out

#!/usr/bin/env bash
# Внешние видео-скиллы, проверенные Claude 02.12.2026 (статический аудит: вредоносного кода не найдено).
# Качаем ТОЛЬКО проверенные коммиты: новые версии авторов не проверены — перед обновлением коммита проверить заново.
# Использование: bash /home/claude/baraka-media/tools/ext/fetch_ext.sh [имя ...]   (без аргументов — все)
# Кладёт в /home/claude/ext/<имя>. Подробности и как применять: claude/vneshnie_skilly_video.md (проект Marketing Edu).
set -euo pipefail
DEST=/home/claude/ext
mkdir -p "$DEST"
declare -A REPO=(
  [ghost-editor]="https://github.com/kurbaitaev/ghost-editor.git 68584c7f4eb73690bb9f5b63c4039149222f16fc"
  [ffmpeg-skill]="https://github.com/kajisho5/ffmpeg-skill.git e710a9a822c13cba25374fc2529f2322eeab501b"
  [threejs-skills]="https://github.com/CloudAI-X/threejs-skills.git 0e181866f095b5f06d005133876e926515390d95"
  [motion-skills]="https://github.com/iart-ai/motion-skills.git e8ba1f4eb2bcca3d1639d7545b9cd2bcfe4a3c6f"
  [awesome-claude-video-skills]="https://github.com/zhuyansen/awesome-claude-video-skills.git 6625bc2736d03c45513f6fe59f3421198eaf4ed4"
)
names=("$@"); [ ${#names[@]} -eq 0 ] && names=("${!REPO[@]}")
for n in "${names[@]}"; do
  set -- ${REPO[$n]}; url=$1; sha=$2; dir="$DEST/$n"
  if [ -d "$dir/.git" ] && [ "$(git -C "$dir" rev-parse HEAD)" = "$sha" ]; then echo "ok   $n (уже есть)"; continue; fi
  rm -rf "$dir"; mkdir -p "$dir"
  git -C "$dir" init -q && git -C "$dir" remote add origin "$url"
  git -C "$dir" fetch -q --depth 1 origin "$sha" && git -C "$dir" checkout -q FETCH_HEAD
  echo "got  $n @ ${sha:0:7}"
done

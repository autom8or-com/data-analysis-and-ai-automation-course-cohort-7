#!/usr/bin/env bash
# Send one Telegram message and CHECK the reply.
#
# Before this script, every workflow ran `curl -s ... || echo "failed"`. curl exits 0 on an
# HTTP 400 from Telegram, so a rejected message (bad HTML, wrong topic id, bot not in the
# group) still showed a green run and nobody was told. This script reads Telegram's
# {"ok":false,"description":...} reply, retries the two recoverable cases, and leaves a
# visible ::warning:: annotation on the run when the message still could not be delivered.
#
# Usage: telegram-send.sh <chat_id> <thread_id|""> <parse_mode HTML|Markdown|""> <text>
# Env:   TELEGRAM_BOT_TOKEN (required)
#        TELEGRAM_STRICT=1  → exit 1 when delivery fails (default: warn and exit 0)
#        TELEGRAM_API       → override the API base (tests)
set -u
CHAT="${1:-}"; THREAD="${2:-}"; MODE="${3:-}"; TEXT="${4:-}"
API="${TELEGRAM_API:-https://api.telegram.org}"

fail() {
  echo "::warning title=Telegram not delivered::$1"
  [ "${TELEGRAM_STRICT:-0}" = "1" ] && exit 1
  exit 0
}
[ -n "${TELEGRAM_BOT_TOKEN:-}" ] || fail "TELEGRAM_BOT_TOKEN secret is empty"
[ -n "$CHAT" ] || fail "chat id is empty (check the TELEGRAM_*_CHAT_ID secret)"

send() {  # $1 thread, $2 mode, $3 text → prints the JSON reply
  local args=(-sS --max-time 20 -X POST "${API}/bot${TELEGRAM_BOT_TOKEN}/sendMessage"
              --data-urlencode "chat_id=${CHAT}" --data-urlencode "text=$3"
              --data-urlencode "disable_web_page_preview=true")
  [ -n "$1" ] && args+=(--data-urlencode "message_thread_id=$1")
  [ -n "$2" ] && args+=(--data-urlencode "parse_mode=$2")
  curl "${args[@]}" 2>&1 || true
}
ok()   { printf '%s' "$1" | grep -q '"ok":[[:space:]]*true'; }
desc() { printf '%s' "$1" | sed -nE 's/.*"description":[[:space:]]*"([^"]*)".*/\1/p'; }

REPLY=$(send "$THREAD" "$MODE" "$TEXT")
if ok "$REPLY"; then echo "✅ Telegram delivered (chat ${CHAT}${THREAD:+, topic ${THREAD}})"; exit 0; fi
D=$(desc "$REPLY"); echo "Telegram rejected the message: ${D:-$REPLY}"

# 1. Wrong or deleted forum topic → post to the group's main chat instead.
if [ -n "$THREAD" ] && printf '%s' "$D" | grep -qiE 'thread|topic'; then
  REPLY=$(send "" "$MODE" "$TEXT")
  if ok "$REPLY"; then
    echo "::warning title=Telegram topic id rejected::Delivered to the main chat instead — check the CONTENT_PIPELINE_TOPIC_ID secret (${D})"
    exit 0
  fi
  D=$(desc "$REPLY"); THREAD=""
fi
# 2. Formatting the parser can't read (an unescaped & or < in a topic name) → send as plain text.
if [ -n "$MODE" ] && printf '%s' "$D" | grep -qiE "parse|entit"; then
  PLAIN=$(printf '%s' "$TEXT" | sed -E 's/<[^>]+>//g; s/&#128236;/📬/g; s/&#128218;/📚/g; s/&#128211;/📓/g; s/&#128194;/📂/g; s/&#127881;/🎉/g; s/&#128444;/🖼/g; s/&#9989;/✅/g; s/&#9888;/⚠/g; s/&#65039;//g; s/&#8212;/—/g; s/&#8226;/•/g; s/&#8594;/→/g; s/&amp;/\&/g; s/&lt;/</g; s/&gt;/>/g')
  REPLY=$(send "$THREAD" "" "$PLAIN")
  if ok "$REPLY"; then
    echo "::warning title=Telegram formatting rejected::Sent as plain text instead (${D})"
    exit 0
  fi
  D=$(desc "$REPLY")
fi
fail "${D:-no reply from Telegram} — chat ${CHAT}${THREAD:+, topic ${THREAD}}"

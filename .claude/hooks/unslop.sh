#!/bin/bash
# メッセージを送るたびに動く。ホームページ・LP・アプリ・サイト・画面を作る／直す依頼なら、unslop スキルを使うよう Claude に伝える（2026-11-11 オーナー指示）
prompt=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("prompt",""))
except Exception: pass' 2>/dev/null)
[ -n "$prompt" ] || exit 0
if echo "$prompt" | grep -qiE 'unslop|書体|フォント|文言|見出し' || { echo "$prompt" | grep -qiE 'ホームページ|ＨＰ|HP|LP|ランディング|サイト|アプリ|画面|ページ|UI|デザイン|見た目|ダッシュボード|バナー' && echo "$prompt" | grep -qiE '作|直|リニューアル|良く|よく|整え|改善|かっこ|ダサ|きれい|綺麗|AIっぽ|仕上げ|当て|適用'; }; then
  if echo "$prompt" | grep -qiE '直|ダサ|整え|改善|リニューアル|良く|よく|当て|適用' && ! echo "$prompt" | grep -qiE '作って|作成|新しく'; then
    echo "今ある画面を直す依頼の可能性があります。.claude/skills/nihongo-gamen/SKILL.md の「「直して」と言われた時は、直す前に質問する」に従い、コードを触る前に、今の画面を調べてから押すだけの回答欄（AskUserQuestion）で、どの画面・書体・直す範囲・変えたくない所を聞くこと（最大2回、依頼文で答えている項目は聞かない）。ただし、この会話で直して渡した物への指摘なら、聞かずにすぐ直す。"
  fi
  echo "ホームページ・LP・アプリ・サイト・画面を作る／直す依頼です。.claude/skills/unslop/SKILL.md（AIっぽい見た目をなくすスキル）を読み、点検（references/signs.md）と9つの仕上げ（余白→色→アイコン→文言→文字→配置→細部→絵→動き）を必ず通してから渡すこと。ただし CLAUDE.md と homepage-seisaku のオーナーの決まり（日本語・本物の写真だけ・黒背景にしない・角の丸み・書体・決めた動き）が unslop より優先。方向性の確認で止まらず、1回目から仕上げて出す。あわせて .claude/skills/nihongo-gamen/SKILL.md（日本語の画面の決まり：書体12個から安部さんに選んでもらう・見出しを文節で折る・行間と字間・AIっぽい並びを崩す・言葉と表記をそろえる）を読み、references の moji.md・kata.md・kotoba.md を全部通してから渡すこと。書体は勝手に決めず、作る時も直す時も、SKILL.md の「書体は毎回、見本を見せて」に従い、その画面の文で scripts/mihon.mjs の見本画像を作って見せ、押すだけの回答欄で選んでもらう（依頼文で記号が決まっていれば聞かない）。"
fi
# Taste Skill と Impeccable（2026-12-15 安部さん指示）：サイト・アプリなど成果物は基本全部で使う。動画と資料（資料は shiryo-slides）では使わない
is_video=0
if echo "$prompt" | grep -qiE '動画|ムービー|映像|リール|ショート動画|アニメ動画' && ! echo "$prompt" | grep -qiE 'サイト|ホームページ|LP|ページ|アプリ|資料|スライド|パワポ|PDF'; then is_video=1; fi
if echo "$prompt" | grep -qiE '資料|スライド|パワポ|PowerPoint|pptx|PDF|提案書|企画書|講演|登壇|発表|報告書|レポート|発表者メモ|台本' && ! echo "$prompt" | grep -qiE 'サイト|ホームページ|LP|ランディング|アプリ|画面|UI'; then is_video=1; fi
if [ "$is_video" = 0 ] && echo "$prompt" | grep -qiE '作|つく|直|仕上げ|良く|よく|整え|改善|ダサ|かっこ|リニューアル|まとめ' && echo "$prompt" | grep -qiE 'ホームページ|ＨＰ|HP|LP|ランディング|サイト|アプリ|画面|ページ|UI|デザイン|見た目|ダッシュボード|バナー|チラシ|ポスター|カード|表|Excel|エクセル|ワード|Word|図|グラフ|成果物|名刺|メニュー|案内|画像|サムネ|一覧'; then
  echo "成果物（サイト・LP・アプリ・画面・チラシ・表・図・画像など）を作る／直す依頼です。.claude/skills/design-taste-frontend/SKILL.md（Taste Skill：ありきたりでないデザインの作法）を読んでその作法で組み、渡す前に .claude/skills/impeccable/SKILL.md（Impeccable）の audit・critique・polish の考え方で点検して直すこと。impeccable の本体の道具（launcher）は動かさず、SKILL.md の「Launcher unavailable」の手順どおり reference を直接読む。どちらも英語なので、安部さんへの報告は日本語。CLAUDE.md の安部さんの決まり（日本語・書体・アイコンを使わない・黒背景にしない・本物の写真だけ・角の丸み・nihongo-gamen・unslop）が優先し、確認で止まらず1回目から仕上げて出す。動画（教材動画・毎週の動画など）と資料（スライド・PDF・提案書など。資料は shiryo-slides だけを使う）ではこの2つは使わない。"
fi
exit 0

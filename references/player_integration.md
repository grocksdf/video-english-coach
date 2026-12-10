# Video English Coach Player integration

1. Browser loads local video and English SRT, plus optional Chinese SRT; both stay on user's machine.
2. `js/core.js` scans all English cues and ranks words by frequency and **estimated** difficulty. No fixed word count. Unknown words do not acquire invented Chinese meanings.
3. Browser **导出候选词** -> `player_candidates.json`: each candidate has word, frequency, estimated CEFR, original English cue, timestamp, optionally Chinese context. The Agent can use these candidates plus source captions to write a richer `words.json` in the existing 12-field schema.
4. Browser **导出 Skill 词表** -> `words.json` contains only words with an actual offline glossary meaning or imported Skill meaning, with all mandatory 12 fields and original source lines.
5. In Skill folder run `python scripts/cli.py finalize /path/to/words.json -o ./out --srt /path/to/en.srt --json` to validate and generate offline review files. The source SRT must match those word examples.
6. Existing Skill `--max-words` defaults to 0 (auto / unlimited). Positive values are optional explicit caps; `--top` defaults to 0 (all candidates).
7. A real Chinese translation for a new video requires Chinese subtitle text or optional on-device translation model. No cloud service or external API key is involved in simply displaying two tracks.

8. v0.3: export `english-learning-notes.md` with saved vocabulary, original subtitle context and learner-written retelling; distinguish those sources explicitly. Use Section 9 of SKILL.md for coaching. Offset values affect playback, not the original subtitle timestamps in the vocabulary/notes export. Progress backup v2 includes the per-video lesson state; import only into a matching lesson.

# read-references: make Claude actually look at your examples

You hand Claude a batch of designs you love. It glances at a few, at preview size, and builds something from a general
impression. You can tell right away, and you start over.

This skill makes Claude read references the way a careful designer would:

- **Every file, counted.** Each reference file is fingerprinted, so nothing gets skipped and a changed file counts
  as unread again.
- **Every example inside a file.** A screenshot of a grid holds many references. Each one is cut out at full
  resolution and looked at on its own.
- **Written notes, not vibes.** Each reference gets notes on what's actually there: layout, color, light, type,
  detail, and the one idea it carries.
- **A gate.** No design work starts until `refs.py check` passes. When Claude shows you its work, each piece sits
  beside the reference it learned from.

Built by Jason Cumbers.

## Install

Requires [Claude Code](https://claude.com/claude-code) and python3. macOS or Linux.

```bash
git clone https://github.com/jasoncumbers/claude-read-references.git
cd claude-read-references
./install.sh
```

This copies one folder: `~/.claude/skills/read-references/` (or into `$CLAUDE_CONFIG_DIR` if you set it).

## Use

In a new Claude Code session, hand over your references the way you normally would ("here are some landing pages I like",
"make it feel like these", a folder path) and the skill takes over. You can also run the checker yourself:

```bash
python3 ~/.claude/skills/read-references/refs.py status path/to/references
python3 ~/.claude/skills/read-references/refs.py check  path/to/references
```

The notes live in `path/to/references/.refs-ledger.json`, beside your files. Want different note fields for a folder
(say, `palette`, `typography`, `spacing` for web pages)? Put `"fields": [...]` at the top of that ledger.

## Honest limit

The checker proves every reference has notes. It can't prove the notes are true. The skill's real work is the close
look at each full-size crop, and that's what it tells Claude to do.

## Uninstall

```bash
./uninstall.sh
```

## License

MIT. See [LICENSE](LICENSE).

# Lesson 10: Build a Private Local AI Coding Assistant in the Terminal (Offline Code Review & Refactoring)

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/rcC2Y2FeQqE](https://youtu.be/rcC2Y2FeQqE)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-10-private-local-ai-coding-assistant/`
- ⬅️ Previous: [Lesson 9: Automate Linux Operations with Local AI (Cron Jobs, Log Triage & Daily Health Digests)](../lesson-09-automate-linux-ops-cron-log-triage/README.md)
- ➡️ Next: [Lesson 11: Benchmark, Quantize & Tune Ollama Models on Linux (RAM, Context Window & Speed)](../lesson-11-benchmark-quantize-and-tune-ollama/README.md)


## Lesson Goal
Build `codeai.py`, a private offline coding assistant in the terminal with three modes: structured **review**, safe **refactor** (written to a `.refactored` copy with `diff -u`), and staged **diff-review**, then wire it into a Git **pre-commit** hook as a security gate.

## Prerequisites
- Lessons 1–9 completed
- Python 3, Git

## Files in This Folder
| File | What it is |
|---|---|
| `codeai.py` | The offline coding CLI (`review`, `refactor`, `diff-review`) |
| `demo_repo/billing.py` | The deliberately flawed billing module (SQL interpolation, mutable default, unclosed file, bare except, no validation) |
| `demo_repo/billing.py.refactored` | The refactored copy produced in the lesson |
| `demo_repo/risky-csv-export.py` | The risky CSV export snippet added and staged in the lesson |
| `demo_repo/risky-staged-change.patch` | The staged diff that `diff-review` audited |
| `pre-commit.example` | Git pre-commit hook that blocks commits failing `diff-review` |
| `coding-safety-checklist.txt` | 5 safety rules for offline AI code review |

> The token `sk-live-secret-998877` in the risky snippet is a **fake teaching placeholder**, not a real credential.

## Commands Used in the Lesson
```bash
python3 --version && git --version && ollama list

mkdir -p ~/ai-coder && cp -r lesson-10-private-local-ai-coding-assistant/{codeai.py,pre-commit.example,coding-safety-checklist.txt,demo_repo} ~/ai-coder/
chmod +x ~/ai-coder/codeai.py
cd ~/ai-coder/demo_repo && git init -b main && git add billing.py && git commit -m "Initial billing module" && cd -
ls -ld ~/ai-coder ~/ai-coder/demo_repo && git -C ~/ai-coder/demo_repo log --oneline
nl -ba ~/ai-coder/demo_repo/billing.py

nl -ba ~/ai-coder/codeai.py | sed -n '1,27p'
nl -ba ~/ai-coder/codeai.py | sed -n '29,56p'
nl -ba ~/ai-coder/codeai.py | sed -n '57,84p'
nl -ba ~/ai-coder/codeai.py | sed -n '85,112p'
nl -ba ~/ai-coder/codeai.py | sed -n '120,147p'
nl -ba ~/ai-coder/codeai.py | sed -n '156,183p'

~/ai-coder/codeai.py review ~/ai-coder/demo_repo/billing.py; echo "Exit code: $?"
~/ai-coder/codeai.py refactor ~/ai-coder/demo_repo/billing.py
ls -la ~/ai-coder/demo_repo/ && git -C ~/ai-coder/demo_repo status -s

git -C ~/ai-coder/demo_repo apply ~/ai-coder/demo_repo/risky-staged-change.patch && git -C ~/ai-coder/demo_repo add billing.py
# (In the lesson the snippet was appended with a heredoc, then staged with git add billing.py)
git -C ~/ai-coder/demo_repo diff --staged
cd ~/ai-coder/demo_repo && ~/ai-coder/codeai.py diff-review; echo "Exit code: $?"

cat ~/ai-coder/pre-commit.example
cp ~/ai-coder/pre-commit.example ~/ai-coder/demo_repo/.git/hooks/pre-commit && chmod +x ~/ai-coder/demo_repo/.git/hooks/pre-commit
git -C ~/ai-coder/demo_repo commit -m "Add CSV export"
~/ai-coder/codeai.py --help

# Optional: use a bigger coding model or a remote Lesson 8 HTTPS endpoint
echo "export OLLAMA_MODEL=qwen2.5-coder:7b" && echo "export OLLAMA_HOST=https://ollama.example.com"
cat ~/ai-coder/coding-safety-checklist.txt
```

## Practice Lab
1. Create the demo repo as shown and run `codeai.py review` on `billing.py` — **expected:** CRITICAL/HIGH findings and exit code 2.
2. Run `codeai.py refactor` and inspect `billing.py.refactored` with `diff -u`; confirm the original is untouched.
3. Stage the risky CSV export and run `codeai.py diff-review` — **expected:** hardcoded secret and `os.system` flagged.
4. Install the pre-commit hook and try to commit — **expected:** the commit is blocked.
5. **Challenge:** fix the staged change properly (environment variable + `shutil.copy2`), re-stage, and confirm the commit passes.

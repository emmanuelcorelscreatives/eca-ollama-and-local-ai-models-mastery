# Lesson 11: Benchmark, Quantize & Tune Ollama Models on Linux (RAM, Context Window & Speed)

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/MCPprEbfcAo](https://youtu.be/MCPprEbfcAo)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-11-benchmark-quantize-and-tune-ollama/`
- ⬅️ Previous: [Lesson 10: Build a Private Local AI Coding Assistant in the Terminal (Offline Code Review & Refactoring)](../lesson-10-private-local-ai-coding-assistant/README.md)
- ➡️ Next: [Lesson 12: End-to-End Private Local AI Pipeline & Production Deployment Checklist (Capstone)](../lesson-12-production-local-ai-capstone-pipeline/README.md)


## Lesson Goal
Measure Ollama performance on your own hardware: sweep **context window** sizes and **CPU thread** counts with `bench_ollama.py`, save CSV/JSON baselines, understand **quantization**, build a tuned `qwen-fast` model with a Modelfile, compare it with the default, and apply 5 production tuning rules.

## Prerequisites
- Lessons 1–10 completed
- Python 3 (standard library only)

## Files in This Folder
| File | What it is |
|---|---|
| `bench_ollama.py` | Zero-dependency benchmark (load time, prompt/gen tokens per second, total time, memory) |
| `Modelfile.qwen-fast` | Tuned model: `num_ctx 2048`, `num_thread 8`, `num_predict 256`, `temperature 0.2` |
| `tuning_rules.txt` | 5 production tuning rules |
| `sample-results/` | The CSV/JSON results recorded in the lesson, for comparison |

## Commands Used in the Lesson
```bash
lscpu | grep -E "Model name|CPU\(s\):|Core\(s\)|Thread\(s\)"
free -h && ollama list
ollama show qwen2.5:0.5b
ollama ps
cat /etc/systemd/system/ollama.service.d/override.conf

mkdir -p ~/ai-bench && cp lesson-11-benchmark-quantize-and-tune-ollama/{bench_ollama.py,Modelfile.qwen-fast,tuning_rules.txt} ~/ai-bench/
chmod +x ~/ai-bench/bench_ollama.py
ls -ld ~/ai-bench && nl -ba ~/ai-bench/bench_ollama.py | sed -n '1,23p'
nl -ba ~/ai-bench/bench_ollama.py | sed -n '24,35p'
nl -ba ~/ai-bench/bench_ollama.py | sed -n '36,52p'
nl -ba ~/ai-bench/bench_ollama.py | sed -n '53,66p'
nl -ba ~/ai-bench/bench_ollama.py | sed -n '68,93p'
nl -ba ~/ai-bench/bench_ollama.py | sed -n '94,118p'

~/ai-bench/bench_ollama.py --models qwen2.5:0.5b --ctx 1024,2048,4096,8192 --threads 8 --predict 100 --csv ~/ai-bench/ctx_results.csv
~/ai-bench/bench_ollama.py --models qwen2.5:0.5b --ctx 2048 --threads 2,4,8 --predict 100 --csv ~/ai-bench/results.csv --json ~/ai-bench/results.json
head -n 5 ~/ai-bench/results.csv

cat ~/ai-bench/Modelfile.qwen-fast
ollama create qwen-fast -f ~/ai-bench/Modelfile.qwen-fast
~/ai-bench/bench_ollama.py --models qwen2.5:0.5b,qwen-fast --use-defaults --predict 100
ollama ps
cat ~/ai-bench/tuning_rules.txt
```

## Practice Lab
1. Record your hardware with the `lscpu` and `free -h` commands.
2. Run the context sweep and the thread sweep; save CSV/JSON.
3. Compare your numbers with `sample-results/` (different hardware will differ).
4. Create `qwen-fast` and compare default vs tuned with `--use-defaults`.
5. **Challenge:** set `num_thread` in `Modelfile.qwen-fast` to your physical core count, recreate the model, and re-benchmark.

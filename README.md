# TextCore — Topic 18: Compression of Arabic Text

Team: Rayan Ibrahim Hossny Hussein Elkhopy; Anas Mohamed Atia Elshawadfy Amer; Yousef Mohamed Ibrahim Taha Amer.

**Status:** Updated package with executable source and the team-supplied Google Colab result archive dated 17 December 2026. The team reports instructor approval for Topic 18 and a team of three. Independent review of interpretations remains recommended. Code and experimental outputs are hosted at https://github.com/RayanElkhopy/AlgoCore.

## Reproduce
On Linux or Google Colab, install C++17 g++, zlib headers, libbz2 runtime, Python 3, pandas, matplotlib, scipy, and Arabic gettext software catalogs.
```bash
sudo apt-get update
sudo apt-get install -y g++ zlib1g-dev libbz2-1.0 language-pack-ar-base
python -m pip install pandas matplotlib scipy
find /usr/share/locale* -path '*/ar/LC_MESSAGES/*.mo' | head
./run.sh /usr/share/locale/ar/LC_MESSAGES
```
If using Ubuntu's locale-langpack folder, pass the actual directory to the runner. Alternatively open [Colab_Run.ipynb in Google Colab](https://colab.research.google.com/github/RayanElkhopy/AlgoCore/blob/main/Colab_Run.ipynb), which clones the repository before executing the benchmark. The extractor selects up to 25 qualifying catalogs in deterministic order (at least 2048 bytes for each language); verify their manifest SHA-256 values, since package versions differ. The exact translated texts are not redistributed. Record package versions and observe licenses.

The harness implements RLE and calls zlib and libbzip2 (level 6). No file I/O is timed. Each input passes a round-trip byte comparison, then seven randomized-order trials. Four test vectors exercise edge cases. A fixed seed controls ordering. The runner regenerates the data, figures, paired deltas and Holm correction. See results/environment.txt for the Colab run: g++ 13.3.0, Intel Xeon CPU @ 2.00 GHz, two logical CPUs, zlib and libbz2 package versions recorded. The Python report_tables.py script regenerates numerical paper tables and examples from the result CSVs.

## Results

| Arabic compressor | Median size ratio | Median compression throughput |
|---|---:|---:|
| bzip2 | 25.69% | 5.82 MB/s |
| DEFLATE | 29.69% | 19.49 MB/s |
| RLE | 199.03% | 410.32 MB/s |

These are the team-supplied results on 25 Arabic gettext catalogs (75 language/preprocessing variants, 1,575 observations). Lower size ratio is better.

![Compression ratios](results/ratio.png)

![Compression throughput](results/throughput.png)

## Repository contents
- `src/`: extractor, C++ benchmark and Python analysis.
- `results/`: manifest, raw CSV, medians, tests and figures from the team run.
- `run.sh`: Linux runner.
- `Colab_Run.ipynb`: assisted reproduction in Google Colab.

The research paper and presentation are included separately in the course submission.

AI disclosure: ChatGPT assisted with research, code, testing, analyses and drafts. The team executed the Colab notebook and supplied the outputs; ChatGPT assisted in updating the drafts. The authors should review their actual contributions and interpretations before submission. The proposal's individual role split remains planned, not confirmed.

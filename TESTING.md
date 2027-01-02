# Reproduce checks

Run Python tests from the repository root. Run the JavaScript suite from the extracted AEGIS-V4-Source.zip browser package. Work in a disposable copy with no client records, network credentials or models. Windows with Python 3.13 including Tk and Node 24 was used. No pip or npm installation. CPU and RAM checks use fictional values in unit tests. Do not infer hardware compatibility from the results.

```text
python -I -B -m unittest discover -s tests -v
node --test --test-concurrency=1 tests/*.test.js
```

Local test record for this candidate: 40 Python tests and 51 JavaScript tests passed. Browser checks include simulated DOM exercises. The new GUI and archived builds require separate interactive verification. No external operation was tested. Do not reuse the sample passwords in test cases.

Worker tests run rule-based child processes and a mock model binding. No real weights were loaded. Before deployment reproduce tests, verify the revision, inspect all changed paths, check dependency notices, confirm there are no profiles or credentials, exercise stop, backup and recovery in a disposable directory, and review accessible UI at desktop resolutions. Keep prior versions separate. Restore by returning to the earlier checkout and its corresponding trusted data copy. Never replace a live database or rely on a restored file to prove approval.

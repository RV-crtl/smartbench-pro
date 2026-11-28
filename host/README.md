# Host tools

Install `python -m pip install -r host/requirements.txt`, then run `python host/smartbench.py COM5` (replace port). Commands are manual; `PING` is sent periodically. Use `STATUS`, `CLEAR` only with physical ARM open, close ARM, `ACK`, then `ARM` or `CAP_ARM`. `LOAD 0..3` controls reference loads in TEST mode. `CAP_LOAD 0..3` schedules a captured transition; `GET` downloads a completed, disarmed capture. `DISARM` or `QUIT` disables output. Use dummy loads only after physical release checks.

`GET` saves waveform CSV and nominal JSON summary. CRC, packet size and sample metadata are checked. No calibrated accuracy, noise floor or validated diagnostic classifications are claimed. Use `python -m unittest discover -s host` for offline checks.

`SELFTEST` runs the four reference states after explicit manual ARM in TEST mode, checks provisional nominal current residuals and disarms when finished or on failure. Results are engineering screening, not calibrated measurements or qualification.

# Third-party sources in version 2

`patoshi_v2.csv` shows, for each block, which public lists have it. Keys, amounts, hashes and transaction IDs come from a Bitcoin node, not from these lists.

## Alex Thorn, `satoshi-blocks`

- Source: https://github.com/intangiblecoins/satoshi-blocks at commit `1d1a325` (version 1.1.1)
- Used for: the `thorn` column. The `grogan` and `wicked` columns were also read from its `inputs/calibration.csv`.
- License: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
- Changes: only list membership is used, combined into one table with a `status` column.

## Wicked, Patoshi Pattern

- Source: https://wickedsmartbitcoin.com/patoshi_pattern, updated list of December 30, 2026, as recorded in `satoshi-blocks`
- Used for: the `wicked` column

## Conor Grogan, `satoshi-bitcoin-ledger`

- Source: https://github.com/jconorgrogan/satoshi-bitcoin-ledger at commit `ebdaaf8`, as recorded in `satoshi-blocks`
- Used for: the `grogan` column (the main list, labels `high` and `med`), and the 2009 payment recipients in `LAST_ACTIVITY.md`
- License: MIT

```
MIT License

Copyright 2026 Conor Grogan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
